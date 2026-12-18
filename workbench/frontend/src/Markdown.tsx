import {useState,type ImgHTMLAttributes} from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';
import {fromMarkdown} from 'mdast-util-from-markdown';
import 'katex/contrib/mhchem';

const SUB='₀₁₂₃₄₅₆₇₈₉';
const COMMANDS=new Set(['ce','mathrm','text','mathbf','left','right','overset','equiv','cdots','bullet','rightarrow','longrightarrow','to','frac','langle','rangle','allowbreak','pi','sigma','delta','Delta','nu','alpha','beta','gamma','ast','star','times','cdot','pm']);
function subDigits(value:string){return [...value].map(ch=>SUB[Number(ch)]??ch).join('')}
export function plainChem(src:string){
 return src.replace(/\\ce\{([^{}]*)\}/g,'$1').replace(/\\cc\s*/g,'').replace(/\\(?:mathrm|text|mathbf)\{([^{}]*)\}/g,'$1').replace(/\\[a-zA-Z]+/g,'').replace(/[—–−]/g,'-').replace(/_\{(\d+)\}/g,(_,n)=>subDigits(n)).replace(/_(\d+)/g,(_,n)=>subDigits(n)).replace(/\^\{([^}]+)\}/g,'$1').replace(/[{}\\$]/g,'').replace(/\s+/g,' ').trim()
}
export function sanitizeTex(src:string){
 let s=src.replace(/[—–−]/g,'-').replace(/³/g,'^{3}').replace(/²/g,'^{2}').replace(/¹/g,'^{1}');
 s=s.replace(/\\cc\s*\{([^{}]*)\}/g,(_,body)=>`\\ce{${body}}`);
 s=s.replace(/\\cc\s*([^{$\n]+)/g,(_,body)=>`\\ce{${body.trim()}}`);
 const names=[...s.matchAll(/\\([a-zA-Z]+)/g)].map(match=>match[1]);
 if(names.some(name=>!COMMANDS.has(name)))return null;
 if((s.match(/\{/g)||[]).length!==(s.match(/\}/g)||[]).length)return null;
 return s;
}
// A bracketed atom immediately before a branch otherwise becomes a link.
function protectBranches(text:string){
 return text.replace(/(`+)[\s\S]*?\1|(\[[A-Za-z0-9@#*;:&!+,\-]+\])\((?=[-=#~]?(?:\[[^\[\]\s]+\]|[A-Z][a-z]?|[bcnops*])\))/g,(all,code,atom)=>code?all:atom+'\\(');
}

function prepareProse(text:string){
 // Dollar-delimited inputs stay on the existing path. Other delimiters become
 // the same remark-math tokens, including standalone display math blocks.
 const parts=text.split(/(\$\$[\s\S]+?\$\$|\$[^$\n]+?\$|(?<!\\)\\\[[\s\S]+?(?<!\\)\\\]|(?<!\\)\\\([^\n]*?(?<!\\)\\\))/g);
 const rewritten=parts.map((part,index)=>{
  if(index%2===0){
   // A bare \ce{...} in prose is inline chemistry, rendered by the same path.
   let plain=part.replace(/\\ce\{((?:[^{}]|\{[^{}]*\})*)\}/g,(_,body)=>'$'+'\\ce{'+body+'}$').replace(/\b([A-Z][a-z]?)_\{?(\d+)\}?\b/g,(_,el,n)=>el+subDigits(n));
   const orbital=(label:string)=>label==='π'?'\\pi':label==='σ'?'\\sigma':label;
   plain=plain.replace(/(^|[^\w$\\])([nπσ])\s*(?:→|->)\s*([πσn])\s*\*/g,(_,lead,a,b)=>`${lead}$${orbital(a)} \\to ${orbital(b)}^{\\ast}$`);
   plain=plain.replace(/(^|[^\w$\\])([nπσ])\s*\^\s*\*/g,(_,lead,a)=>`${lead}$${orbital(a)}^{\\ast}$`);
   plain=plain.replace(/(^|[\s,;])([A-Za-z0-9@+\-\[\]()=#$:\\/%.]{28,})(?=$|[\s,;])/g,(all,lead,token)=>lead+'`'+token+'`');
   return protectBranches(plain);
  }
  const latex=part.startsWith('\\');
  const block=part.startsWith('$$')||part.startsWith('\\[');
  const body=latex||block?part.slice(2,-2):part.slice(1,-1);
  const tex=sanitizeTex(body);
  if(tex==null)return plainChem(body);
  if(latex&&block)return `\n\n$$\n${tex.trim()}\n$$\n\n`;
  return block?`$$${tex}$$`:`$${tex}$`;
 }).join('');
 const lines=rewritten.split('\n'),out:string[]=[];
 for(const line of lines){
  const prev=out[out.length-1]||'';
  const math=line.trim().match(/^\$\$?([\s\S]+?)\$\$?$/);
  const prevMath=prev.trim().match(/^\$\$?([\s\S]+?)\$\$?$/);
  if(math&&prevMath&&plainChem(math[1])===plainChem(prevMath[1]))continue;
  if(!math&&prevMath&&line.trim()&&plainChem(line.trim())===plainChem(prevMath[1]))continue;
  out.push(line);
 }
 return out.join('\n');
}
/** One written-mechanism style: numbered prose, Unicode formulas, no display math or code-styled SMILES. */
export function mechanismProse(text:string){
 const chem=(body:string)=>{
  const marked=body.replace(/\\(?:bullet|cdot)/g,'·').replace(/\\(?:longrightarrow|rightarrow|to)\b/g,'→').replace(/\\Delta\b/g,'Δ');
  return plainChem(marked).replace(/\s*->\s*/g,' → ').replace(/\s*→\s*/g,' → ').replace(/\s+/g,' ').trim();
 };
 let out=text.replace(/\$\$([\s\S]+?)\$\$/g,(_,body)=>`\n\n${chem(body)}\n\n`).replace(/(?<!\\)\\\[[\s\S]+?(?<!\\)\\\]/g,block=>`\n\n${chem(block.slice(2,-2))}\n\n`);
 out=out.replace(/\$([^$\n]+?)\$/g,(_,body)=>chem(body)).replace(/(?<!\\)\\\([^\n]*?(?<!\\)\\\)/g,span=>chem(span.slice(2,-2)));
 out=out.replace(/```[a-zA-Z0-9]*\n([\s\S]*?)```/g,(all,body)=>body.trim().includes('\n')?all:body.trim());
 out=out.replace(/`([^`\n]+)`/g,(all,token)=>/\s/.test(token)?all:token);
 return protectBranches(out);
}
export function prepareMarkdown(text:string){
 // Let a CommonMark parser identify code spans/blocks, including escaped
 // backticks, nested fences, tilde fences, and indented code. Never interpret
 // formula delimiters or de-duplicate lines inside those verbatim ranges.
 if(!/[`~]|^(?: {4}|\t)/m.test(text))return prepareProse(text);
 const code:{start:number;end:number}[]=[];
 type Node={type:string;position?:{start:{offset?:number};end:{offset?:number}};children?:Node[]};
 function visit(node:Node){
  const start=node.position?.start.offset,end=node.position?.end.offset;
  if((node.type==='code'||node.type==='inlineCode')&&start!==undefined&&end!==undefined)code.push({start,end});
  else node.children?.forEach(visit);
 }
 visit(fromMarkdown(text));
 let at=0,out='';
 for(const {start,end} of code){
  out+=prepareProse(text.slice(at,start))+text.slice(start,end);
  at=end;
 }
 return out+prepareProse(text.slice(at));
}
function MarkdownImage({node:_node,src,alt,...props}:{node?:unknown}&ImgHTMLAttributes<HTMLImageElement>){
 const [failed,setFailed]=useState(false);
 if(!src||failed)return null;
 return <img {...props} src={src} alt={alt??''} onError={()=>setFailed(true)}/>;
}
export default function Markdown({text,mechanism=false}:{text:string;mechanism?:boolean}){return <div className="markdown-body"><ReactMarkdown remarkPlugins={[remarkGfm,remarkMath]} rehypePlugins={[[rehypeKatex,{throwOnError:false,strict:'ignore',errorColor:'currentColor'}]]} components={{img:MarkdownImage}}>{mechanism?mechanismProse(text):prepareMarkdown(text)}</ReactMarkdown></div>}
