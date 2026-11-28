"""Aromatic graph representation and local reaction rules, not a benzene path.
Kekule encodings are one species; aryl sigma radicals are NOT allyl radicals.
"""
from collections import OrderedDict

from rdkit import Chem
from .ethylene_search import Rules as LocalRules
from .reaction_rules_v3 import Rules as ValenceRules, molecule
from .stereo_policy import stereo_edits_for, apply_bond_stereo_edits

# Product identity is pure in the element order, maps and bond tuple. A second
# Rules object built for the same drawing, including energy scoring, reuses it.
_IDENTITY_CACHE = OrderedDict()
_IDENTITY_LIMIT = 256


def _identity_key(rule, state):
    mol = getattr(rule, 'source_mol', None)
    stereo = ()
    isotopes = ()
    if mol is not None:
        stereo = tuple((atom.GetIdx(), str(atom.GetChiralTag()))
                       for atom in mol.GetAtoms()
                       if atom.GetChiralTag() != Chem.ChiralType.CHI_UNSPECIFIED)
        isotopes = tuple((atom.GetIdx(), atom.GetIsotope())
                         for atom in mol.GetAtoms() if atom.GetIsotope())
    maps = tuple(getattr(rule, 'atom_maps', ()) or ())
    return (tuple(rule.elements), maps, stereo, isotopes, state)


def _remember(key, value):
    _IDENTITY_CACHE[key] = value
    _IDENTITY_CACHE.move_to_end(key)
    while len(_IDENTITY_CACHE) > _IDENTITY_LIMIT:
        _IDENTITY_CACHE.popitem(last=False)
    return value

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
        key=('raw',)+_identity_key(self,s)
        if key in _IDENTITY_CACHE:
            self.raw_cache[s]=_IDENTITY_CACHE[key]
            return self.raw_cache[s]
        inf=ValenceRules.info(self,s)
        if inf:
            try:
                m=self.graph_mol(s,inf)
                inf={**inf,'key':Chem.MolToSmiles(m),
                     'aromatic_atoms':sum(a.GetIsAromatic() for a in m.GetAtoms()),
                     'rings':len(m.GetRingInfo().AtomRings())}
            except (ValueError,RuntimeError):inf=None
        self.raw_cache[s]=_remember(key,inf)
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
        key=('info',)+_identity_key(self,s)
        if key in _IDENTITY_CACHE:
            self.cache[s]=_IDENTITY_CACHE[key]
            return self.cache[s]
        first=self.raw(s)
        if first is None:self.cache[s]=None;return None
        from .resonance import bond_order_states
        try:
            states,truncated=bond_order_states(self.graph_mol(s,first),self.pairs,max_forms=48)
        except (ValueError,RuntimeError):
            states,truncated=(s,),False
        forms={}
        for t in states:
            if t!=s and not self._preserves_defined_stereo(s,t):continue
            new=first if t==s else self.raw(t)
            if new and new['q']==first['q'] and sum(new['r'])==sum(first['r']):forms[t]=new
        if s not in forms:forms[s]=first
        normalized=min(forms.values(),key=lambda inf:(-inf['aromatic_atoms'],inf['key']))['key']
        for v,inf in forms.items():
            stored={**inf,'key':normalized,'resonance_forms':tuple(forms),
                    'resonance_truncated':truncated}
            self.cache[v]=stored
            _remember(('info',)+_identity_key(self,v),stored)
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
