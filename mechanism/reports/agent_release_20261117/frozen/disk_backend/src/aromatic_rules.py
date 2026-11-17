"""Aromatic graph representation and local reaction rules, not a benzene path.
Kekule encodings are one species; aryl sigma radicals are NOT allyl radicals.
"""
from rdkit import Chem
from .ethylene_search import Rules as LocalRules
from .reaction_rules_v3 import Rules as ValenceRules, molecule
from .stereo_policy import stereo_edits_for, apply_bond_stereo_edits

class AromaticRules(LocalRules):
    def __init__(self,s):
        self.kekule_cache={}
        # Preserve all real atom identity and unchanged stereochemistry when
        # reconstructing candidate graphs. Maps alone do not encode isotopes.
        self.source_mol=molecule(s)
        self._stereo_centers = [{a.GetIdx()} for a in self.source_mol.GetAtoms()
                                if a.GetChiralTag() != Chem.ChiralType.CHI_UNSPECIFIED]
        self._stereo_centers.extend(
            {b.GetBeginAtomIdx(), b.GetEndAtomIdx()} for b in self.source_mol.GetBonds()
            if b.GetStereo() != Chem.BondStereo.STEREONONE)
        super().__init__(s)
    def graph_mol(self,s,inf):
        rw=Chem.RWMol(self.source_mol)
        edits=[{'atoms':[i,j], 'before':self.initial[k], 'after':b}
               for k,((i,j),b) in enumerate(zip(self.pairs,s)) if self.initial[k]!=b]
        stereo=stereo_edits_for(self.source_mol,edits)
        apply_bond_stereo_edits(rw,stereo)
        for edit in stereo['stereo_edits']:
            rw.GetAtomWithIdx(edit['atom']).SetChiralTag(Chem.ChiralType.CHI_UNSPECIFIED)
        for (i,j),b in zip(self.pairs,s):
            old=rw.GetBondBetweenAtoms(i,j)
            current=0 if old is None else old.GetBondTypeAsDouble()
            if current==b:continue
            if old:rw.RemoveBond(i,j)
            if b:rw.AddBond(i,j,{1:Chem.BondType.SINGLE,2:Chem.BondType.DOUBLE,3:Chem.BondType.TRIPLE}[b])
        for i in range(len(self.elements)):
            atom=rw.GetAtomWithIdx(i);atom.SetNoImplicit(True)
            atom.SetFormalCharge(inf['q'][i]);atom.SetNumRadicalElectrons(inf['r'][i])
        m=rw.GetMol()
        Chem.SanitizeMol(m,sanitizeOps=Chem.SanitizeFlags.SANITIZE_ALL ^ Chem.SanitizeFlags.SANITIZE_FINDRADICALS)
        Chem.AssignStereochemistry(m,cleanIt=True,force=True)
        return m
    def raw(self,s):
        if s in self.raw_cache:return self.raw_cache[s]
        inf=ValenceRules.info(self,s)
        if inf:
            try:
                m=self.graph_mol(s,inf)
                inf={**inf,'key':Chem.MolToSmiles(m),
                     'aromatic_atoms':sum(a.GetIsAromatic() for a in m.GetAtoms()),
                     'rings':len(m.GetRingInfo().AtomRings())}
            except (ValueError,RuntimeError):inf=None
        self.raw_cache[s]=inf
        return inf
    def _preserves_defined_stereo(self, before, after):
        """Do not lose an existing stereo assignment just to redraw resonance."""
        def changed(state, centers):
            return any(state[k] != self.initial[k] and (i in centers or j in centers)
                       for k,(i,j) in enumerate(self.pairs))
        for centers in self._stereo_centers:
            if not changed(before, centers) and changed(after, centers):
                return False
        return True
    def kekule_forms(self,s,inf):
        if s in self.kekule_cache:return self.kekule_cache[s]
        forms=[s]
        try:
            m=self.graph_mol(s,inf)
            for form in Chem.ResonanceMolSupplier(m,Chem.KEKULE_ALL,maxStructs=32):
                if [a.GetFormalCharge() for a in form.GetAtoms()]!=inf['q']:continue
                if [a.GetNumRadicalElectrons() for a in form.GetAtoms()]!=inf['r']:continue
                if any(b.GetBondTypeAsDouble() not in (1,2,3) for b in form.GetBonds()):continue
                t=tuple(int(form.GetBondBetweenAtoms(i,j).GetBondTypeAsDouble()) if form.GetBondBetweenAtoms(i,j) else 0 for i,j in self.pairs)
                if t not in forms:forms.append(t)
        except (ValueError,RuntimeError):pass
        self.kekule_cache[s]=forms
        return forms
    def info(self,s):
        if s in self.cache:return self.cache[s]
        first=self.raw(s)
        if first is None:self.cache[s]=None;return None
        forms={s:first};todo=[s];truncated=False
        while todo:
            if len(forms)>=64:truncated=True;break
            v=todo.pop();inf=forms[v]
            for t in self.kekule_forms(v,inf):
                if t not in forms and self._preserves_defined_stereo(v,t):
                    new=self.raw(t)
                    if new:forms[t]=new;todo.append(t)
            for a in range(self.n):
                if not inf['r'][a]:continue
                # First-order p-radical resonance requires an initially
                # sigma-bonded center, not an aryl/vinyl sigma radical.
                if any(v[self.ix(a,b)]>1 for b in inf['neighbors'][a]):continue
                for b in inf['neighbors'][a]:
                    if v[self.ix(a,b)]!=1:continue
                    for c in inf['neighbors'][b]:
                        if c==a or v[self.ix(b,c)]!=2:continue
                        # The shifted radical must remain a p-radical at the
                        # other end, making this equivalence reversible. Do
                        # not merge cumulene/alkynyl sigma states one-way.
                        if any(v[self.ix(c,d)]>1 for d in inf['neighbors'][c] if d!=b):continue
                        t=list(v);t[self.ix(a,b)]+=1;t[self.ix(b,c)]-=1;t=tuple(t)
                        if t in forms or not self._preserves_defined_stereo(v,t):continue
                        new=self.raw(t)
                        if new and new['q']==inf['q'] and sum(new['r'])==sum(inf['r']):forms[t]=new;todo.append(t)
        normalized=min(forms.values(),key=lambda inf:(-inf['aromatic_atoms'],inf['key']))['key']
        for v,inf in forms.items():
            self.cache[v]={**inf,'key':normalized,'resonance_forms':tuple(forms),
                           'resonance_truncated':truncated}
        return self.cache[s]

def canonical_species(s):
    r=AromaticRules(s);inf=r.info(r.initial)
    if inf is None:raise ValueError('Unsupported electronic structure: '+s)
    return inf['key']

if __name__=='__main__':
    for s in ('c1ccccc1','[c]1ccccc1','[O]c1ccccc1','[CH2]c1ccccc1','[CH2]C=O'):
        r=AromaticRules(s);inf=r.info(r.initial)
        print(s,inf['key'],len(inf['resonance_forms']))
        assert canonical_species(inf['key'])==inf['key']
    r=AromaticRules('[c]1ccccc1');inf=r.info(r.initial)
    assert all([i for i,x in enumerate(r.raw(t)['r']) if x]==[i for i,x in enumerate(inf['r']) if x] for t in inf['resonance_forms'])
    print('PASS sigma aryl radical is not falsely delocalized into cumulene forms')
