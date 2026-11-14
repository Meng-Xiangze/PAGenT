"""298.15 K gas enthalpy screening. No DFT, no barriers, no rate ranking.
Unknown molecules: fitted bond-additivity surrogate, NOT Benson/RMG.
Tolerances are engineering margins, NOT statistical confidence intervals.
"""
import ast, csv, json, math, heapq, re
from pathlib import Path
from collections import Counter
import numpy as np
import yaml
import networkx as nx
from rdkit import Chem

BASE=Path(__file__).resolve().parent
SOURCE='https://raw.githubusercontent.com/Cantera/cantera/main/data/gri30.yaml'
T=298.15
ALIASES={'H2':'[H][H]','H':'[H]','O':'[O]','O2':'O=O','OH':'[OH]',
         'H2O':'O','HO2':'O[O]','H2O2':'OO','C':'[C]','CH':'[CH]',
         'CH2':'[CH2]','CH3':'[CH3]','CH4':'C','CO':'[C-]#[O+]',
         'CO2':'O=C=O','HCO':'[CH]=O','CH2O':'C=O','CH2OH':'[CH2]O',
         'CH3O':'C[O]','CH3OH':'CO'}

def mol(s):
    p=Chem.SmilesParserParams(); p.removeHs=False
    return Chem.AddHs(Chem.MolFromSmiles(s,p))
def key(s): return Chem.MolToSmiles(mol(s))

def nasa_h(species):
    th=species['thermo']; ranges=th['temperature-ranges']
    a=th['data'][0 if T<=ranges[1] else 1]
    return 8.314462618*T*(a[0]+a[1]*T/2+a[2]*T*T/3+a[3]*T**3/4+a[4]*T**4/5+a[5]/T)/1000

def signature(b):
    a,c=sorted((b.GetBeginAtom().GetSymbol(),b.GetEndAtom().GetSymbol()))
    return f'{a}-{c}:{int(b.GetBondTypeAsDouble())}'

def library_refs(filename,max_carbon=1):
    """Read literal data only, never execute downloaded library Python."""
    entries=[]
    tree=ast.parse(filename.read_text(encoding='utf-8'))
    for statement in tree.body:
        if not isinstance(statement,ast.Expr) or not isinstance(statement.value,ast.Call): continue
        call=statement.value
        if not isinstance(call.func,ast.Name) or call.func.id!='entry': continue
        fields={k.arg:k.value for k in call.keywords}
        if not all(k in fields for k in ('molecule','thermo','label')): continue
        adjacency=ast.literal_eval(fields['molecule']); thermo=fields['thermo']
        if not isinstance(thermo,ast.Call): continue
        td={k.arg:k.value for k in thermo.keywords}
        try:
            if thermo.func.id=='ThermoData':
                h=ast.literal_eval(td['H298']); H=h[0]*({'kcal/mol':4.184,'kJ/mol':1.}[h[1]])
            elif thermo.func.id=='NASA':
                poly=td['polynomials'].elts[0]
                coeffs=ast.literal_eval(next(k.value for k in poly.keywords if k.arg=='coeffs'))
                H=8.314462618*T*(coeffs[0]+coeffs[1]*T/2+coeffs[2]*T*T/3+coeffs[3]*T**3/4+coeffs[4]*T**4/5+coeffs[5]/T)/1000
            else: continue
            rows=[line.split() for line in adjacency.splitlines() if re.match(r'^\d+\s',line.strip())]
            if not rows or any(row[1] not in 'CHO' for row in rows): continue
            if sum(row[1]=='C' for row in rows)>max_carbon: continue
            rw=Chem.RWMol(); ids={}
            for row in rows:
                a=Chem.Atom(row[1]); a.SetNoImplicit(True)
                a.SetNumRadicalElectrons(int(next(x[1:] for x in row if x.startswith('u'))))
                a.SetFormalCharge(int(next(x[1:] for x in row if x.startswith('c'))))
                ids[int(row[0])]=rw.AddAtom(a)
            for line in adjacency.splitlines():
                if not re.match(r'^\d+\s',line.strip()): continue
                i=int(line.split()[0])
                for j,order in re.findall(r'\{(\d+),([SDTB])\}',line):
                    if i<int(j): rw.AddBond(ids[i],ids[int(j)],{'S':Chem.BondType.SINGLE,'D':Chem.BondType.DOUBLE,'T':Chem.BondType.TRIPLE,'B':Chem.BondType.AROMATIC}[order])
            m=rw.GetMol()
            if any(b.GetBondType()==Chem.BondType.AROMATIC for b in m.GetBonds()):
                Chem.SanitizeMol(m)
                Chem.Kekulize(m,clearAromaticFlags=True)
            # Do not collapse distinct carbene/lone-pair electronic states into
            # the current valence-deficit representation.
            if any(VALUE[a.GetSymbol()]-sum(b.GetBondTypeAsDouble() for b in a.GetBonds())!=a.GetNumRadicalElectrons() for a in m.GetAtoms()): continue
            s=Chem.MolToSmiles(m)
            entries.append((s,{'H':H,'name':ast.literal_eval(fields['label']),
                               'source_library':filename.name}))
        except (ValueError,KeyError,StopIteration,AttributeError): continue
    return entries

VALUE={'C':4,'O':2,'H':1}

def main():
    data=yaml.safe_load((BASE.parent/'work/gri30.yaml').read_text())
    source={s['name']:s for s in data['species']}
    refs={key(s):{'name':n,'H':nasa_h(source[n])} for n,s in ALIASES.items()}
    atoms={e:nasa_h(source[e]) for e in 'CHO'}
    features=sorted({signature(b) for s in refs for b in mol(s).GetBonds()})
    def vector(s):
        counts=Counter(signature(b) for b in mol(s).GetBonds())
        return np.array([counts[f] for f in features],float)
    def atomic(s): return sum(atoms[a.GetSymbol()] for a in mol(s).GetAtoms())
    train=[s for s in refs if mol(s).GetNumBonds() and refs[s]['name']!='CO']
    X=np.array([vector(s) for s in train]); y=np.array([atomic(s)-refs[s]['H'] for s in train])
    # CO's charged triple-bond representation is not present in this search.
    active=np.any(X!=0,axis=0); X=X[:,active]
    coeff=np.linalg.lstsq(X,y,rcond=None)[0]
    errors=[]
    for i,s in enumerate(train):
        mask=np.arange(len(train))!=i
        if np.linalg.matrix_rank(X[mask])<np.linalg.matrix_rank(X): continue
        c=np.linalg.lstsq(X[mask],y[mask],rcond=None)[0]
        errors.append(float(abs(X[i]@c-y[i])))
    margin=max(50.,float(np.quantile(errors,.95)))
    for filename in ('FFCM1.py','primaryThermoLibrary.py','CHO.py'):
        for s,entry in library_refs(BASE.parent/'work'/filename):
            if s==key('[O][O]'): continue
            refs.setdefault(s,entry)
    def estimate(s):
        m=mol(s); radicals=sum(a.GetNumRadicalElectrons() for a in m.GetAtoms())
        ambiguous=radicals>=2 and s!=key('O=O')
        if s in refs:
            return {'H':refs[s]['H'],'margin':100. if ambiguous else 5.,
                    'method':('RMG library: '+refs[s]['source_library']) if 'source_library' in refs[s] else 'GRI NASA7 reference','name':refs[s]['name'],
                    'spin_ambiguous':ambiguous}
        v=vector(s)
        if np.any(v[~active]): return {'H':None,'margin':None,'method':'unsupported bond'}
        # Small-ring strain deliberately remains unresolved; widen margin.
        rings=m.GetRingInfo().AtomRings()
        strained=any(len(r)<=4 for r in rings)
        return {'H':float(atomic(s)-v[active]@coeff),
                'margin':max(margin,100. if ambiguous else 0.,150. if strained else 0.),
                'method':'fitted bond additivity','name':s,'spin_ambiguous':ambiguous,
                'small_ring_unresolved':strained}
    network=json.loads((BASE/'electronic_paths.json').read_text())
    nodes=network['network']['nodes']; edges=network['network']['edges']
    species=sorted({f for s in nodes for f in s.split('.')})
    estimates={s:estimate(s) for s in species}
    def total(s): return sum(estimates[f]['H'] for f in s.split('.'))
    def reaction(a,b):
        delta=Counter(b.split('.')); delta.subtract(a.split('.'))
        h=sum(n*estimates[s]['H'] for s,n in delta.items())
        u=sum(abs(n)*estimates[s]['margin'] for s,n in delta.items())
        return h,u
    initial=key('C.O=O.O=O'); target=key('O=C=O.O.O')
    adjacency={s:[] for s in nodes}
    for a,b,e in edges:
        h,u=reaction(a,b); adjacency[a].append((b,h,u,e))
    # Minimize largest local uphill step. This is NOT a minimax TS barrier.
    def minimax(conservative):
        best={initial:0.}; prev={}; queue=[(0.,0,initial)]; serial=0
        while queue:
            cost,_,a=heapq.heappop(queue)
            if cost>best[a]: continue
            if a==target: break
            for b,h,u,e in adjacency[a]:
                local=max(0.,h-u if conservative else h)
                new=max(cost,local)
                if new<best.get(b,math.inf):
                    best[b]=new; prev[b]=(a,h,u,e); serial+=1
                    heapq.heappush(queue,(new,serial,b))
        path=[]; s=target
        while s!=initial:
            a,h,u,e=prev[s]
            path.append({'before':a,'after':s,'dH':h,'margin':u,'rule':e['rule'],
                         'relative_state_H':total(s)-total(initial)})
            s=a
        return {'largest_uphill_score':best[target],'steps':list(reversed(path))}
    families=[]
    for i,f in enumerate(network['families']):
        values=[reaction(a,b) for a,b in zip(f['states'],f['states'][1:])]
        families.append({'id':i+1,'max_uphill':max(0.,*(h for h,u in values)),
                         'max_uphill_after_initiation':max(0.,*(h for h,u in values[1:])),
                         'max_optimistic_uphill':max(0.,*(h-u for h,u in values)),
                         'steps':[{'dH':h,'margin':u} for h,u in values]})
    caps=[100,150,200,250,300,350,400]
    screening=[]
    for cap in caps:
        reachable={initial}; todo=[initial]; kept=0
        while todo:
            a=todo.pop()
            for b,h,u,e in adjacency[a]:
                if h-u>cap: continue
                kept+=1
                if b not in reachable: reachable.add(b); todo.append(b)
        screening.append({'cap':cap,'target_reachable':target in reachable,'reachable_states':len(reachable),
                          'reachable_kept_edges':kept,'families_kept':sum(f['max_optimistic_uphill']<=cap for f in families)})
    # Find a separate auditable route using only known non-polyradical species.
    reference_graph=nx.DiGraph()
    def supported(state):
        return all(estimates[f]['method']!='fitted bond additivity' and not estimates[f].get('spin_ambiguous') for f in state.split('.'))
    for a,b,e in edges:
        if supported(a) and supported(b): reference_graph.add_edge(a,b,**e)
    reference_path=nx.shortest_path(reference_graph,initial,target)
    reference_steps=[]
    for a,b in zip(reference_path,reference_path[1:]):
        h,u=reaction(a,b)
        reference_steps.append({'before':a,'after':b,'dH':h,'margin':u,
                                'relative_state_H':total(b)-total(initial),
                                'rule':reference_graph.edges[a,b]['rule']})
    result={'temperature_K':T,'phase':'gas','units':'kJ/mol','source':SOURCE,
            'method':'Reference NASA7 enthalpies; unknowns fitted bond additivity; not RMG',
            'fitted_bond_coefficients':dict(zip(np.array(features)[active],map(float,coeff))),
            'leave_one_out':{'n':len(errors),'MAE':float(np.mean(errors)),'max':max(errors),'p95':float(np.quantile(errors,.95))},
            'margin_note':'Engineering tolerances, not calibrated confidence intervals. Reference 5; ambiguous polyradical >=100; small ring >=150.',
            'unknown_base_margin':margin,'species':estimates,
            'net_dH':total(target)-total(initial),'screening':screening,
            'reference_supported_shortest':{'steps':reference_steps,
                'note':'All fragment enthalpies from libraries; this does not validate reaction barriers or elementary mechanisms.'},
            'central_minimax':minimax(False),'optimistic_minimax':minimax(True),'families':families}
    (BASE/'thermo_screen.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    with (BASE/'species_energies.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f); w.writerow(['explicit_H_SMILES','name','Hf298_kJ_mol','engineering_margin_kJ_mol','method','spin_ambiguous'])
        for s,e in estimates.items(): w.writerow([s,e['name'],e['H'],e['margin'],e['method'],e['spin_ambiguous']])
    print('species',len(species),'reference',sum(e['method']!='fitted bond additivity' for e in estimates.values()))
    print('net dH',result['net_dH'],'LOO',result['leave_one_out'])
    print('screen',screening)
    for kind in ('central_minimax','optimistic_minimax'):
        print(kind,result[kind]['largest_uphill_score'])
        for i,s in enumerate(result[kind]['steps']): print(i+1,round(s['dH'],1),'+/-',round(s['margin'],1),s['after'])
    print('family metrics',[(f['id'],round(f['max_uphill'],1),round(f['max_optimistic_uphill'],1)) for f in families])
    print('Reference-supported route:')
    for i,s in enumerate(reference_steps): print(i+1,round(s['dH'],1),round(s['margin'],1),round(s['relative_state_H'],1),s['after'])
    assert abs(result['net_dH']+802.3)<3
    for p in (result['central_minimax'],result['optimistic_minimax'],result['reference_supported_shortest']):
        assert abs(sum(s['dH'] for s in p['steps'])-result['net_dH'])<1e-7
    print('PASS: energy telescoping and methane combustion reference check')

if __name__=='__main__': main()
