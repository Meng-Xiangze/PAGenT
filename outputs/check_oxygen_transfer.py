"""Generic isolated-peroxide O transfer: positive, reverse and negative cases."""
from ester_rules import EsterRules,mapped_species


def reactions(smiles):
    r=EsterRules(smiles);i=r.info(r.initial)
    assert i is not None,smiles
    return r,[(t,n,e) for t,n,e in r.generate(r.initial,i) if e['family']=='peroxide oxygen transfer']


positive=(
    # OH + different alkylperoxy reactants.
    ('CO[O].[OH]','C[O].O[O]'),
    ('CCO[O].[OH]','CC[O].O[O]'),
    # RO accepts terminal O from a different ROO; includes reverse pair.
    ('CCO[O].C[O]','CC[O].CO[O]'),
    ('O[O].C[O]','[OH].CO[O]'),
    # The previous general carbon-centered family is retained.
    ('O[O].[CH3]','[OH].C[O]'),
    ('O[O].C[CH2]','[OH].CC[O]'),
)
for start,product in positive:
    rule,events=reactions(start);target=mapped_species(product)
    matches=[(t,n,e) for t,n,e in events if n['key']==target]
    assert matches,(start,product,[n['key'] for t,n,e in events])
    for t,n,e in matches:
        edits=e['edits']
        broken=[v for v in edits if v['before']==1 and v['after']==0]
        made=[v for v in edits if v['before']==0 and v['after']==1]
        assert len(broken)==len(made)==1,(start,edits)
        assert all(rule.elements[i]=='O' for i in broken[0]['atoms'])
        assert 'O' in [rule.elements[i] for i in made[0]['atoms']]
        # Departing peroxide O keeps an existing H/C bond; no orphan O atom.
        assert not any(len(f)==1 and rule.elements[f[0]]=='O' for f in n['components'])

for start in (
    'COC.[OH]',             # Ether C-O is not transferred.
    'CC(=O)OC.[OH]',       # Ester C-O is not transferred.
    'CO[O].[O]',           # Atomic O has two unpaired electrons.
    'CO[O].O[O]',          # ROO is not an OH/RO single-center acceptor.
    'COO[O].[OH]',         # O-O-O donor motif is outside this family.
    'COO[O].[CH3]',        # The same restriction applies to C acceptors.
):
    _,events=reactions(start)
    assert not events,(start,events)

print('PASS OH/RO/C receivers across different peroxide substrates and reverse pair')
print('PASS only O-O cleavage; donor retains H/C; ether/ester, atomic O and OOO excluded')
