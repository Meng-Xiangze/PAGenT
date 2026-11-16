"""Comparable complete-inventory profiles. Missing values are never zero."""
from pathlib import Path
from .store import read,write,PROTOCOL

def export(root):
 root=Path(root);p=read(root/'project.json');profiles=[]
 def energy(mid):
  ts=[t for t in p['tasks'].values() if t['model_id']==mid and t['state']=='COMPLETED'];sp=next((t['result'] for t in reversed(ts) if t['operation']=='singlepoint'),None);f=next((t['result'] for t in reversed(ts) if t['operation']=='frequency' and t['result'].get('minimum_supported')),None)
  return (sp['energy_hartree'] if sp else None,f['zpe_scaled_hartree'] if f else None)
 for path in p['paths']:
  rows=[]
  for i,inventory in enumerate(path.get('model_inventories',[])):
   if i and sorted(inventory)==sorted(path['model_inventories'][i-1]):continue
   es=[energy(mid) for mid in inventory];e=sum(v[0] for v in es) if all(v[0] is not None for v in es) else None;z=sum(v[1] for v in es) if all(v[1] is not None for v in es) else None
   rows.append({'step':i,'inventory':inventory,'electronic_hartree':e,'electronic_scaled_zpe_hartree':e+z if e is not None and z is not None else None,'pending':[mid for mid,v in zip(inventory,es) if None in v]})
  profiles.append({'path':path['id'],'generator_rank':path['generator_rank'],'rows':rows,'events':[{'id':eid,'assessment':p['events'][eid]['assessment'],'barrier_hartree':None} for eid in path['events']]})
 # Verified TS peaks include the untouched spectator inventory, never just reactive fragments.
 for profile,path in zip(profiles,p['paths']):
  profile['transition_states']=[]
  for index,eid in enumerate(path['events']):
   event=p['events'][eid]
   if event['assessment']!='ts_supported' or not event.get('ts_model'):continue
   mid=event['ts_model'];maps=set(p['models'][mid]['maps']);inventory=path['model_inventories'][index]
   reacting=[m for m in inventory if set(p['models'][m]['maps'])&maps]
   if {a for m in reacting for a in p['models'][m]['maps']}!=maps:continue
   spectator=[m for m in inventory if m not in reacting];values=[energy(m) for m in spectator]
   tasks=[t for t in p['tasks'].values() if t['model_id']==mid and t['state']=='COMPLETED'];sp=next((t['result'] for t in reversed(tasks) if t['operation']=='singlepoint'),None);freq=next((t['result'] for t in reversed(tasks) if t['operation']=='frequency' and t['result'].get('ts_frequency_candidate')),None)
   e=sp['energy_hartree']+sum(x[0] for x in values) if sp and all(x[0] is not None for x in values) else None
   ez=e+freq['zpe_scaled_hartree']+sum(x[1] for x in values) if e is not None and freq and all(x[1] is not None for x in values) else None
   profile['transition_states'].append({'event_id':eid,'step':index+.5,'spectators':spectator,'electronic_hartree':e,'electronic_scaled_zpe_hartree':ez,'connection_method':'agent-reviewed mapped bidirectional displacement optimizations; not IRC'})
 reference=profiles[0]['rows'][0] if profiles and profiles[0]['rows'] else {}
 for profile in profiles:
  for row in profile['rows']+profile['transition_states']:
   for key in ('electronic_hartree','electronic_scaled_zpe_hartree'):
    row[key.replace('_hartree','_relative_kj_mol')]=(row[key]-reference[key])*2625.4996394799 if row[key] is not None and reference.get(key) is not None else None
 out=root/'export';out.mkdir(exist_ok=True);payload={'schema':'polymer-dft-assessment-v1','status':'unvalidated_framework','source_sha256':p['source_sha256'],'protocol':PROTOCOL,'window':p['comparison_window'],'profiles':profiles,'models':p['models'],'tasks':p['tasks'],'events':p['events'],'pending':p['pending']};from .completeness import assess
 payload['delivery_review']=assess(p,profiles);write(out/'results.json',payload);write(out/'delivery_review.json',payload['delivery_review'])
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 for key,name in [('electronic_relative_kj_mol','electronic'),('electronic_scaled_zpe_relative_kj_mol','electronic_scaled_zpe')]:
  fig,ax=plt.subplots(figsize=(9,5),layout='constrained')
  for profile in profiles:
   rows=profile['rows'];line=ax.plot([],[],label=profile['path'])[0];color=line.get_color()
   for row in rows:
    x=row['step'];y=row[key]
    if y is None:ax.text(x,.05,'pending',transform=ax.get_xaxis_transform(),rotation=45,color=color);continue
    ax.plot([x-.2,x+.2],[y,y],color=color)
   for peak in profile['transition_states']:
    if peak[key] is not None:ax.plot(peak['step'],peak[key],'^',color=color)
   for a,b in zip(rows,rows[1:]):
    if a[key] is not None and b[key] is not None:ax.plot([a['step']+.2,b['step']-.2],[a[key],b[key]],'--',color=color,alpha=.5)
  ax.set(xlabel='Inventory step (not a reaction coordinate)',ylabel='Relative energy / kJ mol$^{-1}$',title=name+'; unverified barriers not plotted');ax.legend();fig.savefig(out/(name+'.png'),dpi=180);fig.savefig(out/(name+'.svg'));plt.close(fig)
 (out/'REPORT.md').write_text('# DFT refinement — unvalidated framework\n\nFigures compare conserved inventories; dashed lines are not barriers.\n\n'+ '\n'.join('- '+x for x in p['pending'])+'\n\nDelivery completeness: delivery_review.json. Chemical reviews and raw records: results.json. Missing calculations remain pending.\n',encoding='utf-8')
 return {'directory':str(out),'profiles':len(profiles)}
