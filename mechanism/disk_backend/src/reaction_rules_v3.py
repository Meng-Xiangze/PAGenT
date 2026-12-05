"""Bond-order enumerator; no species-specific reaction list.

An atom's maximum bond-order sum is its valence-electron count when that
count is at most two, and eight minus that count otherwise. The bonds
already drawn are not a cap. Neutral states, triplet O2, restricted
radicals; no kinetics/DFT.
CO keeps its necessary octet Lewis encoding. Full spin surfaces unresolved.
"""
import itertools, json
from collections import deque, Counter
from functools import lru_cache
from pathlib import Path
import networkx as nx
from rdkit import Chem
from .chemical_state import VALENCE_ELECTRONS
from .pi_xy_rules import generate as pi_xy_candidates
from .hydrogen_exchange_rules import generate as hydrogen_exchange_candidates
from .generic_radical_rules import transfer_topology_allowed
from .thermal_pi_rules import phenoxy_ring_hydrogen_transfer, photo_fries_coupling

PHOTO_FRIES = 'photo-Fries radical-pair recombination'

STATE_POLICY={'version':'neutral_CHOCl_no_charge_separation_v3',
              'charge_separated_intermediates':False,
              'CO_representation_exception':'Isolated neutral closed-shell CO may use [C-]#[O+]; this is not an ionic reaction center.',
              'CO_peroxy_addition':'Dedicated neutral CO + peroxy-radical addition; subsequent O-O beta scission is a separate reaction.',
              'charge_driven_atom_transfer':False,
              'radical_count_scope':'Formal unpaired electrons are graph bookkeeping on each connected species. There is no per-component or total-system cap. Counts are not measured electronic populations.',
              'spin_is_separate':'Spin multiplicity and O2 electronic terms are tracked separately from formal graph unpaired-electron counts.'}

def charge_state_allowed(value):
    """Exclude ionic/charge-separated states; retain the CO Lewis encoding.

    Check complete connected components, including explicit H, not just heavy
    atom counts. This predicate is shared by input, generation and reports.
    """
    m=Chem.MolFromSmiles(value) if isinstance(value,str) else value
    if m is None or not m.GetNumAtoms():return False
    for component in Chem.GetMolFrags(m,asMols=False):
        atoms=[m.GetAtomWithIdx(i) for i in component]
        if not any(a.GetFormalCharge() for a in atoms):continue
        if len(atoms)!=2 or {a.GetSymbol() for a in atoms}!={'C','O'}:return False
        bond=m.GetBondBetweenAtoms(*component)
        if bond is None or bond.GetBondTypeAsDouble()!=3:return False
        if any(a.GetNumRadicalElectrons() or a.GetFormalCharge()!=VALENCE_ELECTRONS[a.GetSymbol()]-5 for a in atoms):return False
    return True

def maximum_bond_sum(electrons):
    """Bond-order cap from the valence-electron count, not from a drawn graph.

    Two or fewer valence electrons can all sit in bonds (a duet). Every
    other count leaves eight minus that count as the bond-order sum. This
    is bookkeeping for generated bond states. It does not list elements.
    """
    if electrons <= 2:
        return electrons
    cap = 8 - electrons
    if cap <= 0:
        raise ValueError('No bond-order capacity for valence-electron count %s' % electrons)
    return cap


def molecule(s):
    p=Chem.SmilesParserParams(); p.removeHs=False
    m=Chem.MolFromSmiles(s,p)
    if m is None:raise ValueError('Invalid molecular graph: '+s)
    m=Chem.AddHs(m)
    # Graph edits use integer bond orders. Never truncate an aromatic 1.5 bond
    # to 1 while reconstructing a frontier state from its SMILES.
    Chem.Kekulize(m,clearAromaticFlags=True)
    return m
def canonical(s): return Chem.MolToSmiles(molecule(s))

class Rules:
    def __init__(self,smiles):
        m=molecule(smiles)
        parser=Chem.SmilesParserParams()
        parser.removeHs=False
        aromatic_source=Chem.MolFromSmiles(smiles,parser)
        self.aromatic_bonds={
            tuple(sorted((bond.GetBeginAtomIdx(),bond.GetEndAtomIdx())))
            for bond in aromatic_source.GetBonds() if bond.GetIsAromatic()
        }
        if not charge_state_allowed(m):
            raise ValueError('Outside neutral-only model: ionic or charge-separated input (isolated CO encoding excepted)')
        self.elements=[a.GetSymbol() for a in m.GetAtoms()]
        self.bond_capacity=[]
        self.valence_electrons=[]
        for atom in m.GetAtoms():
            total=sum(bond.GetBondTypeAsDouble() for bond in atom.GetBonds())
            if total!=int(total):
                raise ValueError('Non-integer bond order in the bond-order enumerator')
            electrons=VALENCE_ELECTRONS.get(atom.GetSymbol())
            if electrons is None:
                raise ValueError('No valence-electron count for '+atom.GetSymbol())
            self.bond_capacity.append(maximum_bond_sum(electrons))
            self.valence_electrons.append(electrons)
        self.n=len(self.elements)
        self.pairs=list(itertools.combinations(range(self.n),2))
        self.indices={p:k for k,p in enumerate(self.pairs)}
        self.initial=tuple(int(m.GetBondBetweenAtoms(i,j).GetBondTypeAsDouble()) if m.GetBondBetweenAtoms(i,j) else 0 for i,j in self.pairs)
    def ix(self,i,j): return self.indices[tuple(sorted((i,j)))]
    def info(self,s):
        sums=[0]*self.n; neighbors=[[] for _ in sums]
        for (i,j),b in zip(self.pairs,s):
            sums[i]+=b; sums[j]+=b
            if b: neighbors[i].append(j); neighbors[j].append(i)
        q=[0]*self.n
        # Construct octet bookkeeping first; the common state policy below
        # rejects charge-separated intermediates, retaining only isolated CO.
        for i,e in enumerate(self.elements):
            if e=='O' and sums[i]==3:
                candidates=[j for j in neighbors[i] if self.elements[j]=='C' and sums[j]==3 and s[self.ix(i,j)]>=2 and q[j]==0]
                if len(candidates)!=1: return None
                q[i]=1; q[candidates[0]]=-1
        r=[]; lone=[]
        for i,e in enumerate(self.elements):
            unpaired=0 if q[i] else self.bond_capacity[i]-sums[i]
            if unpaired<0: return None
            remaining=self.valence_electrons[i]-q[i]-sums[i]-unpaired
            if remaining<0 or remaining%2: return None
            r.append(unpaired); lone.append(remaining//2)
        # Reject alternate isolated O-O single-bond encoding of triplet O2.
        if any(b==1 and self.elements[i]==self.elements[j]=='O' and sums[i]==sums[j]==1 for (i,j),b in zip(self.pairs,s)): return None
        rw=Chem.RWMol()
        for i,e in enumerate(self.elements):
            a=Chem.Atom(e); a.SetNoImplicit(True); a.SetFormalCharge(q[i]); a.SetNumRadicalElectrons(r[i]); rw.AddAtom(a)
        for (i,j),b in zip(self.pairs,s):
            if b: rw.AddBond(i,j,{1:Chem.BondType.SINGLE,2:Chem.BondType.DOUBLE,3:Chem.BondType.TRIPLE}[b])
        m=rw.GetMol()
        if not charge_state_allowed(m):return None
        fragments=Chem.GetMolFrags(m,asMols=False)
        # Independent radical fragments stay separate species. Do not impose a
        # per-component or system-wide unpaired-electron cap, and do not
        # conflate this formal graph count with the O2 term or multiplicity.
        if any(sum(q[i] for i in f) for f in fragments): return None  # No ionic bath.
        pi=[(i,j) for (i,j),b in zip(self.pairs,s) if b==2 and self.elements[i]==self.elements[j]=='O' and sums[i]==sums[j]==2]
        return {'key':Chem.MolToSmiles(m),'r':r,'q':q,'lone':lone,'neighbors':neighbors,
                'open_pi':pi,'components':fragments,'spin_unresolved':any(v>=2 for v in r),
                'triplet_O2':len(pi)}

    def generate(self,s,info):
        r,q,lone,nb=info['r'],info['q'],info['lone'],info['neighbors']
        pending=[]
        @lru_cache(maxsize=None)
        def transfer_allowed(accept,donor,minimum):
            return transfer_topology_allowed(nb,accept,donor,minimum)
        expired={'stop':False}
        def add(family,changes,priority='normal'):
            if expired['stop']:
                return
            from search_observer import enumeration_expired
            if enumeration_expired():
                expired['stop']=True
                return
            from .site_focus import admit_rule, current
            state = current()
            if state is not None:
                allowed, names = None, ()
                if state.maps or state.family:
                    # Bond-table atoms are not a safe site bound here. Kekule
                    # bookkeeping can move a radical onto an atom the edits
                    # never list, so the product filter decides the site.
                    names = {family, 'legacy.' + family.replace(' ', '_')}
                    if family == PHOTO_FRIES:
                        names.add('radical.photo_fries_recombination')
                    if family == 'peroxy radical addition to CO':
                        names.add('radical.CO_peroxy_addition')
                if not admit_rule(allowed, names=names):
                    return
            pending.append((family,changes,priority))
        for k,(i,j) in enumerate(self.pairs):
            if s[k]==1 and (i,j) not in self.aromatic_bonds:
                add('sigma homolysis',[(k,-1)],'dissociation')
            if s[k]<3 and r[i] and r[j] and not q[i] and not q[j]:
                if photo_fries_coupling(self, s, info, i, j):
                    add(PHOTO_FRIES, [(k, 1)], 'association')
                else:
                    add('radical recombination',[(k,1)],'association')
            if not s[k]: continue
            for donor,shared in ((i,j),(j,i)):
                for accept in range(self.n):
                    if accept in (donor,shared) or not r[accept]: continue
                    p=self.ix(shared,accept)
                    if (s[k]==1 and not s[p] and len(nb[shared])==1
                            and not r[shared] and not any(q[x] for x in (donor,shared,accept))
                            and transfer_allowed(accept,donor,1 if self.elements[shared]=='H' else 3)):
                        if (self.elements[shared] == 'H'
                                and phenoxy_ring_hydrogen_transfer(self, s, info, accept, donor)):
                            pass
                        else:
                            family='H atom abstraction' if self.elements[shared]=='H' else 'atom abstraction'
                            add(family,[(k,-1),(p,1)])
                    if s[k]>=2 and not s[p] and self.elements[shared]!='H':
                        add('radical addition to pi bond',[(k,-1),(p,1)],'association')
                    if s[k]==1 and s[p] in (1,2) and self.elements[shared]!='H':
                        # Leaving atom bonded to the other radical centre: the
                        # cleaved bond is beta to both, and both electrons pair
                        # into pi bonds (Norrish type II). Otherwise the radical
                        # moves onto the leaving atom.
                        partner=next((other for other in nb[donor]
                                      if other not in (shared, accept) and r[other]==1 and not q[other]
                                      and self.elements[other]!='H'
                                      and s[self.ix(donor, other)] in (1, 2)), None)
                        if partner is not None:
                            add('beta scission',[(k,-1),(p,1),(self.ix(donor, partner),1)],'dissociation')
                        else:
                            add('beta scission',[(k,-1),(p,1)],'dissociation')
                    # Cleave an isolated peroxide O-O bond while transferring
                    # one of its O atoms to an external single-center radical.
                    # Accept either a carbon p-radical (as before) or an OH/RO
                    # radical whose one existing bond is to H/C. Do not turn
                    # bare atomic O, ROO radicals, or O-O-O bonds into generic
                    # oxygen-transfer partners. The departing O retains its
                    # existing H/C bond; no atomic-O co-product is silently
                    # manufactured by this family. Ether/ester C-O substitution
                    # remains a separate family and is not implied here.
                    carbon_acceptor=(self.elements[accept]=='C' and r[accept]==1
                        and all(s[self.ix(accept,x)]==1 for x in nb[accept]))
                    oxygen_acceptor=(self.elements[accept]=='O' and r[accept]==1
                        and len(nb[accept])==1 and self.elements[nb[accept][0]] in ('C','H')
                        and s[self.ix(accept,nb[accept][0])]==1)
                    isolated_peroxide=(any(self.elements[x] in ('C','H') for x in nb[donor] if x!=shared)
                        and all(self.elements[x]!='O' for x in nb[donor] if x!=shared)
                        and all(self.elements[x]!='O' for x in nb[shared] if x!=donor))
                    if (s[k]==1 and not s[p] and self.elements[donor]==self.elements[shared]=='O'
                        and (carbon_acceptor or oxygen_acceptor) and isolated_peroxide
                        and not any(q[x] for x in (donor,shared,accept))
                        and len(nb[shared]) in (1,2)
                        and not any(accept in f and shared in f for f in info['components'])):
                        add('peroxide oxygen transfer',[(k,-1),(p,1)])
        # Explicit neutral-CO chemistry, independent of the Lewis charges used
        # to serialize its triple bond. Add the terminal peroxy O first;
        # the common beta-scission rule subsequently breaks the O-O bond.
        for component in info['components']:
            if len(component)!=2:continue
            if {self.elements[x] for x in component}!={'C','O'}:continue
            c=next(x for x in component if self.elements[x]=='C')
            o=next(x for x in component if self.elements[x]=='O')
            if s[self.ix(c,o)]!=3 or any(r[x] for x in component):continue
            for y in range(self.n):
                if y in component or self.elements[y]!='O' or r[y]!=1 or len(nb[y])!=1:continue
                x=nb[y][0]
                if x in component or self.elements[x]!='O' or s[self.ix(x,y)]!=1:continue
                other=[z for z in nb[x] if z!=y]
                if not other or any(self.elements[z] not in ('C','H') for z in other):continue
                if q[x] or q[y] or s[self.ix(c,y)]:continue
                add('peroxy radical addition to CO',[(self.ix(c,y),1),(self.ix(c,o),-1)],'association')
        for a,b in info['open_pi']:
            for h in range(self.n):
                if self.elements[h]!='H' or len(nb[h])!=1: continue
                x=nb[h][0]
                if x in (a,b): continue
                for accept in (a,b):
                    add('open-shell pi H abstraction',[(self.ix(x,h),-1),(self.ix(a,b),-1),(self.ix(accept,h),1)])
        # Pi formation coupled to H transfer. Two distinct electronic patterns:
        # beta radical disproportionation; alpha-radical/lone-pair donation.
        for h in range(self.n):
            if self.elements[h]!='H' or len(nb[h])!=1: continue
            y=nb[h][0]
            for x in nb[y]:
                if x==h or self.elements[x]=='H' or s[self.ix(x,y)]>=3: continue
                beta=bool(r[x])
                alpha=bool(r[y] and lone[x] and self.elements[x]!='H')
                if not (beta or alpha): continue
                base=[(self.ix(y,h),-1),(self.ix(x,y),1)]
                kind='disproportionation' if beta else 'lone-pair-assisted dehydrogenation'
                # Keep real dissociation channels, explicitly classified.
                add(kind+' / H loss',base,'dissociation')
                for accept in range(self.n):
                    if accept in (x,y,h) or not r[accept] or s[self.ix(accept,h)]: continue
                    add(kind+' / radical H acceptor',base+[(self.ix(accept,h),1)])
                for a,b in info['open_pi']:
                    if set((x,y,h)) & set((a,b)): continue
                    for accept in (a,b):
                        add(kind+' / open-shell pi H acceptor',base+[(self.ix(a,b),-1),(self.ix(accept,h),1)])
        # Charge-driven atom transfer is outside the current model. In
        # particular, CO's formal-charge encoding is never used to enable it.
        emitted=set()
        from search_observer import enumeration_expired
        from .resonance import misses_event_focus
        for family,changes,priority in pending:
            if enumeration_expired():
                break
            if misses_event_focus(self, (atom for pair in (self.pairs[k] for k, _delta in changes) for atom in pair)):
                continue
            t=list(s)
            for k,d in changes: t[k]+=d
            if min(t)<0 or max(t)>3: continue
            t=tuple(t); new=self.info(t)
            if new is None or new['key']==info['key']: continue
            # Match the public radical-template policy: a second unpaired
            # electron on an already radical atom is a distinct channel.
            if any(before and after > before for before, after in zip(r, new['r'])): continue
            # Recombination, group transfer and addition have at most two
            # reacting components; third bodies are stabilization metadata.
            affected={i for k,d in changes for i in self.pairs[k]}
            if sum(bool(set(f)&affected) for f in info['components'])>2: continue
            signature=(new['key'],family)
            if signature in emitted: continue
            emitted.add(signature)
            edge = {'family':family,'channel':priority,'spin_validated':False,
                    'edits':[{'atoms':list(self.pairs[k]),'before':s[k],'after':t[k]} for k,d in changes]}
            if family == PHOTO_FRIES:
                edge['rule_id'] = 'radical.photo_fries_recombination'
                edge['photons'] = 0
                edge['elementary_status'] = ('thermal acyl coupling at a phenoxy ortho or para carbon; '
                                              'the cyclohexadienone is the product')
                edge['evidence'] = {
                    'grade': 'literature',
                    'doi': ['10.1063/1.1752885', '10.1021/ja00809a021'],
                    'scope': ('Acyl radical couples to the ortho or para carbon of a phenoxy '
                              'radical. The product is the cyclohexadienone. No photon.')}
            yield t, new, edge
        yield from pi_xy_candidates(self,s,info)
        yield from hydrogen_exchange_candidates(self,s,info)

def run():
    rules=Rules('C.O=O.O=O'); initial=rules.info(rules.initial)
    goal=canonical('O=C=O.O.O')
    graph=nx.DiGraph(); graph.add_node(initial['key'])
    states={initial['key']:rules.initial}; queue=deque([(rules.initial,initial,0)])
    while queue:
        s,inf,depth=queue.popleft()
        if depth>=12: continue
        for t,other,edge in rules.generate(s,inf):
            key=other['key']
            if key not in states:
                states[key]=t; queue.append((t,other,depth+1))
            if not graph.has_edge(inf['key'],key):
                graph.add_edge(inf['key'],key,**edge)
            else:
                alternatives=graph.edges[inf['key'],key].setdefault('alternative_families',[])
                if edge['family']!=graph.edges[inf['key'],key]['family'] and edge['family'] not in alternatives:
                    alternatives.append(edge['family'])
    # Exact atom-level replay of ALL stored edges, not just selected paths.
    for a,b,e in graph.edges(data=True):
        t=list(states[a])
        for edit in e['edits']:
            k=rules.ix(*edit['atoms']); assert t[k]==edit['before']; t[k]=edit['after']
        assert rules.info(tuple(t))['key']==b
    expected=Counter(rules.elements)
    for key in graph:
        m=molecule(key)
        assert Counter(a.GetSymbol() for a in m.GetAtoms())==expected
        assert sum(a.GetFormalCharge() for a in m.GetAtoms())==0
    result={'start':initial['key'],'target':goal,'nodes':len(graph),'edges':graph.number_of_edges(),
            'rules':'typed CHO radical families + local charge/lone-pair octet representation',
            'limitations':['CHO only; neutral components only','Spin coupling and excited states not resolved',
                           'No barriers, rates, pressure dependence or DFT',
                           'No per-component unpaired-electron cap; depth 12',
                           'Finite family set, not complete chemistry'],
            'network':{'nodes':list(graph),'edges':list(graph.edges(data=True))}}
    Path(__file__).with_name('network_v3.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print('nodes',len(graph),'edges',graph.number_of_edges(),'target',nx.has_path(graph,initial['key'],goal))
    print('PASS all edge replays, atom inventory and net charge')

def regression_checks():
    cases=[
        ('[CH]=O.O=O','[C-]#[O+].O[O]','formyl oxidation'),
        ('[C-]#[O+].[OH]','O[C]=O','radical addition to polarized multiple bond'),
        ('[C-]#[O+].O[O]','O=C=O.[OH]','atom transfer'),
        ('C[O].O=O','C=O.O[O]','methoxy dehydrogenation'),
        ('CC[O].O=O','CC=O.O[O]','ethoxy dehydrogenation'),
        ('CC.[OH]','C[CH2].O','ethane H abstraction'),
        ('[CH2]CC','C=C.[CH3]','C-C beta scission'),
        ('C=O.[OH]','[CH]=O.O','carbonyl H abstraction')]
    cases.append(('O=O','[O].[O]','multiple-bond dissociation backup'))
    for start,target,label in cases:
        rules=Rules(start); inf=rules.info(rules.initial)
        products={new['key'] for _,new,_ in rules.generate(rules.initial,inf)}
        assert canonical(target) in products,(label,products,canonical(target))
        print('PASS',label)
    rules=Rules('[CH3].O[O]'); inf=rules.info(rules.initial)
    products={new['key'] for _,new,_ in rules.generate(rules.initial,inf)}
    assert canonical('CO[O].[H]') not in products
    print('PASS: group-transfer family cannot substitute at O-H and eject H')

if __name__=='__main__': regression_checks(); run()
