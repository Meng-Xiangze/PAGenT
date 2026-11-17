"""Editable nominal bond energies, kJ/mol; not measured species enthalpies.
One resonance-class potential makes reaction sums independent of drawing and
thermodynamic cycles telescope. No barriers, rates, or spectral predictions.
"""
from collections import Counter
from functools import lru_cache
from rdkit import Chem
from .aromatic_rules import AromaticRules,canonical_species
from .reaction_rules_v3 import molecule

TABLE={'C-H':413.,'C-C':348.,'C=C':614.,'C#C':839.,'C-O':358.,
       'C=O':745.,'CO2_C=O':799.,'CO_cohesion':1072.,'O-O':146.,
       'O-H':463.,'OO-H':366.,'H-H':436.,'O2_cohesion':498.,
       'H-OO_effective':206.,'peroxy_O-O_effective':243.,
       'C-Cl':339.,'H-Cl':431.,'Cl-Cl':243.,'O-Cl':203.}
DESCRIPTION={'version':'nominal_CHOCl_bond_table_v2',
 'units':'kJ/mol','provenance':'Explicit engineering assumptions / rounded average bond-energy model; no new literature lookup',
 'special_fragments':'O2 and HO2 use cohesive fragment potentials; a graph O=O to O-O edit is not separately charged on top of H-OO formation.',
 'HO2_potential':'-(O2_cohesion + H-OO_effective)',
 'peroxy_context':'Effective peroxy O-O term = O-O + O-H - OO-H = 243; this keeps both ROOH O-O scission (146) and ROOH O-H dissociation (366) consistent within one potential.',
 'oxygen_electronic_terms':'NIST T_e for isolated O2; graph bond potential is the X3Sigma_g- baseline. State-unknown/untyped O2 and unparameterized excited states have no resolved state-aware energy.',
 'chlorine_parameters':'Editable coarse C-Cl, H-Cl, Cl-Cl and O-Cl engineering assumptions; not individually calibrated to a molecule, temperature or local polymer environment.',
 'uncertainty':'Screening ranges below are heuristic tolerances, not statistical confidence intervals',
 'not_provided':['activation barriers','spin splitting outside the explicit O2 term references','vibronic excitation energies','wavelengths','quantum yields']}

@lru_cache(maxsize=128)
def plain(s):
    m=molecule(s)
    for a in m.GetAtoms():a.SetAtomMapNum(0)
    return Chem.MolToSmiles(m)

class BondEnergy:
    def __init__(self):self.cache={}
    def drawing(self,s):
        m=molecule(s)
        fragments=Chem.GetMolFrags(m,asMols=True)
        if len(fragments)>1:
            # A correlated E-state may contain several disconnected graphs.
            # Apply special CO/CO2/O2/HO2 potentials to each component, not
            # to the elemental composition of the whole ensemble.
            parts=[self.drawing(Chem.MolToSmiles(f)) for f in fragments]
            terms=Counter()
            for _,component_terms in parts:terms.update(component_terms)
            return sum(potential for potential,_ in parts),dict(terms)
        counts=Counter(a.GetSymbol() for a in m.GetAtoms())
        radicals=sum(a.GetNumRadicalElectrons() for a in m.GetAtoms())
        if counts=={'O':2} and m.GetNumBonds()==1:
            return -TABLE['O2_cohesion'],{'O2_cohesion':1}
        if counts=={'H':1,'O':2} and radicals==1:
            return -(TABLE['O2_cohesion']+TABLE['H-OO_effective']),{'O2_cohesion':1,'H-OO_effective':1}
        if counts=={'C':1,'O':1} and m.GetNumBonds()==1 and m.GetBondWithIdx(0).GetBondTypeAsDouble()==3:
            return -TABLE['CO_cohesion'],{'CO_cohesion':1}
        terms=Counter()
        co2=counts=={'C':1,'O':2} and not radicals
        for b in m.GetBonds():
            a,c=b.GetBeginAtom(),b.GetEndAtom();els=sorted((a.GetSymbol(),c.GetSymbol()));order=int(b.GetBondTypeAsDouble())
            if els==['C','H']:key='C-H'
            elif els==['C','C']:key={1:'C-C',2:'C=C',3:'C#C'}[order]
            elif els==['C','O']:key={1:'C-O',2:'CO2_C=O' if co2 else 'C=O',3:'CO_cohesion'}[order]
            elif els==['O','O']:
                key='peroxy_O-O_effective' if any(x.GetNumRadicalElectrons()==1 and x.GetDegree()==1 for x in (a,c)) else 'O-O'
            elif els==['H','O']:
                o=a if a.GetSymbol()=='O' else c
                key='O-H'
            elif els==['H','H']:key='H-H'
            elif els==['C','Cl']:key='C-Cl'
            elif els==['Cl','H']:key='H-Cl'
            elif els==['Cl','Cl']:key='Cl-Cl'
            elif els==['Cl','O']:key='O-Cl'
            else:raise ValueError(('Missing bond parameter',s,els,order))
            terms[key]+=1
        return -sum(TABLE[k]*n for k,n in terms.items()),dict(terms)
    def species(self,s):
        s=plain(s);mol=molecule(s)
        # Both O=O and [O][O] are used as formal O2 graph representations.
        # In particular, the graph-only aromatic engine intentionally rejects
        # isolated [O][O], so handle its cohesive potential before that step.
        if (mol.GetNumAtoms()==2 and all(a.GetSymbol()=='O' and not a.GetFormalCharge()
                                        for a in mol.GetAtoms()) and
            mol.GetNumBonds()==1 and mol.GetBondWithIdx(0).GetBondTypeAsDouble() in (1,2)):
            if s not in self.cache:
                h,terms=self.drawing(s)
                self.cache[s]={'potential':h,'selected_form':s,'terms':terms,
                    'resonance_form_potentials':{s:h},'resonance_spread':0,
                    'note':'O2 cohesion baseline; electronic term remains independent of graph representation',
                    'state_offset_kJ_mol':None,'state_key':None,'state_energy_status':'pending',
                    'state_energy_pending_reason':'O2 electronic state was not specified'}
            return self.cache[s]
        r=AromaticRules(s);i=r.info(r.initial);key=i['key']
        if key in self.cache:return self.cache[key]
        forms=sorted({r.raw(v)['key'] for v in i['resonance_forms']})
        values=[(self.drawing(f)[0],f) for f in forms];h,chosen=min(values)
        self.cache[key]={'potential':h,'selected_form':chosen,'terms':self.drawing(chosen)[1],
            'resonance_form_potentials':dict((f,x) for x,f in values),
            'resonance_spread':max(x for x,f in values)-min(x for x,f in values),
            'note':'Lowest bond-potential drawing is a consistent surrogate, not a resonance stabilization calculation'}
        return self.cache[key]
    def electronic_species(self,state):
        if state.get('kind')=='oxygen_electronic_state':
            # Same O=O graph for X3Sigma_g-, a1Delta_g and b1Sigma_g+;
            # the independent term offset must never be folded into bond terms.
            out=dict(self.species(state['graph']))
            offset=state.get('state_offset_kJ_mol')
            out.update({'state_offset_kJ_mol':offset,'state_key':state['state_key'],
                        'state_energy_status':'pending' if offset is None else 'reference_term',
                        'state_energy_source':state.get('energy_source'),
                        'state_energy_pending_reason':'oxygen electronic term unknown' if offset is None else None})
            return out
        values=[(self.drawing(f['graph'])[0],f['graph']) for f in state['resonance_forms']]
        h,f=min(values)
        return {'potential':h,'terms':self.drawing(f)[1],'selected_form':f,
                'state_offset_kJ_mol':None,'state_key':state['state_key'],
                'state_energy_status':'pending',
                'state_energy_pending_reason':'excited-state correction to formal graph bond potential unavailable'}
    def reaction(self,reactants,products,photons=0,reactant_models=None,product_models=None):
        rm=reactant_models if reactant_models is not None else [self.species(s) for s in reactants]
        pm=product_models if product_models is not None else [self.species(s) for s in products]
        before=Counter();after=Counter()
        for x in rm:before.update(x['terms'])
        for x in pm:after.update(x['terms'])
        delta=after.copy();delta.subtract(before)
        changed={k:n for k,n in delta.items() if n}
        dh=sum(x['potential'] for x in pm)-sum(x['potential'] for x in rm)
        assert abs(dh+sum(TABLE[k]*n for k,n in changed.items()))<1e-8
        tolerance=40.+25.*sum(abs(n) for n in changed.values())
        pending=[];known_offset=0.0
        for side,models,sign in (('reactant',rm,-1),('product',pm,1)):
            for m in models:
                offset=m.get('state_offset_kJ_mol',0.0)
                if offset is None:
                    pending.append({'side':side,'state_key':m.get('state_key'),
                                    'reason':m.get('state_energy_pending_reason','electronic-state energy unavailable')})
                else:known_offset+=sign*offset
        state_aware=None if pending else dh+known_offset
        return {'dH_bond_kJ_mol':dh,'bond_term_change':changed,'engineering_tolerance_kJ_mol':tolerance,
                'interval_kJ_mol':[dh-tolerance,dh+tolerance],
                'dH_state_aware_kJ_mol':state_aware,
                'state_aware_interval_kJ_mol':None if state_aware is None else [state_aware-tolerance,state_aware+tolerance],
                'state_offset_known_contribution_kJ_mol':known_offset,
                'state_energy_status':'pending' if pending else 'estimated',
                'state_energy_pending':pending,
                'state_energy_interpretation':'Formal bond potential plus available electronic-term corrections; not a barrier or photon energy',
                'interpretation':'bond-model excitation cost, not photon energy or absorption wavelength' if photons else 'bond-model reaction enthalpy, not activation barrier',
                'spin_energy_correction':None,'source':DESCRIPTION['version']}
