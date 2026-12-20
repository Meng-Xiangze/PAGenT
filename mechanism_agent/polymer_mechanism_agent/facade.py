"""The tools the model sees, and how each call maps to one engine operation.

Every model tool has one purpose and a complete description. A call is
translated into exactly one internal operation; the journal keeps the internal
operation name so the workbench, replay and verified-prefix logic stay the same.
"""
from copy import deepcopy

from . import conversation_title
from .step_facts import BRIDGE_DEFINITION

S = {'type': 'string'}
RECEIPT_SCHEMA = 'pagent.tool-receipt.v2'

STAR = ('About *: to extend the written segment, use *. A * is the place where you '
        'call expand_chain and attach another segment of that same chain, at any time, when you decide the written segment '
        'is too short. You may write that * when you first record the structure, so the segment can be extended there. '
        'Choose when to extend. A declared periodic network supplies the neighbouring cell itself. expand_chain is not a supplement and not a chemical step. '
        'A * has no other chemical meaning: it is not an atom, an end group, a radical, '
        'an R group or a cap, and it is never part of a reactant, product or target. The engine never rejects a structure '
        'because it contains *, never guesses what lies beyond a *, and never expands the chain by itself.')

def _schema(name, description, properties, required=(), extra=None):
    params = {'type': 'object', 'properties': properties, 'required': list(required), 'additionalProperties': False}
    if extra:
        params.update(extra)
    return {'type': 'function', 'function': {'name': name, 'description': description, 'parameters': params}}


ATOM_NUMBERS = {'type': 'array', 'items': {'type': 'integer', 'minimum': 1},
                'minItems': 1, 'maxItems': 128, 'uniqueItems': True}
MOTIF = {'type': 'object', 'additionalProperties': False, 'required': ['atoms', 'bonds'],
         'description': 'Connected motif. One atom SMARTS per position, e.g. C or [OH]. Number from 1 locally. List every edge once, e.g. 1-2, 1-3, 1=4. Use : for aromatic or ~ for any bond. Use full SMARTS for stereo.',
         'properties': {'atoms': {'type': 'array', 'minItems': 1, 'maxItems': 128,
                                  'items': {'type': 'string', 'minLength': 1, 'maxLength': 80}},
                        'bonds': {'type': 'array', 'maxItems': 256,
                                  'items': {'type': 'string', 'pattern': r'^[1-9]\d{0,2}[-=#:~][1-9]\d{0,2}$'}}}}


def endpoint_schema():
    text = {'type': 'string', 'minLength': 1, 'maxLength': 400}
    ring = {'type': 'object', 'required': ['ring_size', 'path', 'from_groups'], 'additionalProperties': False,
              'description': 'Only when the task specifies a ring to form. Specify its size, required perimeter segment and any stated ring-forming partners.',
              'properties': {
                  'from_groups': {'type': 'array', 'items': text, 'uniqueItems': True,
                                  'description': 'Separate input SMARTS of the groups the question asks to cyclize together. Each must contribute an atom to this same ring perimeter. Exclude catalysts and guessed atom sources. Use [] for unspecified origin.'},
                  'ring_size': {'type': 'integer', 'minimum': 3, 'maximum': 128},
                  'path': {**text, 'description': 'Shortest required unbranched SMARTS path along the perimeter. No substituents, closure digits or guessed vertices. Use * if only size matters.'}}}
    motif = {'anyOf': [text, MOTIF, ring]}
    quote = {'type': 'string', 'minLength': 1,
             'description': 'Verbatim phrase requesting this outcome. Include what must happen, not just a species name.'}

    def patterns(description, value=text, key='pattern'):
        item = {'type': 'object', 'additionalProperties': False, 'required': ['quote', key],
                'properties': {'quote': {'oneOf': [quote, {'type': 'array', 'minItems': 1,
                                                          'items': quote, 'uniqueItems': True}]}, key: value}}
        return {'type': 'array', 'minItems': 1, 'items': item, 'description': description}
    return {'type': 'object', 'additionalProperties': False, 'minProperties': 1,
            'if': {'required': ['open']}, 'then': {'maxProperties': 1},
            'description': 'Record each required change AND each final structure independently. Repeating one requirement asks for distinct occurrences. For several phrases about a single occurrence use one item with a list of quotes. A product motif does not check the loss of an original bond. Preserve location in each quote. Use free only for net production and present for final presence. Both take a complete SMILES. Partial motifs accept atom and bond lists or SMARTS with attached H counts. The graph and all requirements stay locked. Include explicit H counts and charges where these distinguish products from inputs. Only use open by itself when the question leaves all structural outcomes open.',
            'properties': {
                'open': {'type': 'object', 'additionalProperties': False, 'required': ['quote', 'reason'],
                         'properties': {'quote': {**quote, 'description': 'Verbatim request for the exploration.'},
                                        'reason': {**text, 'pattern': r'\S', 'description': 'Why no change or final structure can be tested.'}}},
                'cleaved': patterns('Only for required loss of connectivity. In each input SMARTS mark adjacent atoms with maps. At least one marked pair must end with no bond at all. Lowering bond order does not count.', {'anyOf': [text, MOTIF]}),
                'chain': patterns('New motifs on a polymer or its chain ends. Use even when the request says forms rather than retains. Use atoms and bonds, a SMARTS string or a ring path.', motif),
                'formed': patterns('New motifs anywhere, only if location is unrestricted. Use atoms and bonds, a SMARTS string or a ring path.', motif),
                'present': patterns('An intact species required in the final pool, including a retained or regenerated catalyst. No net gain required.', text, 'smiles'),
                'free': patterns('Only requested net products. Exclude supplies, conditions and inferred byproducts.', text, 'smiles'),
                'same': {**quote, 'description': 'Exact phrase requiring restoration of molecular graphs and counts. No electronic terms or excitation history are checked by same.'}}}


OPEN_SITES = {'if': {'required': ['mapped_smiles'], 'properties': {'mapped_smiles': {'pattern': '[*]'}}},
              'then': {'required': ['repeat_units'], 'properties': {'repeat_units': {'type': 'array'}}},
              'else': {'properties': {'repeat_units': {'type': 'null'}}}}


def repeat_schema():
    link = {'type': 'object', 'additionalProperties': False, 'required': ['a', 'b', 'offset'],
            'properties': {'a': {'type': 'string', 'pattern': '^s[1-9][0-9]*$'},
                           'b': {'type': 'string', 'pattern': '^s[1-9][0-9]*$'},
                           'offset': {'type': 'array', 'minItems': 3, 'maxItems': 3,
                                      'items': {'type': 'integer'}}}}
    return {'type': ['array', 'null'], 'description': (
            'Choose boundaries from the original material before drawing. Use null for complete finite molecules or a statistical sample. '
            'For a polymer window retain * at every continuation and declare each known periodic component. '
            'Use [] if the window has ports but no known repeat. Component numbers start at 1. '
            'For a regular linear chain write one minimal full period in mapped_smiles. Preserve alternating residues and stereochemistry. '
            'Declare component and junction. The engine creates the inter-unit bond on expansion. '
            'A real terminal group leaves just one open port. For a terminal, partial or modified window supply the two-port '
            'repeat smiles of the unreacted material. Keep isolated side groups, charges and radicals in the window only, '
            'unless the user explicitly specifies it periodically. Do not add connections for a linear chain. '
            'For a periodic network write the full cell and pair every site sN once with its partner '
            'and nonzero integer cell offset [x,y,z]. No implied periodicity for random chains or unknown links.'),
            'items': {'type': 'object', 'additionalProperties': False, 'required': ['component'],
                      'oneOf': [{'required': ['junction']}, {'required': ['connections']}],
                      'properties': {'junction': {'type': 'string', 'pattern': '^[A-Z][a-z]?-[A-Z][a-z]?$',
                                                  'description': 'Single bond between copies of the parent period. Give its two element symbols in either order, e.g. C-N. Determine it from the material before drawing the cut.'},
                                     'component': {'type': 'integer', 'minimum': 1, 'description': '1-based position among ALL dot-separated components, including supplies.'},
                                     'expected_counts': {'type': 'object', 'minProperties': 1,
                                         'propertyNames': {'pattern': '^[A-Z][a-z]?$'},
                                         'additionalProperties': {'type': 'integer', 'minimum': 0},
                                         'description': 'Element counts known independently for one parent period, excluding ports. Include only known counts. Do not count the modified window or supplies.'},
                                     'smiles': {'type': 'string', 'minLength': 1, 'description': 'Only if the active window differs from the parent period or needs an explicit electronic reference.'},
                                     'connections': {'type': 'array', 'minItems': 1, 'items': link}}}}


def statistical_schema():
    from .sample_graph import DEFAULT_SIZE, MAX_SIZE
    text = {'type': 'string', 'minLength': 1}
    pair = {'type': 'array', 'minItems': 2, 'maxItems': 2, 'items': text}
    form = {'smiles': text, 'ports': {'type': 'array', 'minItems': 1, 'items': text}}
    unit = {'type': 'object', 'additionalProperties': False, 'required': ['name', *form],
            'oneOf': [{'required': ['ratio']}, {'required': ['count']}],
            'properties': {'name': text, 'ratio': {'type': 'number', 'exclusiveMinimum': 0},
                           'count': {'type': 'integer', 'minimum': 1, 'description': 'Old spelling of ratio.'},
                           **form, 'junction': {'type': 'object', 'additionalProperties': False,
                                               'required': list(form), 'properties': form}}}
    return {'type': 'object', 'additionalProperties': False, 'required': ['units', 'pairs'],
            'description': (
                'One hypothetical material. Give incorporated mole ratios, residue SMILES and port classes '
                'in s1, s2, ... order. Pair each class once. One pair defaults to an open chain. For multiple '
                'pairs declare backbone explicitly. Its ports define left/right, other pairs crosslink. Use '
                'backbone=null for no preformed chains. State the assumptions. Choose sample_size so all '
                'counts are integral and paired classes balance. Optional junction supplies a 3+ port form '
                'of the same residue. Then give junction_fraction among ALL residues, not macroscopic '
                'crosslink density. Focus selects a starting residue without changing the graph. '
                'Omit seed unless reproducing a sample.'),
            'properties': {
                'units': {'type': 'array', 'minItems': 1, 'items': unit},
                'sample_size': {'type': 'integer', 'minimum': 1, 'maximum': MAX_SIZE, 'default': DEFAULT_SIZE},
                'pairs': {'type': 'array', 'minItems': 1, 'items': pair},
                'backbone': {'type': ['object', 'null'], 'additionalProperties': False,
                             'description': 'Defaults to the first pair, one chain spanning sample_size and open ends. Lengths must sum to sample_size.',
                             'properties': {'ports': pair, 'cyclic': {'type': 'boolean'},
                                            'lengths': {'type': 'array', 'minItems': 1,
                                                        'items': {'type': 'integer', 'minimum': 1}}}},
                'junction_fraction': {'type': 'number', 'minimum': 0, 'maximum': 1},
                'focus': {'type': 'object', 'additionalProperties': False,
                          'properties': {'name': text, 'junction': {'type': 'boolean'}}},
                'seed': {'type': 'integer', 'minimum': 0, 'maximum': 9007199254740991}}}


def define_structure_schema():
    return _schema('define_structure', (
        'Establish the material pool from the starting structure you write. This is not a chemical step. n is 1. '
        'Correct a transcription before the first committed reaction. That reaction locks the input, conditions and continuations throughout this exploration, including after withdrawal. '
        'After the task is complete, or after you stopped the exploration and handed the dialog back, if the human asks again, judge from that new question whether the material pool must be established again. If it must, call this tool. That replaces the pool. n is 1. The conditions are those of this call, not the previous exploration. If the new question still uses the current material, do not call this tool. Do not use supplement_pool to put a new starting material into the previous exploration. '
        'Do not pass attach. To lengthen the current chain at an open site, call expand_chain at any time. '
        'To add another polymer chain, or another molecule of an already-allowed supply, call supplement_pool. '
        'Use one period per regular chain in mapped_smiles, even if the reaction will need a neighbour. '
        'With statistical the engine supplies the root residue. '
        'Then mapped_smiles is optional and contains only separate supplies. Separate molecules with dots. '
        'Each connected structure is one molecule. The pool does not classify them as polymer, ordinary, oxygen or ozone. '
        'A * is not an atom. It is an open site on the one real atom it is bonded to. '
        'A written [*:N] is site sN of that molecule. An unmarked * is numbered s1, s2, ... on that molecule. '
        'Site numbers and atom numbers are separate. A * may use the same N as an atom. '
        'If every written real atom has a positive map number and those numbers are not repeated, the pool keeps them. '
        'Otherwise the pool assigns every atom from 1, in written order of each molecule. Do not expect a separate number range for any species. '
        'Hydrogen still counted on carbon, and not itself a written [H], is hydrogen on that atom, not an atom. '
        'A written [H] is an atom. Hydrogen still counted on a non-carbon atom, and not already a written [H], is turned into H atoms and numbered by the pool. '
        'Input O2 defaults to triplet. A product O2 without an assigned term stays unknown. Write it as its own dot-separated molecule O=O. '
        '1O2 and O3 only if the user wrote them. Do not rewrite a three-oxygen drawing. '
        'Write O=O in the structure when the user wrote oxygen or air or drew it. Whether another molecule of an already-allowed supply may be added later is your judgment from the conditions and supply already set. This tool does not record a supply flag. '
        'If this call replaces the pool after a new human question, the conditions are only what this call states. If the user stated dark or light, '
        'or the O2 electronic term of a written O2, fill photons and oxygen_term from what they said. Do not add a condition they did not state. Do not pass oxygen_reservoir. '
        'Record a requested structural result in endpoint. Before committing any reaction you may complete omitted conditions or replace an open draft with quoted requirements. Keep explicit conditions and goals unchanged. '
        'On success the result is the complete pool: every molecule, every atom number, element, charge, unpaired electrons and hydrogen, every bond and its integer order, every open site, and the electronic state of O2. n is 1. '
        'On failure the pool is unchanged, n is 1, and problems lists every reason. '), {
        'endpoint': endpoint_schema(),
        'statistical': statistical_schema(),
        'repeat_units': repeat_schema(),
        'name': {'type': 'string', 'minLength': 1, 'maxLength': 200, 'description': 'Name of the material, as you will refer to it.'},
        'mapped_smiles': {'type': 'string', 'minLength': 1, 'description': 'Required for explicit input. With statistical, write only separate supplies here, or omit. Separate species with dots.'},
        'assumptions': {'type': 'array', 'items': {'type': 'string', 'maxLength': 400},
                        'description': 'Each structural or condition choice the user did not state, one sentence each. May be empty.'},
        'medium': {'type':'string', 'enum':['water','gas'],
                   'description':'Use water for explicit aqueous solution, gas for a stated gas phase. Omit if unstated. Humidity or one water reactant alone does not specify a bulk solution. Inherited by local calculations.'},
        'photons': {'type': ['integer', 'null'], 'minimum': 0,
                    'description': 'User-stated light condition. 0 if the user said dark, no light, or thermal / thermo-oxidative work without illumination. null if the user stated illumination without a finite dose. A positive integer if the user stated a finite photon cap. Omit only when the user said nothing about light.'},
        'oxygen_term': {'type': ['string', 'null'],
                        'enum': ['X3Sigma_g-', 'a1Delta_g', 'b1Sigma_g+', 'unknown', None],
                        'description': 'Electronic term of neutral O2 written as its own molecule. '
                                       'Omit when the user did not state the term: written O=O is triplet 3O2. '
                                       'a1Delta_g or b1Sigma_g+ only when the user wrote that state. unknown only when the user said the term is not known. '
                                       'Do not set this when the structure contains no written O2. Ozone is not O2.'}},
        required=('name', 'assumptions', 'endpoint', 'repeat_units'), extra=OPEN_SITES)


def check_steps_schema():
    return _schema('check_steps', (
        'Execute one elementary step on the current numbered pool. No automatic search, ranking or acceptance. '
        'The engine checks atom roles, connectivity, atom and charge balance, electronic state and recorded light limits. '
        'Each role is a different atom on one connected path or ring. Use H@n for a hydrogen on atom n or its explicit number. '
        'For a neutral proton relay across a bond change, assign donor D, centre B, acceptor A and carrier X-H from the pool. '
        'primitive.cyclic_6center roles in order are D, B, A, H@X, X, H@D. D-B gains a bond order, B-A loses one. '
        'This exchanges two hydrogens and regenerates X-H. The unassisted four-centre order is D, B, A, H@D. '
        'Use bond orders and unpaired electrons from the numbered pool. Triplet O2 is •O–O• in this view, singlet is O=O. Only energy_transfer converts one term to the other. '
        'An accepted check is provisional. Read the raw product in after before decide_rearrangement. '
        'step_facts records TS topology (' + BRIDGE_DEFINITION + '), charge, radical and bond changes. '
        'The engine neither proves feasibility nor rules out untried steps.'
       ), {
        'rule_id': {'type': 'string', 'minLength': 1, 'maxLength': 120,
                    'description': 'Exact rule_id of one rule in the rule library.'},
        'absorbed_photons': {'type': 'integer', 'minimum': 1,
                             'description': 'Only for a proposed absorption event in this step. Count photons once at absorption. This records a hypothesis for dose accounting, without verifying excitation.'},
        'atom_roles': {'type': 'object', 'minProperties': 1,
                       'additionalProperties': {'anyOf': [{'type': 'integer', 'minimum': 1},
                                                          {'type': 'string', 'pattern': '^H@[0-9]+$'}]},
                       'description': 'Each role name of that rule mapped to one current pool atom number, or "H@n" for one hydrogen on atom n.'}},
        required=('rule_id', 'atom_roles'))


REARRANGEMENT = {
    'type': 'object', 'additionalProperties': False,
    'description': 'New values on this step\'s products: bonds lists bonds that already exist with their new order; atoms lists atoms with their new unpaired_electrons and/or formal_charge.',
    'properties': {
        'bonds': {'type': 'array', 'items': {'type': 'object', 'additionalProperties': False,
                  'properties': {'atoms': {'type': 'array', 'items': {'type': 'integer', 'minimum': 1}, 'minItems': 2, 'maxItems': 2},
                                 'order': {'type': 'integer', 'minimum': 0, 'maximum': 3, 'description': 'New order, 1 to 3. The bond must already exist.'}},
                  'required': ['atoms', 'order']}},
        'atoms': {'type': 'array', 'items': {'type': 'object',
                  'properties': {'atom': {'type': 'integer', 'minimum': 1},
                                 'unpaired_electrons': {'type': 'integer', 'minimum': 0},
                                 'formal_charge': {'type': 'integer'}},
                  'required': ['atom']}}}}


def decide_rearrangement_schema():
    return _schema('decide_rearrangement', (
        'Use check_id from the pending check_steps receipt. '
        'Commit a pending step after check_steps passes. To discard that proposal use withdraw_steps(k=n). '
        'Check the Lewis structure. Redrawing bonds cannot assign spin or establish a surface crossing. '
        'decision="rearrange": give electron_rearrangement. It acts on this step\'s product molecules, including atoms that were already on those molecules before the reaction, on the rule\'s original product: '
        'new orders of bonds that already exist, and new unpaired electrons and formal charges on atoms. '
        'For example, pairing adjacent unpaired electrons into a π bond, or moving an oxygen or nitrogen lone pair into a π bond onto an adjacent cation (R–C+(OH)2 written as R–C(=OH+)–OH, or a carbocation and a carbanion on one molecule closing a C=C): this raises the order of an existing bond; it does not form a new σ bond. '
        'The tool only checks the rearrangement you wrote: no σ bond formed or broken, no hydrogen change, existing bonds only, '
        'charge and unpaired electrons conserved, and every atom conserved. It does not choose for you. '
        'decision="none_needed": say why in reason. '
        'If the rule itself is meant to produce that electronic state (for example an excited state), leave it. '
        'If the check fails, problems lists every reason, the pool and n are unchanged, and the step is still waiting: revise the decision or withdraw the pending step. '
        'When the rearrangement passes, or you declare none_needed, the step is accepted: the pool is updated and n increases by 1. '
        'The rearrangement is part of this step, not a separate step. accepted_step is the step number of this accepted step; use it as k if you later withdraw it. '
       ), {
        'check_id': {'type': 'string', 'minLength': 1, 'description': 'The pending check_steps call_id.'},
        'decision': {'type': 'string', 'enum': ['rearrange', 'none_needed']},
        'electron_rearrangement': REARRANGEMENT,
        'reason': {'type': 'string', 'minLength': 1, 'maxLength': 2000,
                   'description': 'Why no rearrangement is needed. Required for none_needed.'}},
        required=('check_id', 'decision'))


INSPECT_FIELDS = {
    'structure': ('source', 'view', 'atom_ids'),
    'receipt': ('call_id', 'tool'),
    'motif': ('pattern',),
    'geometry': ('pair', 'step', 'keep'),
}


def inspect_schema():
    return _schema('inspect', (
        'Read-only. motif: inspect pattern connectivity before locking a target. '
        'geometry: pair of pool atom numbers in one molecule now or just before committed step. '
        'Pair alone suffices. Open or large molecules are cropped and H-capped automatically. Optional keep overrides the retained heavy atoms. '
        'Returns sampled conformers and distances in angstrom, no barrier. '
        'Do not call this tool to read the material pool. The current state contains the complete pool. Errors are in the receipts. '
        'This tool does not list legal events, does not list pathways, and does not search. '
        'what="structure": graph facts of the canvas (source="drawing"). This is not the current pool. '
        'what="receipt": earlier tool receipts of this conversation; call_id for one call, tool to filter by tool name, neither for the 5 most recent. '
        'A field that the chosen what does not use is reported as a problem. '), {
        'what': {'type': 'string', 'enum': list(INSPECT_FIELDS)},
        'pattern': {'anyOf': [S, MOTIF]},
        'pair': {**ATOM_NUMBERS, 'minItems': 2, 'maxItems': 2},
        'step': {'type': 'integer', 'minimum': 1}, 'keep': ATOM_NUMBERS,
        'source': {'type': 'string', 'enum': ['drawing']},
        'view': {'type': 'string', 'enum': ['summary', 'atoms', 'changes']},
        'atom_ids': {'type': 'array', 'items': S},
        'call_id': {'type': 'string'},
        'tool': {'type': 'string'}},
        required=('what',))


def draw_schema():
    """The workbench canvas only. Reactions and mechanism steps are not drawn by the model."""
    from .drawing_tools import drawing_tool_schema
    props = deepcopy(drawing_tool_schema()['function']['parameters']['properties'])
    props['mode'] = {'type': 'string', 'enum': ['finite', 'periodic', 'unspecified'],
                     'description': 'Optional. A * is a continuation mark and the place to extend the segment, in any mode. Do not omit a * because the mode is finite. periodic means copies of this drawn unit may be attached at its * marks as given by connections.'}
    props['connections'] = {'type': 'array', 'items': props['connections']['items'],
                            'description': 'For mode=periodic, each item {a, b, offset} says the copy attached at * a joins at * b; offset [i,j,k] names which copy. Omit on kind=edit to keep the current connections.'}
    props['units'] = {**props['units'], 'description': 'kind=assemble only: units in chain order, each repeat_smiles with [*:1] on its left end and [*:2] on its right end; consecutive units are joined there.'}
    props['mapped_smiles'] = {'type': 'string', 'description': 'kind=replace only: the whole new structure. A SMILES map :N becomes canvas atom id aN.'}
    props['expected_smiles'] = {'type': 'string', 'description': 'When the user names a complete molecule, its full SMILES; the drawn graph must match it.'}
    props['explanation'] = {'type': 'string', 'minLength': 1, 'description': 'One sentence on what the edit does.'}
    props['kind'] = {'type': 'string', 'enum': ['replace', 'edit', 'assemble'], 'description': 'replace, edit (atom_edits/bond_edits) or assemble (units).'}
    props['edit_requested'] = {'type': 'boolean', 'description': 'true when the user asked in this turn to change a confirmed canvas.'}
    return _schema('draw', (
        'Edit the workbench canvas, the structure the human and you use to communicate a starting structure. '
        'This is the only drawing tool, and it does not draw reactions, mechanism steps or figures. The engine shows the verified structures of every accepted step itself. '
        'kind=replace with mapped_smiles, kind=edit with atom_edits and bond_edits (canvas atom ids aN), or kind=assemble with units. '
        'Applied canvas edits can be undone and do not change the research structure or the pool, and n does not change. '
        'To use the canvas as the research structure, the user must ask for that explicitly. '
        'A structure the user drew, or drew with the drawing assistant, is context of the question, not a call you must make before exploring. '
        + STAR), props, required=('kind', 'explanation'))


def confirm_path_schema():
    text = {'type': 'string', 'minLength': 1, 'maxLength': 400}
    edit = {'type': 'object', 'additionalProperties': False,
            'description': 'Only after endpoint_not_met on this path. Add one omitted H count or formal charge to an unmet SMARTS. Copy pattern verbatim. Count atom positions in the pattern from 1, including branches and wildcards. Quote the relevant phrase verbatim from the original question.',
            'required': ['field', 'pattern', 'atom', 'property', 'value', 'quote'],
            'properties': {'field': {'enum': ['chain', 'formed'], 'type': 'string'}, 'pattern': text,
                           'atom': {'type': 'integer', 'minimum': 1},
                           'property': {'type': 'string', 'enum': ['hydrogens', 'charge']},
                           'value': {'type': 'integer', 'minimum': -8, 'maximum': 8}, 'quote': text}}
    literal = {'type': 'object', 'additionalProperties': False,
               'description': 'After an unmet chain check, re-read the single complete neutral chain fragment between two dashes in its original quote. Copy the exact stored pattern and quote. The program derives the graph from the quote alone.',
               'required': ['field', 'pattern', 'quote', 'property'],
               'properties': {'field': {'const': 'chain', 'type': 'string'}, 'pattern': text,
                              'quote': text, 'property': {'const': 'quoted_chain', 'type': 'string'}}}
    for item in (edit, literal):
        item['properties']['index'] = {'type': 'integer', 'minimum': 1,
                                       'description': '1-based item within field. Use to distinguish repeated patterns with separate requirements.'}
    refinement = {'oneOf': [edit, literal]}
    return _schema('confirm_path',
                   'Check structural targets and trace new products back through shared edited atoms. Required cleavages and photon steps must feed the products. product_steps lists linked steps. unlinked_cleavages lists 1-based target indices. This checks structural links, not kinetics. For multiple corrections submit one array against the original patterns. All changes must pass together.',
                   {'path_id': {'type': 'string', 'minLength': 1},
                    'refinement': {'oneOf': [edit, literal, {'type': 'array', 'minItems': 1, 'items': refinement}]}},
                   required=('path_id',))


def expand_chain_schema(pool=None):
    """Offer a segment editor only when some visible neighbour is unspecified."""
    props = {
        'at': {'type': ['integer', 'string'], 'description': 'Open site sN. An integer N means sN.'},
        'mol_id': {'type': 'string', 'description': 'Required if the site occurs on multiple molecules.'}}
    description = ('Reveal the neighbour at one open site without advancing the chemical step. '
                   'For a declared period or sample give only at and optional mol_id. The engine generates '
                   'the oriented neighbour, joins all facing ports and returns the new atom numbers. '
                   'Existing atom numbers stay unchanged. ')
    if pool is None or any('boundary' not in p and 'node' not in p
                           for m in pool.get('molecules', []) for p in m.get('open_sites', [])):
        description += ('Only for an undeclared site, supply segment_smiles with an insertion * and a single '
                        'joining bond. Other marks remain open. Written site numbers must be unused on this molecule.')
        props.update(
            insert={'type': ['integer', 'string'],
                    'description': 'Insertion site sN of [*:N] on the piece. Required for multiple ports.'},
            segment_smiles={'type': 'string', 'minLength': 1,
                            'description': 'Unspecified continuation only. Do not number new atoms.'})
    return _schema('expand_chain', description, props, required=('at',))


def supplement_pool_schema():
    return _schema('supplement_pool', (
        'Add one independent species to the pool. You judge, from the already-set conditions and supply, whether to add it. This tool does not. '
        'Not chain expansion. Not a chemical step. n does not change. '
        'Adds one new independent molecule. Existing molecules and their atom numbers are unchanged. '
        'Do not write atom numbers. The pool assigns the new atoms M+1, M+2, ... in the order the added atoms are written, and gives the new molecule the next mol_id. '
        'kind=another_chain: add another polymer chain. mapped_smiles is that chain, one connected structure. '
        'This does not lengthen a chain that is already in the pool. An unmarked * is an open site numbered s1, s2, ... on the new chain. '
        'kind=another_allowed_molecule: add another molecule, one connected structure, for example another O2 or a molecule of water. '
        'Supplied O2 defaults to triplet 3O2. 1O2 and O3 only if the user wrote them. '
        'For another_chain, repeat_units refers to component 1 of the new input. A declared repeat must agree with the structure. '
        'On success the result is the updated complete pool and the added molecule, with n unchanged. '
        'On failure the pool stays as it was before this call, n is unchanged, and problems lists every reason. '
        'Once the pool is established, each of those errors states that it is under the current expansion of the chain. If the pool is not established, the error does not say that. '
        'After success or failure, read the returned complete pool. '), {
        'repeat_units': repeat_schema(),
        'kind': {'type': 'string', 'enum': ['another_chain', 'another_allowed_molecule'],
                 'description': 'another_chain adds another polymer chain. another_allowed_molecule adds another molecule of an already-allowed supply.'},
        'mapped_smiles': {'type': 'string', 'minLength': 1,
                          'description': 'The one connected species to add. Do not write new atom numbers. Write O=O for another O2, O for water, and so on.'}},
        required=('kind', 'mapped_smiles'), extra=OPEN_SITES)


def withdraw_steps_schema():
    return _schema('withdraw_steps', (
        'When step n is pending, k=n discards just the uncommitted proposal without changing the pool. '
        'Withdraw in this same exploration. You decide whether to withdraw and which k. This tool does not judge whether a withdrawal is warranted, does not rank, and does not judge whether the question is answered. '
        'k = 0 resets to n = 1. Before any committed reaction this clears the draft. After the first committed reaction it restores the original pool and conditions, including after other withdrawals. '
        'k from 1 to n - 1 withdraws accepted step k and every accepted step after it. The accepted_step field of each accepted check_steps receipt gives that number. '
        'On that success the complete pool is restored to the pool exactly as it was just before step k was accepted: '
        'every structure change of step k and of every later accepted step is undone, and every expand_chain and supplement_pool made after that point is undone too. '
        'An expand_chain or supplement_pool made before step k stays. n becomes k. The conditions stay as recorded. '
        'Both stay in the same exploration. Neither starts a new conversation. k from 1 to n - 1 does not establish the pool again. '
        'Atom numbers and open-site numbers after k from 1 to n - 1 are those of the restored pool. A number that only a withdrawn step or a later expansion or supplement created is free again and may be assigned again. '
        'The receipt returns k, n, withdrawn_steps (step, call_id, rule_id, atom_roles of each withdrawn step), undone_pool_changes (call_id and tool of each undone expand_chain or supplement_pool). '
        'A sampled material keeps its identity and assigned neighbours through withdrawal, including k=0. '
        'A withdrawn step is no longer an accepted step of this exploration. Do not summarize it and do not explain it as part of the pathway. Its summary, if any, is dropped with it. '
        'On failure nothing changes: the pool is unchanged, n is unchanged, and problems lists every reason. '
        'After success or failure, return to judging whether the goal is reasonable. '), {
        'k': {'type': 'integer', 'minimum': 0,
              'description': 'n discards a pending step. 0 withdraws from the root: the initial pool and the recorded conditions are undone. An integer from 1 to n - 1 withdraws that accepted step and every later accepted step.'}},
        required=('k',))


def setting_up(s):
    return s.get('turn_origin') == 'research' and not (s.get('material_pool') or {}).get('established')


def model_tool_definitions(s, shared, *, validate=False):
    """Build only the tools available in this conversation."""
    if s.get('rule_intake'):
        return shared
    tools = [define_structure_schema(), inspect_schema(), draw_schema(), *shared]
    if not setting_up(s):
        # An archived explicit segment still has to pass the engine's alignment checks.
        pool = None if validate else s.get('material_pool')
        tools.extend([expand_chain_schema(pool), supplement_pool_schema(), check_steps_schema(),
                      decide_rearrangement_schema(), withdraw_steps_schema(), confirm_path_schema()])
    if s.get('evidence') and s.get('turn_origin') != 'drawing':
        from .evidence import tool
        tools.append(tool(_schema))
    return tools


PUBLIC = ('define_structure', 'expand_chain', 'supplement_pool', 'check_steps', 'decide_rearrangement', 'withdraw_steps', 'inspect', 'confirm_path', 'draw',
          'request_user_decision', 'report_infeasible', 'web_search', 'read_source', 'propose_added_rule', 'evidence', conversation_title.TOOL)


class ToolProblems(ValueError):
    def __init__(self, problems):
        self.problems = problems
        super().__init__('; '.join(p['message'] for p in problems))


def schema_problems(arguments, schema):
    """Every JSON-schema violation of a call, one problem row each."""
    from jsonschema import Draft202012Validator
    rows = []
    for error in sorted(Draft202012Validator(schema).iter_errors(arguments), key=lambda e: list(e.absolute_path)):
        field = '/'.join(str(x) for x in error.absolute_path) or 'arguments'
        expected = error.schema.get(error.validator) if isinstance(error.schema, dict) else None
        if error.validator == 'required':
            missing = error.message.split("'")[1] if "'" in error.message else None
            field = (field + '/' + missing) if missing and field != 'arguments' else (missing or field)
            expected = 'present'
        if error.validator == 'additionalProperties' and isinstance(error.instance, dict):
            allowed = set((error.schema.get('properties') or {}))
            base = '' if field == 'arguments' else field + '/'
            for key in sorted(k for k in error.instance if k not in allowed):
                rows.append({'code': 'unknown_field', 'field': base + key, 'actual': error.instance[key],
                             'expected': 'one of ' + ', '.join(sorted(allowed)), 'constraint': 'additionalProperties',
                             'message': base + key + ' is not a field of this tool; fields: ' + ', '.join(sorted(allowed)) + '.'})
            continue
        rows.append({'code': 'invalid_argument', 'field': field, 'actual': error.instance if error.validator != 'required' else None,
                     'expected': expected if not isinstance(expected, (dict, list)) or len(str(expected)) < 300 else error.validator,
                     'constraint': error.validator, 'message': field + ': ' + error.message[:300]})
    return rows


def _unused(args, allowed, selector, value):
    return [{'code': 'field_not_used', 'field': key, 'actual': args[key], 'expected': f'omitted when {selector}={value}',
             'message': f'{key} is not used when {selector}={value}.'}
            for key in args if key not in allowed and key != selector]


def translate(s, name, args):
    """Return (internal_name, internal_arguments, notes). Raises ToolProblems listing every problem."""
    args = dict(args or {})
    pending = s.get('pending_step') if isinstance(s, dict) else None
    if pending and (name in ('define_structure', 'check_steps', 'expand_chain', 'supplement_pool',
                             'confirm_path', 'report_infeasible') or
                    (name == 'withdraw_steps' and args.get('k') != pending['n'])):
        raise ToolProblems([{'code': 'step_waiting_for_rearrangement_decision', 'field': None, 'actual': name,
                             'expected': 'no pending step',
                             'message': f'Step {pending.get("n")} is still pending. Nothing was changed.'}])
    if name == 'define_structure' and args.get('endpoint'):
        source = s.get('last_user_text', '')
        if not s.get('exploration_handed_back'):
            source = s.get('endpoint_source', source)
        from .endpoints import compile_pattern
        target, quotes = {}, {}
        for field, items in args['endpoint'].items():
            rows = [items] if field == 'open' else items
            phrases = [items] if field == 'same' else [item['quote'] for item in rows]
            for phrase in (p for group in phrases for p in (group if isinstance(group, list) else [group])):
                if not phrase.strip() or phrase.strip() not in source:
                    raise ToolProblems([{'code': 'requirement_quote_missing', 'field': 'endpoint.' + field,
                                         'actual': phrase, 'expected': 'verbatim requirement',
                                         'message': 'Requirement is absent from the original question.'}])
            if field == 'open':
                return name, dict(args, endpoint=None), {'open_question': items}
            quotes[field] = phrases
            key = 'smiles' if field in ('free', 'present') else 'pattern'
            target[field] = True if field == 'same' else [compile_pattern(item[key]) for item in items]
        return name, dict(args, endpoint=target), {'endpoint_quotes': quotes}
    if name == 'check_steps':
        return 'verify_step', args, {}
    if name == 'decide_rearrangement':
        problems = []
        if not pending:
            problems.append({'code': 'no_step_waiting', 'field': None, 'actual': None, 'expected': 'a step that passed check_steps',
                             'message': 'No step is waiting for a rearrangement decision.'})
        elif args.get('check_id') != pending['call_id']:
            problems.append({'code': 'stale_check', 'field': 'check_id', 'actual': args.get('check_id'),
                             'expected': pending['call_id'], 'message': 'The decision refers to a different product.'})
        decision = args.get('decision')
        if decision == 'rearrange' and not args.get('electron_rearrangement'):
            problems.append({'code': 'electron_rearrangement_missing', 'field': 'electron_rearrangement', 'actual': None,
                             'expected': 'bonds and/or atoms', 'message': 'decision=rearrange needs electron_rearrangement.'})
        if decision == 'none_needed' and args.get('electron_rearrangement'):
            problems.append({'code': 'electron_rearrangement_not_used', 'field': 'electron_rearrangement',
                             'actual': args.get('electron_rearrangement'), 'expected': 'omitted',
                             'message': 'decision=none_needed takes no electron_rearrangement.'})
        if decision == 'none_needed' and not (isinstance(args.get('reason'), str) and args['reason'].strip()):
            problems.append({'code': 'reason_missing', 'field': 'reason', 'actual': None, 'expected': 'one or more sentences',
                             'message': 'decision=none_needed needs reason.'})
        if problems:
            raise ToolProblems(problems)
        internal = {'check_id': args['check_id'], 'rearrangement_decision': decision}
        if decision == 'rearrange':
            internal['electron_rearrangement'] = args['electron_rearrangement']
        else:
            internal['reason'] = args['reason'].strip()
        return 'verify_step', internal, {}
    if name == 'inspect':
        what = args.get('what')
        problems = _unused(args, INSPECT_FIELDS.get(what, ()), 'what', what)
        if problems:
            raise ToolProblems(problems)
        rest = {k: v for k, v in args.items() if k != 'what'}
        if what in ('geometry', 'motif'):
            needed = 'pair' if what == 'geometry' else 'pattern'
            if needed not in rest:
                raise ValueError(f'{what} requires {needed}')
            return 'inspect_' + what, rest, {}
        if what == 'structure':
            return 'inspect_structure', {'focus': rest.get('view', 'summary'), 'atom_ids': rest.get('atom_ids', []),
                                         'source': rest.get('source', 'drawing')}, {}
        return 'inspect_tool_receipt', {'call_id': rest.get('call_id'), 'tool': rest.get('tool')}, {}
    if name == 'draw':
        return 'propose_drawing_edit', args, {}
    return name, args, {}


def problems_from(result):
    """Every problem a result reports, as {code, field, actual, expected, message}."""
    if not isinstance(result, dict):
        return []
    found = []
    def add(item):
        if item and item not in found:
            found.append(item)
    listed = result.get('problems') or result.get('reasons')
    if listed:
        for item in listed:
            add(item)
        return found
    if result.get('error'):
        detail = result.get('error_detail') or {}
        add({'code': result.get('error_code') or 'tool_error', 'field': detail.get('field'), 'actual': None,
             'expected': detail.get('constraint'), 'message': result['error']})
    for item in result.get('errors') or []:
        if isinstance(item, dict):
            add({**item, 'message': item.get('message') or item.get('reason') or str(item)})
        else:
            add({'code': result.get('reason_code') or result.get('status') or 'rejected', 'field': None,
                 'actual': None, 'expected': None, 'message': str(item)})
    code = result.get('reason_code') or (result.get('reason') if isinstance(result.get('reason'), str) and ' ' not in result.get('reason', ' ') else None)
    message = result.get('message') or (result.get('reason') if isinstance(result.get('reason'), str) else None)
    if code or (message and result.get('status') in ('rejected', 'deferred', 'invalid', 'ambiguous')):
        add({'code': code or result.get('status') or 'rejected', 'field': result.get('field'), 'actual': result.get('actual'),
             'expected': result.get('expected'), 'message': message or code})
    receipt = result.get('step_receipt')
    if isinstance(receipt, dict):
        for item in problems_from(receipt):
            add({**item, 'step_number': result.get('step_number')})
    detail = result.get('detail')
    if isinstance(detail, dict):
        for item in detail.get('reasons') or []:
            add(item)
    return found


PUBLIC_NAMES = {
    'verify_step': 'check_steps',
    'inspect_current_mixture': 'inspect (what=mixture)', 'inspect_structure': 'inspect (what=structure)',
    'inspect_geometry': 'inspect (what=geometry)', 'inspect_motif': 'inspect (what=motif)',
    'inspect_paths': 'inspect (what=paths)', 'inspect_tool_receipt': 'inspect (what=receipt)',
    'propose_drawing_edit': 'draw', 'resolve_drawn_structure': 'draw', 'define_material': 'define_structure',
    'define_explicit_context': 'define_structure',
}
_NAME_PATTERN = None


def public_text(value):
    """Name only model tools in text the model reads."""
    import json, re
    global _NAME_PATTERN
    if _NAME_PATTERN is None:
        _NAME_PATTERN = re.compile(r'\b(' + '|'.join(sorted(PUBLIC_NAMES, key=len, reverse=True)) + r')\b')
    text = json.dumps(value, ensure_ascii=False, default=str)
    return json.loads(_NAME_PATTERN.sub(lambda m: PUBLIC_NAMES[m.group(1)], text))


def envelope(entry, call_id, view, guide, outcome_value):
    """The one receipt shape for every model tool."""
    ok = outcome_value == 'returned'
    result = entry.get('result') or {}
    problems = [] if ok else problems_from(result)
    if not ok and not problems:
        problems = [{'code': result.get('status') or outcome_value, 'field': None, 'actual': None, 'expected': None,
                     'message': str(result.get('reason') or result.get('status') or outcome_value)}]
    notes = entry.get('model_notes') or {}
    body = dict(view)
    if notes:
        body.update(notes)
    receipt = {'schema': RECEIPT_SCHEMA, 'call_id': call_id, 'ok': ok, 'outcome': outcome_value,
               'result': body, 'problems': problems, **guide}
    receipt = public_text(receipt)
    tool = entry.get('model_tool') or entry.get('tool')
    return {'schema': RECEIPT_SCHEMA, 'call_id': call_id,
            'tool': tool if tool in PUBLIC else PUBLIC_NAMES.get(tool, tool), **receipt}
