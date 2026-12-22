import type {Language} from './i18n';

function photonText(key:string,digits:string,lang:Language){
 const n=Number(digits);
 if(lang==='en')return key==='max_photons'?(n===0?'no light':`up to ${n} photon${n===1?'':'s'}`):(n===0?'No photon absorbed':`${n} photon absorption(s)`);
 return key==='max_photons'?(n===0?'不涉及光照':`最多 ${n} 个光子`):(n===0?'未吸光':`吸光${n}次`);
}

export function lightLabel(n:number|null|undefined,lang:Language){
 if(n===undefined)return lang==='zh'?'未指定光照':'Unspecified';
 if(n===null)return lang==='zh'?'光照':'Open illumination';
 if(n===0)return lang==='zh'?'无光':'Dark';
 return lang==='zh'?`最多 ${n} 个光子`:`Up to ${n} photon${n===1?'':'s'}`;
}
export function stopLabel(job:any,lang:Language){
 if(!job)return '';
 const search=job.search||{};
 if(job.mode==='network')return lang==='zh'?'按深度与预算展开':'Depth and budget';
 const time=search.time_budget_seconds==null?(lang==='zh'?'不限时':'no time limit'):`${search.time_budget_seconds} s`;
 const count=search.stop_after_paths;
 const paths=count==null||count>=2147483647?(lang==='zh'?`固定深度 ${search.depth??''}`:`fixed depth ${search.depth??''}`):(lang==='zh'?`目标：命中 ${count} 条即停`:`stop at ${count} path${count===1?'':'s'}`);
 return `${paths} · ${time}`;
}
export function targetPrimary(job:any,lang:Language){
 const target=job?.target;
 if(!target)return lang==='zh'?'无目标网络展开':'Untargeted network';
 if(target.name)return String(target.name);
 if(target.formula)return String(target.formula);
 return lang==='zh'?'目标结构':'Target structure';
}
export function targetSecondary(job:any){
 const target=job?.target;if(!target)return '';
 const parts:string[]=[];
 if(target.name&&target.formula)parts.push(String(target.formula));
 const raw=String(target.smiles||target.smarts||'');
 if(raw&&raw!==target.name&&raw!==target.formula)parts.push(raw);
 return parts.join(' · ');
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
 if(task?.progress&&(task.progress.expanded!=null||task.progress.changed_at!=null)&&['paused','interrupted','no_hit','generation_reviewed','reported','error','needs_attention'].includes(task.status))return {kind:'search',seconds:Math.max(0,Number(task.progress.total_elapsed_seconds)||0)}
 return {kind:'turn',seconds:Math.max(0,Number(task?.elapsed_seconds)||0)};
}
