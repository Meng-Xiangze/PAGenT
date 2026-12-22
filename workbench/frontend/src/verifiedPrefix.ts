// Project a single accepted branch from recorded receipts. Never source this
// section from model text or independent drawings.
import type {BoundaryDrawing} from './ChatChemistry';
export type VerifiedStep = {event:any; before:string[]; after:string[]; photons:number;
 beforeDepictions?:Array<BoundaryDrawing|null>; afterDepictions?:Array<BoundaryDrawing|null>};
export type VerifiedPrefix = {steps:VerifiedStep[]; targetReached:boolean; missingEarlier:boolean};
function project(event:any, view:any):VerifiedStep|null {
 if(!Array.isArray(view?.before)||!view.before.length||!Array.isArray(view?.after)||!view.after.length)return null;
 return {event,before:view.before,after:view.after,photons:event?.photons||0,
  beforeDepictions:view.before_depictions,afterDepictions:view.after_depictions};
}
export function verifiedPrefix(events:any[]):VerifiedPrefix {
 const empty=():VerifiedPrefix=>({steps:[],targetReached:false,missingEarlier:false});
 let active=empty(),task='';
 const byPrefix=new Map<string,VerifiedPrefix>();
 const seen=new Set<string>();
 for(const item of events){
  if(item.kind!=='tool_end'||!item.result)continue;
  if(item.call_id&&seen.has(item.call_id))continue;
  if(item.call_id)seen.add(item.call_id);
  const r=item.result;
  if(item.tool==='build_search_task'&&r.validated&&r.task_digest){
   if(task!==r.task_digest){task=r.task_digest;active=empty();byPrefix.clear()}
  }else if(item.tool==='select_intermediate'&&r.status==='selected'){
   if(task&&r.task_digest!==task)continue;
   if(Array.isArray(r.verified_mechanism)){
    const steps=r.verified_mechanism.map((row:any)=>project(row.event,row.reaction_view)).filter(Boolean) as VerifiedStep[];
    active={steps,targetReached:false,missingEarlier:steps.length!==r.verified_mechanism.length};
   }else active=byPrefix.get(r.prefix_digest)??{...empty(),missingEarlier:true};
  }else if(item.tool==='verify_step'&&r.pool){
   continue;
  }else if(item.tool==='verify_step'&&r.status==='accepted'){
   if(task&&r.task_used&&task!==r.task_used)continue;
   if(item.arguments?.state_id==='start')active=empty();
   const chemical=r.chemical_step??(r.step_kind==='chemical'||['bond_reaction','chemical_reaction','hydrogen_transfer'].includes(r.event?.event_kind));
   if(chemical){
    const step=project(r.event,r.reaction_view);
    active=step?{...active,steps:[...active.steps,step]}:{...active,missingEarlier:true};
   }
   active={...active,targetReached:!!r.target_reached};
  }else if(item.tool==='search_gap'&&r.applied_steps?.length){
   if(task&&r.task_used&&task!==r.task_used)continue;
   const steps=[...active.steps];let missingEarlier=active.missingEarlier;
   for(const e of r.applied_steps){
    if(e.chemical_step===false||['context_expansion','ambient_dioxygen_supply'].includes(e.event_kind))continue;
    const step=project(e,e.reaction_view);
    if(step)steps.push(step);else missingEarlier=true;
   }
   active={steps,targetReached:!!r.target_reached,missingEarlier};
  }else continue;
  if(r.prefix_digest)byPrefix.set(r.prefix_digest,active);
 }
 return active;
}
