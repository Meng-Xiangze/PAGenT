import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';
import 'katex/contrib/mhchem';

const SUB='₀₁₂₃₄₅₆₇₈₉';
const COMMANDS=new Set(['ce','mathrm','text','mathbf','left','right','overset','equiv','cdots','bullet','rightarrow','longrightarrow','to','frac','langle','rangle','allowbreak']);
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
export function prepareMarkdown(text:string){
 const parts=text.split(/(\$\$[\s\S]+?\$\$|\$[^$\n]+?\$|```[\s\S]+?```|`[^`\n]+`)/g);
 const rewritten=parts.map((part,index)=>{
  if(index%2===0){
   let plain=part.replace(/\b([A-Z][a-z]?)_\{?(\d+)\}?\b/g,(_,el,n)=>el+subDigits(n));
   plain=plain.replace(/(^|[\s,;])([A-Za-z0-9@+\-\[\]()=#$:\\/%.]{28,})(?=$|[\s,;])/g,(all,lead,token)=>lead+'`'+token+'`');
   return plain;
  }
  if(part.startsWith('`'))return part;
  const block=part.startsWith('$$');
  const body=block?part.slice(2,-2):part.slice(1,-1);
  const tex=sanitizeTex(body);
  if(tex==null)return plainChem(body);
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
export default function Markdown({text}:{text:string}){return <div className="markdown-body"><ReactMarkdown remarkPlugins={[remarkGfm,remarkMath]} rehypePlugins={[[rehypeKatex,{throwOnError:false,strict:'ignore',errorColor:'currentColor'}]]}>{prepareMarkdown(text)}</ReactMarkdown></div>}
