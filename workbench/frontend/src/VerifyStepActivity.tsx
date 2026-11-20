import React,{useState} from 'react';
import {AlertCircle,ArrowRight,Check,HelpCircle,LoaderCircle,Minus,X} from 'lucide-react';
import type {ActivityRecord} from './activity';
import './verifyStepActivity.css';

const familyZh:Record<string,string>={
 'H atom abstraction':'氢原子夺取','triplet O2 H abstraction':'三重态氧夺氢',
 'triplet O2 radical capture':'三重态氧捕获自由基','singlet O2 radical capture':'单线态氧捕获自由基',
 'radical addition to pi bond':'自由基对 π 键加成','intramolecular H migration':'分子内氢迁移',
 'radical recombination':'自由基复合','radical disproportionation':'自由基歧化',
 'sigma homolysis':'单键均裂','beta scission':'β 裂解','peroxide photodissociation':'过氧化物光解',
 'proton transfer':'质子转移','atom abstraction':'原子夺取',
 'acyl radical decarbonylation':'酰基自由基脱羰','peroxy radical addition to CO':'过氧自由基对一氧化碳加成',
 'carbonyl electronic excitation':'羰基吸光激发','excited carbonyl alpha cleavage':'激发态羰基 α 断键',
 'nucleophilic carbonyl addition':'亲核加成羰基','tetrahedral carbonyl elimination':'四面体中间体消除',
 'sp3 nucleophilic substitution':'亲核取代','E2 elimination':'E2 消除',
};
const reasonZh:Record<string,string>={
 'No enumerated event has those bond changes or products':'当前状态下，没有合法反应与提交的键变化或产物完全匹配。',
 'No enumerated event matches that returned event_id and the supplied filters':'当前状态下，没有合法反应同时匹配指定的事件编号和筛选条件。',
 'More than one legal event matches. Choose the mapped bond_changes or one returned event_id.':'有多个合法反应符合这次提交，需选定原子位点再验证。',
};
const toolErrorZh:Record<string,string>={
 'Give bond_changes, products, or a returned event_id for the step':'没有提交键变化、产物或工具返回的反应事件编号。',
};
function strings(value:unknown):string[]{
 return Array.isArray(value)?value.filter((s):s is string=>typeof s==='string'&&!!s.trim()):[];
}
function errorText(error:string,zh:boolean){
 if(!zh)return error;
 if(error.startsWith('Missing polymer state descriptor:'))return '引擎未能读取聚合物状态。这不是反应不符合规则的判定。';
 return toolErrorZh[error]||error;
}
function statusOf(row:ActivityRecord,state:string|undefined,connectionLost:boolean){
 if(state==='error')return 'tool-error';
 if(state==='interrupted')return 'interrupted';
 if(state==='running')return connectionLost?'offline':'running';
 if(row.result?.status==='accepted')return 'accepted';
 if(row.result?.status==='rejected')return 'rejected';
 if(row.result?.status==='ambiguous')return 'ambiguous';
 if(row.result?.status==='deferred')return 'deferred';
 return 'unknown';
}
const labels={
 accepted:['已通过','Accepted'],rejected:['未通过','Rejected'],ambiguous:['待选定位点','Site selection needed'],
 'tool-error':['工具错误','Tool error'],interrupted:['已中断','Interrupted'],running:['验证中','Checking'],
 offline:['状态待更新','Status unavailable'],deferred:['未执行','Not run'],unknown:['暂无验证结论','No verification outcome'],
};
function SpeciesStructure({smiles,count,zh}:{smiles:string,count:number,zh:boolean}){
 const [unavailable,setUnavailable]=useState(false);
 return <div className="verify-species-structure">
  {!unavailable&&smiles.length<=1200?<img src={'/api/structures/species.svg?smiles='+encodeURIComponent(smiles)} loading="lazy" decoding="async"
    alt={zh?`结构：${smiles}`:`Chemical structure: ${smiles}`} onError={()=>setUnavailable(true)}/>:<code>{smiles}</code>}
  {count>1&&<span className="verify-species-count"> × {count}</span>}
 </div>;
}
function Species({values,fallback,zh}:{values:string[],fallback:string,zh:boolean}){
 const counts=new Map<string,number>();
 for(const value of values)counts.set(value,(counts.get(value)||0)+1);
 return values.length?<div className="verify-species">{[...counts].map(([value,count],i)=><React.Fragment key={value}>
  {i>0&&<span className="verify-species-plus" aria-hidden="true">+</span>}
  <SpeciesStructure smiles={value} count={count} zh={zh}/>
 </React.Fragment>)}</div>:<span className="verify-missing">{fallback}</span>;
}
export default function VerifyStepActivity({row,state,zh,duration,connectionLost,attempt}:{row:ActivityRecord,state?:string,zh:boolean,duration:string,connectionLost:boolean,attempt?:number}){
 const status=statusOf(row,state,connectionLost);
 const isAccepted=status==='accepted',isRejected=status==='rejected',isAmbiguous=status==='ambiguous';
 const r=row.result||{},a=row.arguments||{},view=r.reaction_view;
 const isMixture=view?.before_kind==='mixture';
 const before=strings(view?.before),after=isAccepted?strings(isMixture?view?.after:view?.after??r.event?.products):strings(view?.after??a.products);
 const family=isAccepted?r.event?.family:a.family;
 const title=typeof family==='string'&&family.trim()?(zh?(familyZh[family]||'逐步验证'):family):(zh?'逐步验证':'Step verification');
 const reason=typeof r.reason==='string'?r.reason:'';
 const proposal=typeof a.route_hypothesis==='string'&&a.route_hypothesis.trim()?a.route_hypothesis:'';
 const changes=isAccepted?r.event?.bond_changes:a.bond_changes;
 const edits=Array.isArray(changes)?changes.filter(x=>Array.isArray(x?.atom_maps)&&x.atom_maps.length===2&&x.atom_maps.every(Number.isInteger)&&Number.isFinite(x.before)&&Number.isFinite(x.after)):[];
 const Icon=isAccepted?Check:isRejected?X:isAmbiguous?HelpCircle:status==='tool-error'?AlertCircle:status==='running'?LoaderCircle:Minus;
 const count=Number(r.matching_event_count);
 const outcome=isRejected||isAmbiguous?(reason&&(zh?reasonZh[reason]||reason:reason)):
  status==='tool-error'&&row.error?errorText(row.error,zh):status==='deferred'&&typeof r.next_action==='string'?r.next_action:'';
 const io={input:row.arguments??null,output:row.error?{...row.result,error:row.error}:(row.result??null)};
 return <article className="verify-step-card" data-verify-outcome={status} aria-label="verify_step">
  <div className="verify-step-head">
   {attempt!==undefined&&<span className="verify-attempt">{String(attempt).padStart(2,'0')}</span>}
   <strong>{title}</strong><span className="verify-status"><Icon size={14} aria-hidden="true" className={status==='running'?'agent-spinner':undefined}/>{labels[status][zh?0:1]}</span>
   <span className="verify-duration">{duration}</span>
  </div>
  <div className="verify-equation">
   <div><small>{isMixture?(zh?'验证前混合物':'Mixture before check'):(zh?'反应前':'Reactants')}</small>
   <Species zh={zh} values={before} fallback={isMixture?(zh?'未记录验证前混合物':'Starting mixture not recorded'):(zh?'未记录反应物':'Reactants not recorded')}/></div>
   <ArrowRight className="verify-arrow" size={23} aria-hidden="true"/>
   <div><small>{isAccepted?(isMixture?(zh?'验证后混合物':'Mixture after check'):(zh?'反应后':'Verified products')):(zh?'拟议产物（未验证）':'Proposed products (unverified)')}</small>
   <Species zh={zh} values={after} fallback={isAccepted?(isMixture?(zh?'未记录验证后混合物':'Resulting mixture not recorded'):(zh?'未记录产物':'Products not recorded')):(zh?'未提交产物结构':'No product structures supplied')}/></div>
  </div>
  {edits.length>0&&<p className="verify-edits"><strong>{isAccepted?(zh?'键变化：':'Bond changes: '):(zh?'拟议键变化：':'Proposed bond changes: ')}</strong>
   {edits.map((e:any)=>`#${e.atom_maps.join('–#')}  ${e.before}→${e.after}`).join(zh?'；':'; ')}</p>}
  {outcome&&<p className="verify-outcome-note">{outcome}</p>}
  {isAmbiguous&&Number.isInteger(count)&&count>1&&<p className="verify-outcome-note">{zh?`匹配 ${count} 个候选反应；尚未采用任何一个。`:`${count} event matches; none selected yet.`}</p>}
  {proposal&&<p className="verify-proposal"><strong>{zh?'候选路线：':'Candidate route: '}</strong>{proposal}</p>}
  <details className="tool-io"><summary>{zh?'输入与输出':'Input and output'}</summary><pre>{JSON.stringify(io,null,2)}</pre></details>
 </article>;
}
