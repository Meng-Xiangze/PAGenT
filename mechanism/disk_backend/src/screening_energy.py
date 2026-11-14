"""Conservative energy adapter: missing/ionic data are unknown, never zero.

The legacy neutral CHOCl bond potential is retained where its domain applies.
This service does not estimate ionic reaction energies from homolytic BDEs,
does not apply solution pKa/solvation, and never calls quantum chemistry.
"""
from collections import Counter
from copy import deepcopy

from rdkit import Chem

from .bond_energy_model import BondEnergy, DESCRIPTION, TABLE
from .chemical_state import canonical_key, parse_molecule


class ScreeningEnergy:
    def __init__(self):
        self.legacy = BondEnergy()

    def species(self, graph):
        mol = parse_molecule(graph)
        reasons = []
        representations = []
        redrawn = False
        if any(a.GetSymbol() not in {'C', 'H', 'O', 'Cl'} for a in mol.GetAtoms()):
            reasons.append('bond parameters outside the calibrated legacy CHOCl table')
        for part in Chem.GetMolFrags(mol, asMols=True):
            atoms = list(part.GetAtoms())
            co = (len(atoms) == 2 and {a.GetSymbol() for a in atoms} == {'C', 'O'}
                  and part.GetNumBonds() == 1
                  and part.GetBondWithIdx(0).GetBondTypeAsDouble() == 3
                  and sum(a.GetFormalCharge() for a in atoms) == 0)
            if any(a.GetFormalCharge() for a in atoms) and not co:
                if sum(a.GetFormalCharge() for a in atoms):
                    reasons.append('ionic thermochemistry not parameterized')
                    continue
                # A neutral Lewis drawing can contain formal +/- charges.
                # Use a validated, charge-free contributor from the shared
                # resonance class, never a speculative ion neutralization.
                # Unsupported elements stay unknown independently of drawing.
                if reasons:
                    continue
                identity = canonical_key(part)
                alternatives = [s for s in identity['resonance_forms']
                                if not any(a.GetFormalCharge() for a in parse_molecule(s).GetAtoms())]
                if not alternatives:
                    suffix = ('; resonance enumeration was truncated' if identity['resonance_truncated'] else '')
                    reasons.append('no charge-free parameterizable resonance drawing' + suffix)
                    continue
                representations.append(min(alternatives))
                redrawn = True
            else:
                representations.append(Chem.MolToSmiles(part))
        if not reasons:
            try:
                representation = '.'.join(representations)
                result = self.legacy.species(representation)
                if redrawn:
                    # Do not change cached legacy records for other callers.
                    result = {**result, 'input_lewis_graph': graph,
                              'screening_representation': representation,
                              'representation_basis': 'charge-free contributor from shared resonance class'}
                return result
            except (ValueError, KeyError, TypeError) as exc:
                reasons.append('legacy neutral potential unavailable: ' + str(exc))
        return {'potential': None, 'terms': {}, 'state_offset_kJ_mol': None,
                'state_energy_status': 'pending',
                'state_energy_pending_reason': '; '.join(dict.fromkeys(reasons)),
                'energy_kind': 'unparameterized', 'no_DFT': True}

    def electronic_species(self, state):
        if state.get('kind') == 'ordinary_graph':
            return self.species(state['graph'])
        try:
            if state.get('kind') == 'oxygen_electronic_state':
                return self.legacy.electronic_species(state)
            mol = parse_molecule(state['graph'])
            if all(a.GetSymbol() in {'C', 'H', 'O', 'Cl'} and not a.GetFormalCharge()
                   for a in mol.GetAtoms()):
                return self.legacy.electronic_species(state)
        except (ValueError, KeyError, TypeError):
            pass
        result = self.species(state['graph'])
        return {**result, 'state_offset_kJ_mol': None,
                'state_energy_status': 'pending',
                'state_energy_pending_reason': 'electronic-state energy not parameterized',
                'state_key': state.get('state_key')}

    def reaction(self, reactants, products, photons=0,
                 reactant_models=None, product_models=None):
        rm = reactant_models or [self.species(s) for s in reactants]
        pm = product_models or [self.species(s) for s in products]
        if all(m.get('potential') is not None for m in rm + pm):
            return self.legacy.reaction(reactants, products, photons, rm, pm)
        pending = [{'side': side, 'species': s,
                    'reason': m.get('state_energy_pending_reason', 'energy unavailable')}
                   for side, graphs, models in [('reactant', reactants, rm),
                                                ('product', products, pm)]
                   for s, m in zip(graphs, models) if m.get('potential') is None]
        return {'dH_bond_kJ_mol': None, 'bond_term_change': {},
                'engineering_tolerance_kJ_mol': None, 'interval_kJ_mol': None,
                'dH_state_aware_kJ_mol': None, 'state_aware_interval_kJ_mol': None,
                'state_offset_known_contribution_kJ_mol': None,
                'state_energy_status': 'pending', 'state_energy_pending': pending,
                'state_energy_interpretation': 'No consistent energy estimate; retained as unknown.',
                'interpretation': 'Not a barrier, photon energy, pKa or solvated free energy.',
                'source': 'screening_energy_v1', 'no_DFT': True}


def energy_rank(edges):
    """Unknown count is an independent search stratum, not a zero energy."""
    values = [e.get('energy', {}).get('dH_bond_kJ_mol') for e in edges]
    return (sum(v is None for v in values),
            sum(max(0.0, v) for v in values if v is not None))
