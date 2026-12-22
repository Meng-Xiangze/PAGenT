import {useState,type ImgHTMLAttributes} from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';
import {fromMarkdown} from 'mdast-util-from-markdown';
import 'katex/contrib/mhchem';

const SUB='₀₁₂₃₄₅₆₇₈₉';
function subDigits(value:string){return [...value].map(ch=>SUB[Number(ch)]??ch).join('')}
// KaTeX handles the full grammar with trust disabled. Unsupported expressions
// stay visible as source; stripping unknown commands can change the chemistry.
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
  const tex=body.replace(/\\cc\b/g,'\\ce');
  if(latex&&block)return `\n\n$$\n${tex.trim()}\n$$\n\n`;
  return block?`$$${tex}$$`:`$${tex}$`;
 }).join('');
 return rewritten;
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
export default function Markdown({text}:{text:string}){return <div className="markdown-body"><ReactMarkdown remarkPlugins={[remarkGfm,remarkMath]} rehypePlugins={[[rehypeKatex,{trust:false,strict:'ignore',errorColor:'currentColor'}]]} components={{img:MarkdownImage}}>{prepareMarkdown(text)}</ReactMarkdown></div>}
