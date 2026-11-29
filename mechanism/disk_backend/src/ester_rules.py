"""CHO rules plus generic closed-shell six-center elimination; retain atom maps.
No ethyl-acetate intermediate or reaction list is used by the generator.
"""
from .aromatic_rules import AromaticRules
from .reaction_rules_v3 import molecule
from .quantum_elementary_rules import generate as quantum_elementary_candidates
from .thermal_pi_rules import generate as thermal_pi_candidates

class EsterRules(AromaticRules):
    def __init__(self,s):
        self.source_mol=molecule(s)
        self.atom_maps=[a.GetAtomMapNum() for a in self.source_mol.GetAtoms()]
        super().__init__(s)
    def graph_mol(self,s,inf):
        m=super().graph_mol(s,inf)
        for a,n in zip(m.GetAtoms(),self.atom_maps):a.SetAtomMapNum(n)
        return m
    def generate(self,s,info):
        yield from super().generate(s,info)
        from .resonance import alternate_drawing_focus, misses_event_focus
        foci=alternate_drawing_focus(self,s,info['resonance_forms'])
        emitted=set()
        for v in info['resonance_forms']:
            self.event_focus=foci.get(v)
            inf=self.raw(v);nb=inf['neighbors']
            # A=B-X-Ca-Cb-H, six distinct centers in one component.
            # Pi/lone-pair rearrangement: A-H and B=X and Ca=Cb form while
            # X-Ca and Cb-H break and A=B becomes A-B.
            for (a,b),order in zip(self.pairs,v):
                if order!=2:continue
                for accept,center in ((a,b),(b,a)):
                    if self.elements[accept]!='O' or self.elements[center]!='C' or not inf['lone'][accept]:continue
                    for x in nb[center]:
                        if x==accept or self.elements[x]!='O' or v[self.ix(center,x)]!=1 or not inf['lone'][x]:continue
                        for ca in nb[x]:
                            if ca in (accept,center) or self.elements[ca]!='C' or v[self.ix(x,ca)]!=1:continue
                            for cb in nb[ca]:
                                if cb in (accept,center,x) or self.elements[cb]!='C' or v[self.ix(ca,cb)]!=1:continue
                                for h in nb[cb]:
                                    if self.elements[h]!='H' or h in (accept,center,x,ca,cb):continue
                                    sites=(accept,center,x,ca,cb,h)
                                    if any(inf['r'][i] or inf['q'][i] for i in sites):continue
                                    if v[self.ix(accept,h)] or misses_event_focus(self,sites):continue
                                    from .site_focus import admit_indexed
                                    if not admit_indexed(self, sites, nb, names=(
                                            'closed-shell six-center elimination',)):continue
                                    t=list(v)
                                    for k,d in ((self.ix(accept,center),-1),(self.ix(center,x),1),
                                                (self.ix(x,ca),-1),(self.ix(ca,cb),1),
                                                (self.ix(cb,h),-1),(self.ix(accept,h),1)):
                                        t[k]+=d
                                    t=tuple(t);new=self.info(t)
                                    if new is None or new['key']==info['key']:continue
                                    if any(new['r']):continue  # This family connects closed-shell states.
                                    physical=[{'atoms':list(self.pairs[k]),'before':v[k],'after':t[k]}
                                              for k in range(len(s)) if v[k]!=t[k]]
                                    sig=(new['key'],tuple((tuple(x['atoms']),x['before'],x['after']) for x in physical))
                                    if sig in emitted:continue
                                    emitted.add(sig)
                                    yield t,new,{'family':'closed-shell six-center elimination',
                                                 'channel':'dissociation','spin_validated':False,
                                                 'evidence':{'grade':'model_quantum_chemistry_partial',
                                                     'doi':['10.1016/j.cherd.2020.03.001'],
                                                     'scope':'Ethyl acetate six-centre pyrolysis model; substituted ester geometry and barrier remain separate.'},
                                                 'concerted_geometry_unverified':True,
                                                 'physical_edits':physical,
                                                 'resonance_edits':[{'atoms':list(self.pairs[k]),'before':s[k],'after':v[k]}
                                                                    for k in range(len(s)) if s[k]!=v[k]],
                                                 'reactant_resonance_graph':self.raw(v)['key'],
                                                 'reactant_resonance_expanded':v!=s,
                                                 'edits':[{'atoms':list(self.pairs[k]),'before':s[k],'after':t[k]}
                                                          for k in range(len(s)) if s[k]!=t[k]]}
        self.event_focus=None
        yield from quantum_elementary_candidates(self,s,info)
        yield from thermal_pi_candidates(self,s,info)

def mapped_species(s):
    r=EsterRules(s);inf=r.info(r.initial)
    if inf is None:raise ValueError('Unsupported electronic state')
    return inf['key']

if __name__=='__main__':
    for initial,target in [('CCOC(C)=O','CC(=O)O.C=C'),
                           ('CCC(=O)OCC','CCC(=O)O.C=C'),
                           ('CC(=O)OC(C)C','CC(=O)O.C=CC')]:
        r=EsterRules(initial);inf=r.info(r.initial)
        assert mapped_species(target) in {n['key'] for _,n,e in r.generate(r.initial,inf) if e['family']=='closed-shell six-center elimination'}
        print('PASS six-center elimination:',initial)
    r=EsterRules('COC(C)=O')
    assert not any(e['family']=='closed-shell six-center elimination' for _,n,e in r.generate(r.initial,r.info(r.initial)))
    print('PASS no beta carbon: no six-center elimination')
