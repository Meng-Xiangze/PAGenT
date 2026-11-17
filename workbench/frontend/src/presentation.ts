import type {Language} from './i18n';

function photonText(key:string,digits:string,lang:Language){
 const n=Number(digits);
 if(lang==='en')return key==='max_photons'?(n===0?'No photon absorption allowed':`At most ${n} photon absorption(s) allowed`):(n===0?'No photon absorbed':`${n} photon absorption(s)`);
 return key==='max_photons'?(n===0?'不允许吸光':`最多允许吸光${n}次`):(n===0?'未吸光':`吸光${n}次`);
}

/** Render the documented photon fields for readers while preserving code blocks. */
export function presentReply(text:string,lang:Language):string{
 let fence:{character:string,length:number}|null=null;
 const plain=(value:string)=>value.replace(/\b(max_photons|photons)\s*=\s*(\d+)\b/g,(_match,key,digits)=>photonText(key,digits,lang));
 const lineText=(line:string)=>{
  let result='',cursor=0;
  for(const match of line.matchAll(/(`+)([^`]*?)\1/g)){
   const index=match.index!;result+=plain(line.slice(cursor,index));
   const field=match[1].length===1?match[2].match(/^\s*(max_photons|photons)\s*=\s*(\d+)\s*$/):null;
   result+=field?photonText(field[1],field[2],lang):match[0];cursor=index+match[0].length;
  }
  return result+plain(line.slice(cursor));
 };
 return text.split(/(\r\n|\r|\n)/).map((line,index)=>{
  if(index%2)return line;
  const marker=line.match(/^ {0,3}(`{3,}|~{3,})(.*)$/);
  if(fence){if(marker&&marker[1][0]===fence.character&&marker[1].length>=fence.length&&!marker[2].trim())fence=null;return line}
  if(marker){fence={character:marker[1][0],length:marker[1].length};return line}
  if(/^(?: {4}|\t)/.test(line))return line;
  return lineText(line);
 }).join('');
}

/** Show cumulative search time only while searching; otherwise show this turn. */
export function taskTiming(task:any,clock:number):{kind:'search'|'turn',seconds:number}{
 if(task?.live&&task.phase==='search'){
  const elapsed=Number(task.progress?.total_elapsed_seconds)||0;
  const anchor=Math.max(Number(task.progress?.time)||0,Number(task.phase_since)||0,Number(task.started)||0);
  return {kind:'search',seconds:Math.max(0,elapsed)+(anchor?Math.max(0,clock-anchor):0)};
 }
 if(task?.live){const started=Number(task.started)||0;return {kind:'turn',seconds:started?Math.max(0,clock-started):0}}
 return {kind:'turn',seconds:Math.max(0,Number(task?.elapsed_seconds)||0)};
}
