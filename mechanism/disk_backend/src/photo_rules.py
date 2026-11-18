"""Closed-shell one-photon candidates with functional-group-specific recipes.
Carbonyl absorption is explicitly represented as a C/O diradical state.
Legacy net channels remain available as one-photon macro edges.
"""
from rdkit import Chem
from .ester_rules import EsterRules
from .ethyl_acetate_co2 import unmap
from .aromatic_rules import canonical_species
from .electronic_states import state_from_graph

class PhotoRules(EsterRules):
    def can_absorb(self,s,info,electronic_state=None):
        if electronic_state is not None:return False
        return (len(info['components'])==1 and not any(info['r'])
                and not any(info['q']) and not info['open_pi'])

    def light_absorptions(self,s,info,electronic_state=None):
        """Legacy absorption/macro representation for historical replay."""
        if not self.can_absorb(s,info,electronic_state):return
        for k,(i,j) in enumerate(self.pairs):
            co=s[k]==2 and {self.elements[i],self.elements[j]}=={'C','O'}
            oo=s[k]==1 and self.elements[i]==self.elements[j]=='O'
            if not(co or oo):continue
            t=list(s);t[k]-=1;t=tuple(t)
            state=state_from_graph(self,t,kind='carbonyl_excited_diradical' if co else 'photodissociation_radical_pair',
                                   parent=info['key'],photon_event={'absorber':info['key'],'photons':1})
            assert state['unpaired_electrons']==2
            yield state,{'family':'carbonyl diradical excitation' if co else 'peroxide photodissociation',
                         'photons':1,'edits':[{'atoms':[i,j],'before':s[k],'after':t[k]}],
                         'sigma_connection_retained':co,'spin_validated':False}

    def elementary_absorptions(self,s,info,electronic_state=None):
        """Absorption at a carbonyl or peroxide site.

        The carbonyl's C/O diradical graph is a formal excited-state model,
        not a measured bond breaking or a proved excited-state minimum.
        """
        if not self.can_absorb(s,info,electronic_state):return
        for k,(i,j) in enumerate(self.pairs):
            co=s[k]==2 and {self.elements[i],self.elements[j]}=={'C','O'}
            oo=s[k]==1 and self.elements[i]==self.elements[j]=='O'
            if not(co or oo):continue
            t=list(s);t[k]-=1;t=tuple(t)
            if co:
                state=state_from_graph(self,t,kind='carbonyl_excited_diradical',parent=info['key'],
                    spin='singlet',manifold='Sn_unresolved',photon_event={'absorber':info['key'],'photons':1})
                edits=[{'atoms':[i,j],'before':s[k],'after':t[k]}]
                family='carbonyl diradical excitation'
            else:
                state=state_from_graph(self,t,kind='photodissociation_radical_pair',parent=info['key'],
                    spin='singlet',manifold='Sn_unresolved',photon_event={'absorber':info['key'],'photons':1})
                edits=[{'atoms':[i,j],'before':s[k],'after':t[k]}]
                family='peroxide photodissociation'
            state.update({'spin_selection':'spin-allowed singlet absorption model; exact state and energetic ordering pending',
                          'electronic_assignment_status':'candidate; spectrum, exact state and geometry unvalidated'})
            yield state,{'family':family,'event_kind':'photon_absorption','photons':1,'edits':edits,
                         'electronic_representation_edits':edits if co else [],
                         'excitation_bond_atoms':[i,j],
                         'excitation_bond_maps':[self.atom_maps[i],self.atom_maps[j]],
                         'sigma_connection_retained':bool(co),'spin_validated':False,
                         'elementary_status':'photophysical event; spectrum and excited surface pending'}

    def excited_channels(self,state):
        """Ordinary graph rules act on ALL permitted diradical resonance forms.
        Products have unresolved electronic assignment; no extra photon.
        The caller must use the same atom ordering as the parent PhotoRules.
        """
        s=tuple(state['bond_orders']);inf=self.info(s);allowed={tuple(f['bond_orders']) for f in state['resonance_forms']}
        restricted={**inf,'resonance_forms':tuple(v for v in inf['resonance_forms'] if v in allowed)}
        for t,new,edge in self.generate(s,restricted):
            yield t,new,{**edge,'photons':0,'source_state_key':state['state_key'],
                         'product_electronic_assignment':'pending; graph products do not prove ground-state accessibility',
                         'spin_crossing_unresolved':True}

    def expand_light_channel(self,s,info,edge,max_steps=3):
        """Find a rule-derived microsequence for a legacy net photo edge.
        No mandatory intermediate: breadth-first graph expansion to the net
        product graph. A failure is unresolved, never a fabricated mechanism.
        """
        state=edge.get('excited_state',{}).get('explicit_state')
        if state is None:return None
        target=list(s)
        for edit in edge['edits']:target[self.ix(*edit['atoms'])]=edit['after']
        target_key=self.info(tuple(target))['key']
        start=tuple(state['bond_orders']);front=[(start,[])];seen={start}
        excitation={'family':'carbonyl diradical excitation','photons':1,
                    'before':info['key'],'after':self.raw(start)['key'],
                    'edits':[{'atoms':list(self.pairs[k]),'before':s[k],'after':start[k]} for k in range(len(s)) if s[k]!=start[k]]}
        for depth in range(max_steps):
            nxt=[]
            for current,path in front:
                candidates=self.excited_channels(state) if not path else self.generate(current,self.info(current))
                for t,new,e in candidates:
                    if t in seen:continue
                    seen.add(t)
                    step={**e,'photons':0,'before':self.info(current)['key'],'after':new['key'],
                          'electronic_assignment':'unresolved; no rate or ground-state accessibility inferred'}
                    p=path+[step]
                    if new['key']==target_key:
                        return {'excitation':excitation,'excited_state':state,'continuation':p,
                                'total_absorptions':1,'search_steps':depth+1,
                                'free_fragment_escape_assumed':False,
                                'note':'Graph-derived candidate microsequence; cage escape and spin dynamics unresolved'}
                    nxt.append((t,p))
            front=nxt
        return None

    def light_channels(self,s,info):
        if not self.can_absorb(s,info):return
        nb=info['neighbors'];pending=[]
        def add(family,changes,carbonyl=None,notes=None):
            pending.append((family,changes,carbonyl,notes))
        for k,(i,j) in enumerate(self.pairs):
            if s[k]==1 and self.elements[i]==self.elements[j]=='O':
                add('peroxide O-O photohomolysis',[(k,-1)])
            if s[k]!=2 or sorted((self.elements[i],self.elements[j]))!=['C','O']:continue
            c=i if self.elements[i]=='C' else j;o=j if c==i else i
            for x in nb[c]:
                if x==o or s[self.ix(c,x)]!=1:continue
                if self.elements[x]=='C':add('carbonyl Norrish-I C-C alpha cleavage',[(self.ix(c,x),-1)],(c,o))
                elif self.elements[x]=='H':add('carbonyl C-H photofission',[(self.ix(c,x),-1)],(c,o))
                elif self.elements[x]=='O':add('acyl-O photofission candidate',[(self.ix(c,x),-1)],(c,o))
            hs=[a for a in nb[c] if self.elements[a]=='H']
            if len(hs)==2:
                a,b=hs
                add('formaldehyde molecular photolysis',[(self.ix(c,a),-1),(self.ix(c,b),-1),
                                                        (self.ix(a,b),1),(self.ix(c,o),1)],(c,o))
            # Classical Norrish-II: explicitly carbon-only alpha/beta/gamma
            # backbone; an intervening ester oxygen is not silently equated
            # with a carbon atom or assigned a ketone wavelength.
            for ca in nb[c]:
                if self.elements[ca]!='C' or s[self.ix(c,ca)]!=1:continue
                for cb in nb[ca]:
                    if cb==c or self.elements[cb]!='C' or s[self.ix(ca,cb)]!=1:continue
                    for cg in nb[cb]:
                        if cg in (c,ca) or self.elements[cg]!='C' or s[self.ix(cb,cg)]!=1:continue
                        for h in nb[cg]:
                            if self.elements[h]!='H':continue
                            add('carbonyl Norrish-II gamma-H abstraction and cleavage',
                                [(self.ix(cg,h),-1),(self.ix(o,h),1),(self.ix(c,o),-1),
                                 (self.ix(c,ca),1),(self.ix(ca,cb),-1),(self.ix(cb,cg),1)],
                                (c,o),'1,4-diradical is a possible mechanistic intermediate; not separately counted as another photon')
        emitted=set()
        for family,changes,co,notes in pending:
            t=list(s)
            for k,d in changes:t[k]+=d
            if min(t)<0 or max(t)>3:continue
            t=tuple(t);new=self.info(t)
            if new is None or new['key']==info['key'] or (family,new['key']) in emitted:continue
            emitted.add((family,new['key']))
            excited={'parent_ground_species':info['key'],'absorbed_photons':1,
                     'states':'explicit diradical; singlet/triplet unresolved',
                     'excited_energy':None,'formal_diradical_depiction':None,
                     'macro_edge':True,'explicit_state':None}
            if co:
                c,o=co
                u=list(s);u[self.ix(c,o)]-=1
                excited['explicit_state']=state_from_graph(self,tuple(u),kind='carbonyl_excited_diradical',
                    parent=info['key'],photon_event={'absorber':info['key'],'photons':1})
                excited['formal_diradical_depiction']={'C_atom':c,'O_atom':o,'C_atom_map':self.atom_maps[c],
                    'O_atom_map':self.atom_maps[o],'display_bond_order_change':[2,1],
                    'C_O_sigma_connection_retained':True,
                    'meaning':'explicit diradical model; C/O each has one unpaired electron; sigma connection retained'}
            yield t,new,{'family':family,'photons':1,'excited_state':excited,'notes':notes,
                         'edits':[{'atoms':list(self.pairs[k]),'before':s[k],'after':t[k]}
                                  for k in range(len(s)) if s[k]!=t[k]]}

if __name__=='__main__':
    for substrate in ('C=O','CC=O','CCOC(C)=O','OO','C[O]','O=O'):
        r=PhotoRules(substrate);inf=r.info(r.initial)
        print(substrate,[e['family'] for _,n,e in r.light_channels(r.initial,inf)])
