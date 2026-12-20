import React,{useState} from 'react';
import {AlertCircle,ArrowRight,Check,HelpCircle,LoaderCircle,Minus,X} from 'lucide-react';
import {pendingStep,type ActivityRecord} from './activity';
import './verifyStepActivity.css';
import {o2TermLabel,speciesURL,type BoundaryDrawing} from './ChatChemistry';

const enumerationMissReasons=new Set([
 'No enumerated event has those bond changes or products',
 'No enumerated event matches that returned event_id and the supplied filters',
]);
const reasonZh:Record<string,string>={
 'More than one legal event matches. Choose the mapped bond_changes or one returned event_id.':'有多个合法反应符合这次提交，需选定原子位点再验证。',
};
const reasonByCode:Record<string,[string,string]>={
 invalid_mapped_edits:['提交的原子对或键变化格式无效。','The submitted atom pair or bond change is invalid.'],
 invalid_product_smiles:['有产物结构无法解析。','A submitted product structure could not be parsed.'],
 submitted_products_inventory_mismatch:['提交的产物与已有的物料记录不符。','The submitted products do not match the recorded inventory.'],
 mapped_state_mismatch:['原子编号或反应前键级与当前结构不符；这不是规则拒绝。','The atom maps or before bond orders do not match the current structure; this is not a rule rejection.'],
 matching_bond_edits_excluded_by_options:['引擎有同样的改键，但提交的反应族或条件不匹配。','The engine enumerated the same bond changes, but the submitted rule family or options did not match.'],
 matching_bond_edits_different_products:['引擎有同样的改键，但生成物与提交的产物不匹配。','The engine enumerated the same bond changes, but not the submitted products.'],
 returned_event_does_not_match:['事件编号和提交内容与当前状态不匹配。','The selected event and proposal did not match the current state.'],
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
 if(row.result?.step_withdrawn)return 'withdrawn';
 if(pendingStep(row.result?.status))return 'awaiting-commit';
 if(row.result?.status==='accepted')return 'accepted';
 if(row.result?.status==='rejected'){
  if(row.result?.continuation_required)return 'needs-context';
  return enumerationMissReasons.has(row.result?.reason)?'unmatched':'rejected';
 }
 if(row.result?.status==='ambiguous')return 'ambiguous';
 if(row.result?.status==='deferred')return 'deferred';
 return 'unknown';
}
const labels={
 accepted:['已通过','Accepted'],rejected:['未通过','Rejected'],
 unmatched:['规则未匹配','No rule match'],'needs-context':['待展开链段','Chain expansion needed'],ambiguous:['待选定位点','Site selection needed'],
 'tool-error':['工具错误','Tool error'],interrupted:['已中断','Interrupted'],running:['验证中','Checking'],
 offline:['状态待更新','Status unavailable'],deferred:['未执行','Not run'],unknown:['暂无验证结论','No verification outcome'],
 'awaiting-commit':['待提交','Pending commit'],withdrawn:['已撤回','Withdrawn'],
};
function outcomeNote(r:any,status:string,zh:boolean){
 const n=`n = ${r.n}`;
 if(status==='withdrawn')return zh?`${n}，已撤回。`:`${n}, withdrawn.`;
 if(status==='awaiting-commit')return zh?'候选步骤通过规则核验，物料池尚未更新。':'The proposed step passed the rule check. The pool is unchanged.';
 if(status==='accepted')return zh?'步骤已提交，物料池已更新。':'Step committed. The pool has been updated.';
 return zh?`${n}，未通过。物料池不变，n 不变。`:`${n}, not accepted. The pool is unchanged and n is unchanged.`;
}
function rearrangementNote(r:any,a:any,zh:boolean){
 const decision=r.rearrangement_decision||a.rearrangement_decision;
 if(!decision&&!r.electron_rearrangement&&!a.electron_rearrangement)return '';
 if(decision==='none_needed'){
  const reason=r.reason_no_rearrangement||a.reason||'';
  return zh?`电子重排：不需要。${reason?`理由：${reason}`:''}`:`Electronic rearrangement: none needed.${reason?` Reason: ${reason}`:''}`;
 }
 const raw=r.electron_rearrangement;
 const requested=(raw&&typeof raw==='object'&&raw.requested)||a.electron_rearrangement||raw||{};
 const bonds=Array.isArray(requested.bonds)?requested.bonds:[];
 const atoms=Array.isArray(requested.atoms)?requested.atoms:[];
 const bondText=bonds.map((b:any)=>`#${(b.atoms||[]).join('–#')} → ${b.order}`).join(zh?'；':'; ');
 const atomText=atoms.map((x:any)=>`#${x.atom}`+(x.unpaired_electrons!=null?` ·${x.unpaired_electrons}`:'')+(x.formal_charge!=null?` ${x.formal_charge}`:'')).join(zh?'；':'; ');
 const bits=[bondText,atomText].filter(Boolean).join(zh?'；':'; ');
 return zh?`电子重排：${bits||'已提交'}`:`Electronic rearrangement: ${bits||'submitted'}`;
}
function SpeciesStructure({smiles,count,zh,depiction,term}:{smiles:string,count:number,zh:boolean,depiction?:BoundaryDrawing|null,term?:string|null}){
 const text=o2TermLabel(term,smiles);
 const [unavailable,setUnavailable]=useState(false);
 return <div className="verify-species-structure">
  {text?<span className="o2-species">{text}</span>
   :!unavailable&&smiles.length<=1200?<img src={speciesURL(smiles,depiction)} loading="lazy" decoding="async"
    alt={zh?`结构：${smiles}`:`Chemical structure: ${smiles}`} onError={()=>setUnavailable(true)}/>:<code>{smiles}</code>}
  {count>1&&<span className="verify-species-count"> × {count}</span>}
 </div>;
}
function Species({values,fallback,zh,depictions,terms}:{values:string[],fallback:string,zh:boolean,depictions?:Array<BoundaryDrawing|null>,terms?:Array<string|null>}){
 const counts=new Map<string,{value:string,depiction?:BoundaryDrawing|null,term?:string|null,count:number}>();
 for(const [i,value] of values.entries()){
  const depiction=depictions?.[i], term=terms?.[i], key=speciesURL(value,depiction,term);
  const row=counts.get(key);
  if(row)row.count++;else counts.set(key,{value,depiction,term,count:1});
 }
 return values.length?<div className="verify-species">{[...counts].map(([key,{value,depiction,term,count}],i)=><div className="verify-species-item" key={key}>
  {i>0&&<span className="verify-species-plus" aria-hidden="true">+</span>}
  <SpeciesStructure smiles={value} count={count} zh={zh} depiction={depiction} term={term}/>
 </div>)}</div>:<span className="verify-missing">{fallback}</span>;
}
function poolAtom(atom:any){
 const bits=[`${atom?.element}${atom?.number}`];
 if(atom?.formal_charge)bits.push(atom.formal_charge>0?`+${atom.formal_charge}`:`${atom.formal_charge}`);
 if(atom?.unpaired_electrons)bits.push(`·${atom.unpaired_electrons}`);
 if(atom?.hydrogen)bits.push(`H${atom.hydrogen}`);
 return bits.join('');
}
function PoolReceipt({row,zh,duration,attempt,status}:{row:ActivityRecord,zh:boolean,duration:string,attempt?:number,status:string}){
 const r=row.result||{},a=row.arguments||{};
 const pool=r.pool||{};
 const problems=(Array.isArray(r.problems)?r.problems:[]).filter((p:any)=>p?.code!=='expert_notes_review');
 const change=r.verified_change||{};
 const replaced=r.replaced||{};
 const Icon=status==='accepted'?Check:status==='rejected'?X:status==='running'?LoaderCircle:status==='awaiting-commit'?HelpCircle:Minus;
 const step=r.accepted_step??r.n;
 const title=step==null?(zh?'反应步骤':'Reaction step'):(zh?'第 '+step+' 步':'Step '+step);
 // The accepted step's own consumed and created pool molecules, as the server's reaction view gives them.
 const view=r.reaction_view;
 const before=strings(view?.before),after=strings(view?.after);
 const showEquation=(status==='accepted'||status==='awaiting-commit'||status==='withdrawn')&&(before.length>0||after.length>0);
 const rearr=rearrangementNote(r,a,zh);
 return <article className="verify-step-card" data-verify-outcome={status} aria-label={a.check_id||r.rule_checked_call_id?'commit_step':'check_steps'}>
  <div className="verify-step-head">
   {attempt!==undefined&&<span className="verify-attempt">{String(attempt).padStart(2,'0')}</span>}
   <strong>{title}</strong>
   <span className="verify-status"><Icon size={14} aria-hidden="true" className={status==='running'?'agent-spinner':undefined}/>{(labels as Record<string,string[]>)[status]?.[zh?0:1]||status}</span>
   <span className="verify-duration">{duration}</span>
  </div>
  {showEquation&&<div className="verify-equation">
   <div><small>{zh?'反应前':'Reactants'}</small><Species zh={zh} values={before} depictions={view?.before_depictions} terms={view?.before_terms} fallback={zh?'未记录反应物':'Reactants not recorded'}/></div>
   <ArrowRight className="verify-arrow" size={23} aria-hidden="true"/>
   <div><small>{status==='awaiting-commit'?(zh?'暂定产物':'Proposed products'):(zh?'反应后':'Verified products')}</small><Species zh={zh} values={after} depictions={view?.after_depictions} terms={view?.after_terms} fallback={zh?'未记录产物':'Products not recorded'}/></div>
  </div>}
  <p className="verify-outcome-note">{outcomeNote(r,status,zh)}</p>
  {r.commit_reason&&<p className="verify-outcome-note" dir="auto"><strong>{zh?'保留依据':'Rationale'}</strong>　{r.commit_reason}</p>}
  {rearr?<p className="verify-outcome-note">{rearr}</p>:null}
  {typeof r.expert_notes_review==='string'&&<p className="verify-outcome-note" style={{whiteSpace:'pre-wrap'}}>{r.expert_notes_review}</p>}
  {status==='accepted'&&change.bond_changes&&<p className="verify-edits"><strong>{zh?'已验证的键变化：':'Verified bond changes: '}</strong>
   {(change.bond_changes||[]).map((e:any)=>`#${(e.atoms||e.atom_maps||[]).join('–#')}  ${e.order??`${e.before}→${e.after}`}`).join(zh?'；':'; ')}</p>}
  {status==='accepted'&&Array.isArray(change.atom_changes)&&change.atom_changes.length>0&&<p className="verify-edits"><strong>{zh?'原子：':'Atoms: '}</strong>
   {change.atom_changes.map((e:any)=>`#${e.atom}`+(e.unpaired_electrons!=null?` ·${e.unpaired_electrons}`:'')+(e.hydrogen!=null?` H${e.hydrogen}`:'')+(e.formal_charge!=null?` ${e.formal_charge}`:'')).join(zh?'；':'; ')}</p>}
  {status==='accepted'&&Array.isArray(change.new_atoms)&&change.new_atoms.length>0&&<p className="verify-edits"><strong>{zh?'新原子由池子编号：':'New atoms numbered by the pool: '}</strong>
   {change.new_atoms.map((e:any)=>`${e.element} `+((e.bonded_to||[]).map((b:any)=>`#${b.atom}`).join(','))).join(zh?'；':'; ')}</p>}
  {status==='accepted'&&change.family&&<p className="verify-edits"><strong>{zh?'规则：':'Rule: '}</strong>{change.family}</p>}
  {status==='accepted'&&replaced.consumed_mol_ids&&<p className="verify-edits"><strong>{zh?'替换：':'Replaced: '}</strong>
   {(replaced.consumed_mol_ids||[]).join(', ')}
   {(replaced.new_molecules||[]).map((m:any)=>` → ${m.mol_id} [${(m.atoms||[]).join(',')}]`+((m.from_open_sites||[]).length?` `+(m.from_open_sites.map((s:any)=>`${s.was}→${s.now}@${s.atom}`).join(', ')):'')).join('')}</p>}
  {problems.length>0&&<div className="verify-outcome-note">{problems.map((p:any,i:number)=><p key={i}>{p.message||p.code}</p>)}</div>}
  {Array.isArray(pool.molecules)&&pool.molecules.length>0&&<details className="verify-step-details">
   <summary>{zh?'完整物料池':'Complete pool'}</summary>
   {pool.molecules.map((m:any)=><p className="verify-edits" key={m.mol_id}><strong>{m.mol_id}</strong>{' '}
    {(m.atoms||[]).map(poolAtom).join(' ')}
    {(m.bonds||[]).length?` | `+(m.bonds.map((b:any)=>`#${b.atoms[0]}–#${b.atoms[1]} ${b.order}`).join(', ')):''}
    {(m.open_sites||[]).length?` | `+(m.open_sites.map((s:any)=>`${s.site}@${s.atom}`).join(', ')):''}
    {m.electronic_state?` | ${m.electronic_state}`:''}</p>)}
  </details>}
  <details className="tool-io"><summary>{zh?'输入与输出':'Input and output'}</summary><pre>{JSON.stringify({input:a,output:r},null,2)}</pre></details>
 </article>;
}
export default function VerifyStepActivity({row,state,zh,duration,connectionLost,attempt}:{row:ActivityRecord,state?:string,zh:boolean,duration:string,connectionLost:boolean,attempt?:number}){
 const status=statusOf(row,state,connectionLost);
 if(row.result?.pool)return <PoolReceipt row={row} zh={zh} duration={duration} attempt={attempt} status={status}/>;
 const isAccepted=status==='accepted',isRejected=status==='rejected',isAmbiguous=status==='ambiguous',isUnmatched=status==='unmatched';
 const r=row.result||{},a=row.arguments||{},view=r.reaction_view;
 const isMixture=view?.before_kind==='mixture';
 const before=strings(view?.before),after=isAccepted?strings(isMixture?view?.after:view?.after??r.event?.products):strings(view?.after??a.products);
 const family=isAccepted?r.event?.family:a.family;
 const stepSummary=typeof a.step_summary==='string'&&a.step_summary.trim()?a.step_summary:'';
 const supply=isAccepted&&r.step_kind==='supply';
 const title=supply?(zh?'补入氧气':'Oxygen supplied'):(zh?'反应验证':'Reaction check');
 const reason=typeof r.reason==='string'?r.reason:'';
 const proposal=typeof a.route_hypothesis==='string'&&a.route_hypothesis.trim()?a.route_hypothesis:'';
 const changes=isAccepted?r.event?.bond_changes:a.bond_changes;
 const edits=Array.isArray(changes)?changes.filter(x=>Array.isArray(x?.atom_maps)&&x.atom_maps.length===2&&x.atom_maps.every(Number.isInteger)&&Number.isFinite(x.before)&&Number.isFinite(x.after)):[];
 const Icon=isAccepted?Check:isRejected?X:isAmbiguous||isUnmatched||status==='needs-context'?HelpCircle:status==='tool-error'?AlertCircle:status==='running'?LoaderCircle:Minus;
 const count=Number(r.matching_event_count);
 const outcome=status==='needs-context'?(zh?'当前链段需要先展开，再核对这一步。':'Expand the chain segment before checking this step.'):
  isUnmatched?(zh?'当前规则和状态下没有枚举到这一步，未能验证。':'No event matched under the current rules and state. This step was not verified.'):
  isRejected||isAmbiguous?(reasonByCode[r.reason_code]?.[zh?0:1]||(reason&&(zh?reasonZh[reason]||reason:reason))):
  status==='tool-error'&&row.error?errorText(row.error,zh):status==='deferred'&&typeof r.next_action==='string'?r.next_action:'';
 const io={input:row.arguments??null,output:row.error?{...row.result,error:row.error}:(row.result??null)};
 const productLabel=isAccepted?(zh?'反应后':'Verified products'):(zh?'拟议产物（未验证）':'Proposed products (unverified)');
 const productFallback=isAccepted?(zh?'未记录产物':'Products not recorded'):(zh?'未提交产物结构':'No product structures supplied');
 const actualOrProposedProducts=isMixture?strings(isAccepted?r.event?.products:view?.after??a.products):after;
 const equation=<div className="verify-equation">
  <div><small>{isMixture?(zh?'验证前混合物':'Mixture before check'):(zh?'反应前':'Reactants')}</small>
  <Species zh={zh} values={before} depictions={view?.before_depictions} fallback={isMixture?(zh?'未记录验证前混合物':'Starting mixture not recorded'):(zh?'未记录反应物':'Reactants not recorded')}/></div>
  <ArrowRight className="verify-arrow" size={23} aria-hidden="true"/>
  <div><small>{isMixture&&isAccepted?(zh?'验证后混合物':'Mixture after check'):productLabel}</small>
  <Species zh={zh} values={after} depictions={view?.after_depictions} fallback={isMixture&&isAccepted?(zh?'未记录验证后混合物':'Resulting mixture not recorded'):productFallback}/></div>
 </div>;
 return <article className="verify-step-card" data-verify-outcome={status} aria-label="verify_step">
  <div className="verify-step-head">
   {attempt!==undefined&&<span className="verify-attempt">{String(attempt).padStart(2,'0')}</span>}
   <strong>{title}</strong><span className="verify-status"><Icon size={14} aria-hidden="true" className={status==='running'?'agent-spinner':undefined}/>{supply?(zh?'已补入':'Supplied'):labels[status][zh?0:1]}</span>
   <span className="verify-duration">{duration}</span>
  </div>
  {stepSummary&&<p className="verify-step-summary" dir="auto">{stepSummary}</p>}
  {supply?<div className="verify-equation verify-products-only"><Species zh={zh} values={after} fallback={zh?'氧气':'Dioxygen'}/></div>:!isMixture?equation:actualOrProposedProducts.length>0&&<div className="verify-equation verify-products-only">
   <div><small>{productLabel}</small><Species zh={zh} values={actualOrProposedProducts} fallback={productFallback}/></div>
  </div>}
  {outcome&&<p className="verify-outcome-note">{outcome}</p>}
  {isAmbiguous&&Number.isInteger(count)&&count>1&&<p className="verify-outcome-note">{zh?`匹配 ${count} 个候选反应；尚未采用任何一个。`:`${count} event matches; none selected yet.`}</p>}
  {(isMixture||edits.length>0||proposal||family)&&<details className="verify-step-details">
   <summary>{zh?'反应核对细节':'Step check details'}</summary>
   {isMixture&&equation}
   {family&&<p className="verify-edits"><strong>{zh?'规则类型：':'Rule family: '}</strong>{family}</p>}
   {edits.length>0&&<p className="verify-edits"><strong>{isAccepted?(zh?'键变化：':'Bond changes: '):(zh?'拟议键变化：':'Proposed bond changes: ')}</strong>
    {edits.map((e:any)=>`#${e.atom_maps.join('–#')}  ${e.before}→${e.after}`).join(zh?'；':'; ')}</p>}
   {proposal&&<p className="verify-proposal"><strong>{zh?'候选路线：':'Candidate route: '}</strong>{proposal}</p>}
  </details>}
  <details className="tool-io"><summary>{zh?'输入与输出':'Input and output'}</summary><pre>{JSON.stringify(io,null,2)}</pre></details>
 </article>;
}
