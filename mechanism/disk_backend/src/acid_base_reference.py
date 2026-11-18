"""Small, explicitly aqueous acidity-order priors; never reaction energies.

Intervals are conservative engineering envelopes, not per-molecule pKa
predictions. Unknown/substituted sites remain unknown. Applied only when a
job explicitly selects aqueous_qualitative; raw rule generation is retained.
"""
from rdkit import Chem

PHENOL_SOURCE='https://pubs.rsc.org/en/content/articlehtml/2024/cp/d4cp02212b'
CARBONATE_SOURCE='https://pubmed.ncbi.nlm.nih.gov/21413029/'
AMMONIUM_SOURCE='https://www2.chemistry.msu.edu/faculty/reusch/AcidBase/acid-base.html'


def _simple_phenolic(oxygen, carbon):
    mol=oxygen.GetOwningMol();ring={carbon.GetIdx()};queue=[carbon]
    while queue:
        atom=queue.pop()
        for n in atom.GetNeighbors():
            if n.GetIsAromatic() and n.GetIdx() not in ring:
                ring.add(n.GetIdx());queue.append(n)
    if any(mol.GetAtomWithIdx(i).GetSymbol()!='C' for i in ring):return False
    for i in ring:
        for n in mol.GetAtomWithIdx(i).GetNeighbors():
            if n.GetIdx() in ring or n.GetIdx()==oxygen.GetIdx() or n.GetSymbol()=='H':continue
            if n.GetSymbol()!='C' or any(x.GetSymbol() not in ('C','H') for x in n.GetNeighbors()):return False
    return True


def _simple_alkyl_amine(atom):
    """Exclude hetero-substituted, charged and unsaturated amine substituents."""
    seen = {atom.GetIdx()}
    pending = [neighbor for neighbor in atom.GetNeighbors() if neighbor.GetSymbol() != 'H']
    while pending:
        current = pending.pop()
        if current.GetIdx() in seen:
            continue
        seen.add(current.GetIdx())
        if (current.GetSymbol() != 'C' or current.GetIsAromatic() or
                current.GetFormalCharge() or current.GetNumRadicalElectrons() or
                any(bond.GetBondTypeAsDouble() != 1 for bond in current.GetBonds())):
            return False
        pending.extend(neighbor for neighbor in current.GetNeighbors()
                       if neighbor.GetSymbol() != 'H' and neighbor.GetIdx() not in seen)
    return True


def acidity_site(atom, *, base=False):
    """Return acidity of this acid / the acceptor's conjugate acid."""
    if atom.GetNumRadicalElectrons():return None
    q=atom.GetFormalCharge();heavy=[n for n in atom.GetNeighbors() if n.GetAtomicNum() not in (0,1)]
    h=sum(n.GetSymbol()=='H' for n in atom.GetNeighbors())
    label=None;interval=None;source=None;scope='engineering class envelope; molecule-specific value pending'
    if atom.GetSymbol() == 'N':
        # NH4+/NH3 and simple aliphatic ammonium/amine pairs only.  Amides,
        # aromatic and hetero-substituted amines need their own references.
        simple_alkyl = _simple_alkyl_amine(atom)
        if simple_alkyl and ((base and q == 0 and h + len(heavy) == 3) or
                             (not base and q == 1 and h >= 1 and h + len(heavy) == 4)):
            label = 'ammonium_reference' if not heavy else 'simple_alkylammonium_reference'
            interval = [9., 10.] if not heavy else [8., 12.]
            source = AMMONIUM_SOURCE
            scope = 'Aqueous NH4+ pKa 9.25; simple alkylammonium uses a broad class envelope'
        if label is None:return None
        return {'class':label,'pKa_envelope':interval,'source':source,'scope':scope,
                'basis':'aqueous_qualitative_prior','not_a_reaction_energy':True}
    if atom.GetSymbol()!='O':return None
    if not heavy:
        if not base and q==1 and h==3 or base and q==0 and h==2:
            label,interval='hydronium_reference',[-3.,0.]
        elif not base and q==0 and h==2 or base and q==-1 and h==1:
            label,interval='water_reference',[14.,18.]
    elif len(heavy)==1 and ((base and q==-1) or (not base and q==0 and h==1)):
        c=heavy[0]
        if c.GetSymbol()=='C':
            oxo=any(b.GetBondTypeAsDouble()==2 and b.GetOtherAtom(c).GetSymbol()=='O' for b in c.GetBonds())
            if oxo:
                carbonate=any(n.GetSymbol()=='O' and n.GetIdx()!=atom.GetIdx() and
                    c.GetOwningMol().GetBondBetweenAtoms(c.GetIdx(),n.GetIdx()).GetBondTypeAsDouble()==1 for n in c.GetNeighbors())
                label,interval=('carbonic_monoester_reference',[-2.,6.]) if carbonate else ('carboxylic_oxyacid_reference',[0.,6.])
                source=CARBONATE_SOURCE if carbonate else None
                if carbonate:scope='Measured monoalkyl acids pKa <4; aryl/polymer extension is a conservative structural extrapolation, not a measured value'
            elif c.GetIsAromatic() and _simple_phenolic(atom,c):
                label,interval,source='simple_phenolic_reference',[8.,12.],PHENOL_SOURCE
                scope='Phenol bulk pKa 9.99; conservative envelope for unsubstituted/alkyl-substituted phenolic sites; not an exact polymer pKa'
            elif not c.GetIsAromatic() and all(b.GetBondTypeAsDouble()==1 for b in c.GetBonds()) and all(
                    n.GetIdx()==atom.GetIdx() or n.GetSymbol() in ('C','H') for n in c.GetNeighbors()):
                label,interval='simple_alcohol_reference',[14.,20.]
    if label is None:return None
    return {'class':label,'pKa_envelope':interval,'source':source,'scope':scope,
            'basis':'aqueous_qualitative_prior','not_a_reaction_energy':True}


def proton_transfer_reference(donor,acceptor):
    d=acidity_site(donor);a=acidity_site(acceptor,base=True)
    direction='unknown';bounds=None
    if d and a:
        bounds=[a['pKa_envelope'][0]-d['pKa_envelope'][1],a['pKa_envelope'][1]-d['pKa_envelope'][0]]
        if bounds[0]>=2:direction='favored'
        elif bounds[1]<=-2:direction='disfavored'
    return {'direction':direction,'delta_pKa_envelope':bounds,'donor':d,'acceptor_conjugate_acid':a,
            'donor_map':donor.GetAtomMapNum(),'acceptor_map':acceptor.GetAtomMapNum(),
            'interpretation':'Reference direction prior only; no barrier, solvation calculation or molecular free energy'}


def pending_acid_base_pairs(molecules):
    """Supported downhill PT still available in a proposed product mixture."""
    mols=list(molecules)
    if not mols:return []
    joined=mols[0]
    for m in mols[1:]:joined=Chem.CombineMols(joined,m)
    donors=[a for a in joined.GetAtoms() if any(n.GetSymbol()=='H' for n in a.GetNeighbors()) and acidity_site(a)]
    bases=[a for a in joined.GetAtoms() if a.GetFormalCharge()==-1 and acidity_site(a,base=True)]
    pairs=[]
    for d in donors:
        for a in bases:
            if d.GetIdx()==a.GetIdx():continue
            path=Chem.GetShortestPath(joined,d.GetIdx(),a.GetIdx())
            if path and len(path)-1>3:continue
            reference=proton_transfer_reference(d,a)
            if reference['direction']=='favored':pairs.append(reference)
    return sorted(pairs,key=lambda x:(x['donor_map'],x['acceptor_map']))
