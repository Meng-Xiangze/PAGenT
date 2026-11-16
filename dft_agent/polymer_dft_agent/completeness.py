"""Mechanical completeness gate, not a scientific-publication certification."""
def assess(p,profiles):
 reports=[]
 for path,profile in zip(p['paths'],profiles):
  missing=[];approximations=[];events=[];models={m for inv in path.get('model_inventories',[]) for m in inv}
  if p.get('comparison_window') is None:missing.append('Common real-atom window/boundary not defined')
  if len(path.get('model_inventories',[]))!=len(path['events'])+1:missing.append('Not every inventory plateau was prepared')
  if 'blocked_after_step' in path:missing.append('Excited/interstate process outside ground-state framework')
  for mid in models:
   tasks=[t for t in p['tasks'].values() if t['model_id']==mid and t['state']=='COMPLETED'];opt=next((t for t in tasks if t['operation']=='optimize'),None);freq=next((t for t in tasks if t['operation']=='frequency'),None);sp=next((t for t in tasks if t['operation']=='singlepoint'),None)
   if not opt or not opt['result'].get('geometry_accepted'):missing.append(mid+': accepted endpoint optimization missing')
   if not freq or not freq['result'].get('minimum_supported'):missing.append(mid+': minimum frequency evidence missing')
   if not sp:missing.append(mid+': final singlepoint missing')
   if p['models'][mid].get('spin_pending'):missing.append(mid+': state assignment unresolved')
  peaks={x['event_id']:x for x in profile.get('transition_states',[])}
  for eid in path['events']:
   ev=p['events'][eid];source=ev['request']['source_event'];status=ev['assessment']
   if source.get('event_kind')=='context_expansion' or not source.get('physical_event',True):events.append({'id':eid,'coverage':'representation_only'});continue
   if status=='skipped_by_policy':approximations.append({'event':eid,'approximation':'TS skipped by explicit project convention; no barrierlessness claim'})
   elif status=='ts_supported':
    peak=peaks.get(eid)
    if not peak or peak['electronic_hartree'] is None or peak['electronic_scaled_zpe_hartree'] is None:missing.append(eid+': verified TS final energy/ZPE or spectator inventory missing')
   else:missing.append(eid+': event evidence incomplete or event not supported ('+status+')')
   events.append({'id':eid,'coverage':status})
  reports.append({'path':path['id'],'delivery_status':'incomplete' if missing else 'complete_under_declared_conventions','barrier_coverage':'incomplete' if missing else 'policy_exemptions_present' if approximations else 'all_required_TS_supported','missing':missing,'declared_exemptions':approximations,'event_coverage':events,'publication_claim':'Ready for scientific review only after completeness and human methodological review; not a publication guarantee','global_approximations':['Finite common window/caps, limited conformers; no bulk-chain convergence claim','Gas phase/explicit local reagents; no continuum solvation','Real collinear internal stability only; BS energies are not pure-singlet eigenenergies','ZPE factor transferred from PBE0 to PBE0-D3(BJ)','TS connections use displaced-mode optimizations, not a validated IRC implementation']})
 return reports
