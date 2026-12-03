"""The tools the model sees, and how each call maps to one engine operation.

Every model tool has one purpose and a complete description. A call is
translated into exactly one internal operation; the journal keeps the internal
operation name so the workbench, replay and verified-prefix logic stay the same.
"""
from copy import deepcopy

from . import conversation_title

S = {'type': 'string'}
RECEIPT_SCHEMA = 'pagent.tool-receipt.v2'

STAR = ('About *: a * has exactly two uses. (1) When you organize the mechanism figure and call draw, you decide how a * '
        'is shown. The tool does not produce the figure by itself. (2) To extend the written segment, use *. A * is the place where you '
        'call expand_chain and attach another segment of that same chain, at any time, when you decide the written segment '
        'is too short. You may write that * when you first record the structure, so the segment can be extended there. '
        'Whether to extend, and what to attach, is your decision. expand_chain is not a supplement and not a chemical step. '
        'A * has no other chemical meaning: it is not an atom, an end group, a radical, '
        'an R group or a cap, and it is never part of a reactant, product or target. The engine never rejects a structure '
        'because it contains *, never guesses what lies beyond a *, and never expands the chain by itself.')

ENVELOPE = ('Receipt: every call returns {schema, call_id, tool, ok, outcome, result, problems, next_action}. ok=true means '
            'the operation did what was asked and result holds what was built or found. ok=false means it did not; problems '
            'lists every problem found, each {code, field, actual, expected, message}. outcome is one of returned, rejected, '
            'deferred, ambiguous, interrupted, error.')

BOND_CHANGE = {'type': 'object', 'properties': {
    'atom_maps': {'type': 'array', 'items': {'type': 'integer', 'minimum': 1}, 'minItems': 2, 'maxItems': 2,
                  'description': 'The two atom-map numbers of the bond.'},
    'before': {'type': 'integer', 'enum': [0, 1, 2, 3], 'description': 'Bond order before the step, as it is now in the complete pool; 0 means no bond.'},
    'after': {'type': 'integer', 'enum': [0, 1, 2, 3], 'description': 'Bond order after the step; 0 means the bond is gone.'}},
    'required': ['atom_maps', 'before', 'after'], 'additionalProperties': False}

STEP = {'type': 'object', 'additionalProperties': False, 'properties': {
    'bond_changes': {'type': 'array', 'items': BOND_CHANGE, 'minItems': 1,
                     'description': 'Required. Every bond whose order changes in this elementary step. Use the atom numbers in the complete pool of the latest receipt. before must be the current order in that pool.'},
    'products': {'type': 'array', 'items': S, 'minItems': 1,
                 'description': 'The structures after this step, as SMILES, using the current atom numbers. Write the pieces this step forms. Keep every * that is still an open site. A hydrogen that left a carbon is an H atom on the atom it moved to; write that H as [H] with no number. Do not invent a number for it. If the bond changes match more than one verified change, these structures must identify one of them.'},
    'family': {'type': 'string', 'minLength': 1, 'maxLength': 120,
               'description': 'Exact engine reaction family name or rule id, when you know it. Narrows matching; omit when unsure.'},
    'atom_maps': {'type': 'array', 'items': {'type': 'integer', 'minimum': 1}, 'minItems': 1, 'maxItems': 8, 'uniqueItems': True,
                  'description': 'Do not use. This tool does not list legal events. Write bond_changes.'},
    'photons': {'type': 'integer', 'minimum': 0,
                'description': '1 if this step absorbs a photon, 0 if it does not. Omit if it is not a photon step. A recorded dark condition forbids a photon step.'},
    'consumes_oxygen': {'type': 'boolean', 'description': 'Do not use. Written O2 is a molecule in the pool. Name its atoms in bond_changes. This does not add O2.'},
    'resonance_form': {'type': ['integer', 'string'],
                       'description': 'Do not use. The receipt returns the complete pool, not a chosen drawing.'},
    'step_summary': {'type': 'string', 'minLength': 1,
                     'description': 'Optional. One plain sentence of what changes. Not used to accept or reject the step. A longer text does not stop the step from being checked.'}},
    'required': ['bond_changes']}

SUBMIT_FIELDS = ('bond_changes', 'products', 'family', 'photons', 'consumes_oxygen')
VERIFY_ONLY_FIELDS = ('atom_maps', 'resonance_form', 'step_summary')


def _schema(name, description, properties, required=(), extra=None):
    params = {'type': 'object', 'properties': properties, 'required': list(required), 'additionalProperties': False}
    if extra:
        params.update(extra)
    return {'type': 'function', 'function': {'name': name, 'description': description, 'parameters': params}}


def define_structure_schema():
    return _schema('define_structure', (
        'Establish the material pool once from the starting structure you write. This is not a chemical step. n is 1. '
        'It succeeds only once. After it succeeds, do not call it again. A second call fails, the pool is unchanged, n is unchanged. '
        'Do not pass attach. To lengthen the current chain at an open site, call expand_chain at any time. '
        'To add another polymer chain, or another molecule of an already-allowed supply, call supplement_pool. '
        'mapped_smiles: the whole starting structure. Components separated by a dot are separate molecules. '
        'Each connected structure is one molecule. The pool does not classify them as polymer, ordinary, oxygen or ozone. '
        'A * is not an atom. It is an open site on the one real atom it is bonded to. '
        'A written [*:N] is site sN of that molecule. An unmarked * is numbered s1, s2, ... on that molecule. '
        'Site numbers and atom numbers are separate. A * may use the same N as an atom. '
        'If every written real atom has a positive map number and those numbers are not repeated, the pool keeps them. '
        'Otherwise the pool assigns every atom from 1, in written order of each molecule. Do not expect a separate number range for any species. '
        'Hydrogen still counted on carbon, and not itself a written [H], is hydrogen on that atom, not an atom. '
        'A written [H] is an atom. Hydrogen still counted on a non-carbon atom, and not already a written [H], is turned into H atoms and numbered by the pool. '
        'Unspecified oxygen, or a drawn O=O, is triplet 3O2. Write it as its own dot-separated molecule O=O. '
        '1O2 and O3 only if the user wrote them. Do not rewrite a three-oxygen drawing. '
        'Write O=O in the structure when the user wrote oxygen or air or drew it. Whether another molecule of an already-allowed supply may be added later is your judgment from the conditions and supply already set. This tool does not record a supply flag. '
        'Conditions and supply cannot be changed later. If the user stated dark or light, acid, base or hydrolysis, '
        'or the O2 electronic term of a written O2, fill photons, ionic and oxygen_term from what they said. Do not add a condition they did not state. Do not pass oxygen_reservoir. '
        'Do not name a product or a target. This tool does not take one, and there is no tool that sets one. '
        'On success the result is the complete pool: every molecule, every atom number, element, charge, unpaired electrons and hydrogen, every bond and its integer order, every open site, and the electronic state of O2. n is 1. '
        'On failure the pool is unchanged, n is 1, and problems lists every reason. ' + ENVELOPE), {
        'name': {'type': 'string', 'minLength': 1, 'maxLength': 200, 'description': 'Name of the material, as you will refer to it.'},
        'mapped_smiles': {'type': 'string', 'minLength': 1, 'description': 'The whole starting structure. Dot-separated components are separate molecules. Do not number new atoms; if any real atom is unmapped, the pool assigns all of them from 1.'},
        'assumptions': {'type': 'array', 'items': {'type': 'string', 'maxLength': 400},
                        'description': 'Each structural or condition choice the user did not state, one sentence each. May be empty.'},
        'photons': {'type': ['integer', 'null'], 'minimum': 0,
                    'description': 'User-stated light condition. 0 if the user said dark, no light, or thermal / thermo-oxidative work without illumination. null if the user stated illumination without a finite dose. A positive integer if the user stated a finite photon cap. Omit only when the user said nothing about light.'},
        'ionic': {'type': 'boolean',
                  'description': 'True if the user described acid, base, hydrolysis, or other ionic chemistry. False if the user required a non-ionic process. Omit only when the user said nothing about this. Do not ask the user to change this field.'},
        'oxygen_term': {'type': ['string', 'null'],
                        'enum': ['X3Sigma_g-', 'a1Delta_g', 'b1Sigma_g+', 'unknown', None],
                        'description': 'Electronic term of neutral O2 written as its own molecule. '
                                       'Omit when the user did not state the term: written O=O is triplet 3O2. '
                                       'a1Delta_g or b1Sigma_g+ only when the user wrote that state. unknown only when the user said the term is not known. '
                                       'Do not set this when the structure contains no written O2. Ozone is not O2.'}},
        required=('name', 'mapped_smiles', 'assumptions'))


def check_steps_schema():
    return _schema('check_steps', (
        'Hand the written step n to verification. You write the step. This tool does not write it, does not search, '
        'does not rank, does not list legal events, and does not judge whether the question is answered. '
        'It checks atom conservation, charge conservation, and whether the rule library produces exactly this step on the current complete pool. '
        'The complete pool is in the latest tool receipt. Do not call a read tool for it. Do not restart the pool. '
        'submit must be false. steps must contain exactly one step. '
        'Write that step with bond_changes, and write the structures after in products. '
        'bond_changes name pool atom numbers. before must equal the current bond order in the pool. Orders are integers. '
        'The rule library checks one or two molecules. A step that names atoms of more than two molecules is rejected. '
        'A hydrogen that leaves a carbon becomes an H atom on the atom it moved to. Do not invent that H atom number; the pool assigns it on accept, from the next number. '
        'If several rule changes have the same bond changes, the structures after must identify one of them. If they still do not, the receipt shows how those changes differ, the pool is unchanged, n is unchanged. '
        'Do not submit an event_id. Do not pass start_from "start" or a recorded intermediate. Omit start_from, or pass "latest". The current pool is the only state. '
        'On accept the verified change is applied, the receipt returns the complete pool, n increases by 1, and replaced says which molecules were consumed, the new molecules, their atom numbers, and each open site as was and now. Uninvolved molecules keep their molecule id and their open-site numbers. Existing atom numbers do not change. '
        'On failure the pool is unchanged, n is unchanged, and problems lists every reason. Then revise the step. Do not treat the failure as the task having failed or as the task being complete. '
        'This is not a place to extend the chain or to add material. If the step needs more of the current chain at an open *, the receipt says so; call expand_chain. If another polymer chain or another molecule of an already-allowed supply is needed, call supplement_pool. Neither is a chemical step, and n does not change. '
        'submit=true does not output a figure. Do not call it to output a figure. When you have judged the original question answered, organize the verified mechanism yourself and call draw. The tool only draws what you specify. '
        'Accepting a step is not the task being complete. '
        + ENVELOPE), {
        'submit': {'type': 'boolean', 'description': 'false. Check the one written step. true does not output a figure and is rejected.'},
        'steps': {'type': 'array', 'items': STEP, 'minItems': 1, 'maxItems': 1,
                  'description': 'Exactly one written step n. bond_changes is required. products is the structures after.'},
        'start_from': {'description': 'Omit, or "latest". The complete pool in the latest receipt is the current state. "start" and a recorded intermediate are rejected.',
                       'anyOf': [{'type': 'string', 'enum': ['latest', 'start']},
                                 {'type': 'object', 'additionalProperties': False, 'required': ['prefix_digest'],
                                  'properties': {'prefix_digest': {'type': 'string', 'pattern': '^[a-f0-9]{64}$'}}},
                                 {'type': 'object', 'additionalProperties': False, 'required': ['path_digest', 'step_number'],
                                  'properties': {'path_digest': {'type': 'string', 'pattern': '^[a-f0-9]{64}$'},
                                                 'step_number': {'type': 'integer', 'minimum': 1}}}]},
        'route_hypothesis': {'type': 'string', 'minLength': 1,
                             'description': 'Optional. Not used to accept or reject the step. A longer text does not stop the step from being checked.'}},
        required=('submit', 'steps'))


INSPECT_FIELDS = {
    'mixture': ('resonance_form',),
    'structure': ('source', 'view', 'atom_ids'),
    'paths': ('view', 'event_id', 'path_rank', 'step_number', 'atom_maps', 'rule_id', 'previous_hit'),
    'receipt': ('call_id', 'tool'),
}


def inspect_schema():
    return _schema('inspect', (
        'Read a recorded fact. It does not change the pool and n does not change. '
        'Do not call this tool to read the material pool. Once the pool is established, the complete pool and every error are in the latest tool receipt. '
        'This tool does not list legal events, does not list pathways, and does not search. '
        'what="mixture": do not use. Read the complete pool from the latest tool receipt. If you call it anyway, the receipt returns that same complete pool and does not list legal events. '
        'what="structure": graph facts of the recorded starting structure (source="research") or of the canvas (source="drawing"). This is not the current pool. '
        'what="paths": do not use. There is no recorded pathway to inspect. Write step n and hand it to check_steps. '
        'what="receipt": earlier tool receipts of this conversation; call_id for one call, tool to filter by tool name, neither for the 5 most recent. '
        'A field that the chosen what does not use is reported as a problem. ' + ENVELOPE), {
        'what': {'type': 'string', 'enum': ['mixture', 'structure', 'paths', 'receipt']},
        'atom_maps': {'type': 'array', 'items': {'type': 'integer', 'minimum': 1}, 'minItems': 1, 'maxItems': 8, 'uniqueItems': True},
        'family': {'type': 'string', 'minLength': 1, 'maxLength': 100},
        'candidate_limit': {'type': 'integer', 'minimum': 1, 'maximum': 6},
        'species_offset': {'type': 'integer', 'minimum': 0},
        'resonance_form': {'type': ['integer', 'string']},
        'source': {'type': 'string', 'enum': ['research', 'drawing']},
        'view': {'type': 'string', 'enum': ['summary', 'atoms', 'changes', 'continuation', 'bond_changes', 'oxygen_fate', 'local_structure']},
        'atom_ids': {'type': 'array', 'items': S},
        'event_id': {'type': ['string', 'integer']},
        'path_rank': {'type': 'integer', 'minimum': 1},
        'step_number': {'type': 'integer', 'minimum': 1},
        'rule_id': {'type': 'string'},
        'previous_hit': {'type': 'boolean'},
        'call_id': {'type': 'string'},
        'tool': {'type': 'string'}},
        required=('what',))


DRAW_FIELDS = {
    'show': ('reactants', 'products', 'caption', 'basis'),
    'canvas': ('kind', 'explanation', 'units', 'mapped_smiles', 'expected_smiles', 'mode', 'connections', 'atom_edits', 'bond_edits', 'edit_requested'),
}


def draw_schema():
    from .drawing_tools import drawing_tool_schema
    canvas = deepcopy(drawing_tool_schema()['function']['parameters']['properties'])
    canvas['mode'] = {'type': 'string', 'enum': ['finite', 'periodic', 'unspecified'],
                      'description': 'canvas only: optional. A * is a continuation mark and the place to extend the segment, in any mode. Do not omit a * because the mode is finite. periodic means copies of this drawn unit may be attached at its * marks as given by connections.'}
    canvas['connections'] = {'type': 'array', 'items': canvas['connections']['items'],
                             'description': 'canvas only: for mode=periodic, each item {a, b, offset} says the copy attached at * a joins at * b; offset [i,j,k] names which copy. Omit on kind=edit to keep the current connections.'}
    canvas['units'] = {**canvas['units'], 'description': 'canvas kind=assemble only: units in chain order, each repeat_smiles with [*:1] on its left end and [*:2] on its right end; consecutive units are joined there.'}
    canvas['mapped_smiles'] = {'type': 'string', 'description': 'canvas kind=replace only: the whole new structure. A SMILES map :N becomes canvas atom id aN.'}
    canvas['expected_smiles'] = {'type': 'string', 'description': 'canvas only: when the user names a complete molecule, its full SMILES; the drawn graph must match it.'}
    canvas['explanation'] = {'type': 'string', 'minLength': 1, 'description': 'canvas only: one sentence on what the edit does.'}
    canvas['kind'] = {'type': 'string', 'enum': ['replace', 'edit', 'assemble'], 'description': 'canvas only: replace, edit (atom_edits/bond_edits) or assemble (units).'}
    canvas['edit_requested'] = {'type': 'boolean', 'description': 'canvas only: true when the user asked in this turn to change a confirmed canvas.'}
    props = {
        'action': {'type': 'string', 'enum': ['show', 'canvas']},
        'reactants': {'type': 'array', 'minItems': 1, 'maxItems': 8, 'items': {'type': 'string', 'minLength': 1, 'maxLength': 3500},
                      'description': 'show only: SMILES of the structures to draw (left side of a reaction).'},
        'products': {'type': 'array', 'maxItems': 8, 'items': {'type': 'string', 'minLength': 1, 'maxLength': 3500},
                     'description': 'show only: SMILES of products, to draw a reaction.'},
        'caption': {'type': 'string', 'maxLength': 240, 'description': 'show only: caption, at most 240 characters.'},
        'basis': {'type': 'string', 'enum': ['current', 'illustration'],
                  'description': 'Do not use. The tool draws what you specify and does not check it against a mixture.'},
        **canvas}
    return _schema('draw', (
        'Draw exactly the chemistry you specify. action="show" draws the structures you pass in reactants, and if you also pass products, draws that as a reaction with those reactants and those products. '
        'caption is drawn as you wrote it. The tool does not check the drawing against the pool, does not add a label, does not verify the chemistry, does not change the pool, and n does not change. '
        'It only draws what you specified. When you have judged the original question answered, organize the verified mechanism figure yourself: you decide the structures, the steps, the layout and how they are shown, then call this and pass that content. '
        'Call it once per structure or once per step, in the order you decided. This tool does not stitch a figure from history and does not generate a fixed figure. '
        'A drawing is not itself the verification of a step. Verification is check_steps. '
        'A structure the user drew, or drew with the drawing assistant, is context of the question, not a call you must make before exploring. '
        'action="canvas" edits the workbench canvas: kind=replace with mapped_smiles, kind=edit with '
        'atom_edits and bond_edits (canvas atom ids aN), or kind=assemble with units. Applied canvas edits can be undone and '
        'do not change the research structure. The canvas is only for communicating a structure. To use it as the research structure, the user must ask for that explicitly. '
        + STAR + ' Fields of the other action are reported as problems. ' + ENVELOPE),
        props, required=('action',))


def expand_chain_schema():
    return _schema('expand_chain', (
        'Chain expansion. Attach more of the current chain at one open site that is still open in the complete pool. '
        'Do this at any time once the pool exists, whenever the written chain is too short for the chemistry you want to write. '
        'This is not a supplement of material, and it is not a chemical step. n does not change. '
        'The engine never expands the chain by itself. '
        'at: the open site, as sN from the complete pool (s1, s2, ...). An integer N is read as sN. '
        'mol_id: the molecule that has that open site. Required if more than one molecule in the complete pool has that site. '
        'If omitted and exactly one molecule has it, that molecule is used. The mol_id does not change. '
        'at is the open site being joined. segment_smiles is the piece being inserted, written as that piece itself. '
        'A * on the piece is a connection. The insertion * joins at, and both close. The new bond is a single bond between those two real atoms. '
        'If the piece has exactly one *, that * is the insertion point. If it has more than one *, mark the insertion * as [*:N] and pass insert as that sN. '
        'Every other * on the piece stays as a new open site on this same molecule. '
        'A piece with no further * is a finite end. A piece with a further * keeps an open tail. '
        'Write the piece with its own atoms, hydrogen and radicals as they are on the piece. This tool does not change them. '
        'The named open site closes. Do not write atom numbers. The pool assigns the new atoms M+1, M+2, ... '
        'in the order the added atoms are written. Existing atom numbers never change. '
        'An unmarked remaining * is numbered from the next free sN on this molecule. '
        'A closed site number is never reused on this molecule. A written [*:N] on a remaining * is kept only if sN was never used on this molecule; otherwise the call fails. '
        'On success the result is the updated complete pool and what was added, with n unchanged. '
        'On failure the pool is unchanged, n is unchanged, and problems lists every reason. '
        'Each error states that it is under the current expansion of the chain. ' + ENVELOPE), {
        'at': {'type': ['integer', 'string'],
               'description': 'The open site to expand, as sN from the complete pool. An integer N is read as sN.'},
        'mol_id': {'type': 'string',
                   'description': 'mol_id of the molecule that has that open site. Required if more than one molecule has that site.'},
        'insert': {'type': ['integer', 'string'],
                   'description': 'The insertion * on the piece, as sN of a written [*:N]. Required when the piece has more than one *. An integer N is read as sN. Omit when the piece has exactly one *.'},
        'segment_smiles': {'type': 'string', 'minLength': 1,
                           'description': 'The piece to insert, written as itself. A * is a connection. The insertion * joins at. Any other * stays as a new open site. No other * is a finite end. Do not write new atom numbers.'}},
        required=('at', 'segment_smiles'))


def supplement_pool_schema():
    return _schema('supplement_pool', (
        'Add one independent species to the pool. You judge, from the already-set conditions and supply, whether to add it. This tool does not. '
        'Not chain expansion. Not a chemical step. n does not change. '
        'Adds one new independent molecule. Existing molecules and their atom numbers are unchanged. '
        'Do not write atom numbers. The pool assigns the new atoms M+1, M+2, ... in the order the added atoms are written, and gives the new molecule the next mol_id. '
        'kind=another_chain: add another polymer chain. mapped_smiles is that chain, one connected structure. '
        'This does not lengthen a chain that is already in the pool. An unmarked * is an open site numbered s1, s2, ... on the new chain. '
        'kind=another_allowed_molecule: add another molecule, one connected structure, for example another O2 or a molecule of water. '
        'Unspecified or drawn O=O is triplet 3O2. 1O2 and O3 only if the user wrote them. '
        'The call fails only when the written structure is not one connected species, or the pool has not been established. It does not judge whether that species was an allowed supply. Conditions cannot be changed now. '
        'On success the result is the updated complete pool and the added molecule, with n unchanged. '
        'On failure the pool stays as it was before this call, n is unchanged, and problems lists every reason. '
        'Once the pool is established, each of those errors states that it is under the current expansion of the chain. If the pool is not established, the error does not say that. '
        'After success or failure, read the returned complete pool. ' + ENVELOPE), {
        'kind': {'type': 'string', 'enum': ['another_chain', 'another_allowed_molecule'],
                 'description': 'another_chain adds another polymer chain. another_allowed_molecule adds another molecule of an already-allowed supply.'},
        'mapped_smiles': {'type': 'string', 'minLength': 1,
                          'description': 'The one connected species to add. Do not write new atom numbers. Write O=O for another O2, O for water, and so on.'}},
        required=('kind', 'mapped_smiles'))


def model_tool_definitions(s, internal):

    """Model-facing tools. ``internal`` is the full internal list (used to copy shared schemas)."""
    by_name = {t['function']['name']: t for t in internal}
    tools = [define_structure_schema()]
    tools.append(expand_chain_schema())
    tools.append(supplement_pool_schema())
    tools.append(check_steps_schema())
    tools.append(inspect_schema())
    tools.append(draw_schema())
    for name in ('review_paths', 'request_user_decision', 'report_infeasible'):
        tools.append(deepcopy(by_name[name]))
    review = tools[-3]['function']
    review['description'] = (
        'Does not verify a step, does not output the stepwise mechanism figure, and does not judge whether the question is answered. '
        'This tool does not output the mechanism figure. Organize the verified mechanism yourself and call draw. The tool only draws what you specify. '
        'This tool does not end the turn. ' + ENVELOPE)
    tools[-1]['function']['description'] = (
        'When you judge the goal unreasonable, or the mechanism question cannot continue as stated, tell the human why and stop this exploration. '
        'reason (1-4000 characters) is that explanation. Then hand the dialog back and wait. Do not start another round yourself. '
        'A step that failed verification is not task complete. ' + ENVELOPE)
    for name in ('web_search', 'read_source', 'propose_added_rule', conversation_title.TOOL):
        if name in by_name:
            tools.append(deepcopy(by_name[name]))
    return tools


PUBLIC = ('define_structure', 'expand_chain', 'supplement_pool', 'check_steps', 'inspect', 'draw', 'review_paths',
          'request_user_decision', 'report_infeasible', 'web_search', 'read_source', 'propose_added_rule', conversation_title.TOOL)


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
    if name == 'check_steps':
        steps = args.get('steps') or []
        start = args.get('start_from', 'latest')
        problems = []
        if isinstance(start, dict):
            problems.append({'code': 'pool_is_the_current_state', 'field': 'start_from', 'actual': start,
                             'expected': 'omitted or "latest"',
                             'message': 'The complete pool in the latest receipt is the current state. This tool does not select a recorded intermediate.'})
            raise ToolProblems(problems)
        if args.get('submit'):
            if not steps:
                problems.append({'code': 'one_step_when_checking', 'field': 'steps', 'actual': 0, 'expected': 1,
                                 'message': 'Write exactly one step n. submit=true does not output a figure.'})
            if problems:
                raise ToolProblems(problems)
            ignored = sorted({k for step in steps for k in step if k in VERIFY_ONLY_FIELDS})
            clean = [{k: v for k, v in step.items() if k in SUBMIT_FIELDS} for step in steps]
            internal = {'steps': clean}
            if s.get('task_digest'):
                internal['task_digest'] = s['task_digest']
            return 'submit_mechanism', internal, ({'ignored_fields': ignored} if ignored else {})
        if len(steps) != 1:
            raise ToolProblems([{'code': 'one_step_when_checking', 'field': 'steps', 'actual': len(steps), 'expected': 1,
                                 'message': 'Write exactly one step n. Send the next step after this one is accepted. submit=true does not output a figure.'}])
        step = steps[0]
        internal = {'state_id': 'start' if start == 'start' else None,
                    'bond_changes': step.get('bond_changes'), 'family': step.get('family'),
                    'photons': step.get('photons'), 'consumes_oxygen': step.get('consumes_oxygen')}
        if 'products' in step:
            internal['products'] = step['products']
        # atom_maps, resonance_form, step_summary, route_hypothesis are not the step.
        # Do not copy them into verification. A length limit on them must not stop the check.
        return 'verify_step', internal, {}
    if name == 'inspect':
        what = args.get('what')
        problems = _unused(args, INSPECT_FIELDS.get(what, ()), 'what', what)
        view = args.get('view')
        if what == 'structure' and view and view not in ('summary', 'atoms', 'changes', 'continuation'):
            problems.append({'code': 'view_not_for_structure', 'field': 'view', 'actual': view,
                             'expected': ['summary', 'atoms', 'changes', 'continuation'], 'message': 'This view is for what=paths.'})
        if what == 'paths' and view and view not in ('summary', 'bond_changes', 'oxygen_fate', 'local_structure'):
            problems.append({'code': 'view_not_for_paths', 'field': 'view', 'actual': view,
                             'expected': ['summary', 'bond_changes', 'oxygen_fate', 'local_structure'], 'message': 'This view is for what=structure.'})
        if problems:
            raise ToolProblems(problems)
        rest = {k: v for k, v in args.items() if k != 'what'}
        if what == 'mixture':
            return 'inspect_current_mixture', rest, {}
        if what == 'structure':
            return 'inspect_structure', {'focus': rest.get('view', 'summary'), 'atom_ids': rest.get('atom_ids', []),
                                         'source': rest.get('source', 'research')}, {}
        if what == 'paths':
            return 'inspect_paths', rest, {}
        return 'inspect_tool_receipt', {'call_id': rest.get('call_id'), 'tool': rest.get('tool')}, {}
    if name == 'draw':
        action = args.get('action')
        problems = _unused(args, DRAW_FIELDS.get(action, ()), 'action', action)
        if action == 'show' and not args.get('reactants'):
            problems.append({'code': 'reactants_missing', 'field': 'reactants', 'actual': None, 'expected': 'at least one SMILES',
                             'message': 'action=show needs reactants.'})
        if action == 'canvas':
            for key in ('kind', 'explanation'):
                if not args.get(key):
                    problems.append({'code': key + '_missing', 'field': key, 'actual': None, 'expected': 'a value',
                                     'message': f'action=canvas needs {key}.'})
        if problems:
            raise ToolProblems(problems)
        rest = {k: v for k, v in args.items() if k != 'action'}
        return ('draw_chemistry' if action == 'show' else 'propose_drawing_edit'), rest, {}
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
    'verify_step': 'check_steps (submit=false)', 'submit_mechanism': 'check_steps (submit=true)',
    'select_intermediate': 'check_steps (start_from an intermediate)',
    'search_paths': 'search (scope=task)', 'search_gap': 'search (scope=gap)', 'continue_search': 'search (scope=continue)',
    'inspect_current_mixture': 'inspect (what=mixture)', 'inspect_structure': 'inspect (what=structure)',
    'inspect_paths': 'inspect (what=paths)', 'inspect_tool_receipt': 'inspect (what=receipt)',
    'draw_chemistry': 'draw (action=show)', 'propose_drawing_edit': 'draw (action=canvas)',
    'resolve_drawn_structure': 'draw (action=canvas)', 'define_material': 'define_structure',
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
