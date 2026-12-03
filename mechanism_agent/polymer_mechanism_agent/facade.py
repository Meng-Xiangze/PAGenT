"""The tools the model sees, and how each call maps to one engine operation.

Every model tool has one purpose and a complete description. A call is
translated into exactly one internal operation; the journal keeps the internal
operation name so the workbench, replay and verified-prefix logic stay the same.
"""
from copy import deepcopy

from . import conversation_title

S = {'type': 'string'}
RECEIPT_SCHEMA = 'pagent.tool-receipt.v2'

STAR = ('About *: a * has exactly two uses. (1) In the automatically produced mechanism figure each * is drawn as a wavy '
        'line, meaning the chain continues there. (2) To extend the written segment, use *. A * is the place where you '
        'attach another segment with define_structure (attach) when you decide the written segment is too short. You may '
        'write that * when you first record the structure, so the segment can be extended there. Whether to extend, and '
        'what to attach, is your decision. A * has no other chemical meaning: it is not an atom, an end group, a radical, '
        'an R group or a cap, and it is never part of a reactant, product or target. The engine never rejects a structure '
        'because it contains *, and never guesses what lies beyond a *.')

ENVELOPE = ('Receipt: every call returns {schema, call_id, tool, ok, outcome, result, problems, next_action}. ok=true means '
            'the operation did what was asked and result holds what was built or found. ok=false means it did not; problems '
            'lists every problem found, each {code, field, actual, expected, message}. outcome is one of returned, rejected, '
            'deferred, ambiguous, interrupted, error.')

BOND_CHANGE = {'type': 'object', 'properties': {
    'atom_maps': {'type': 'array', 'items': {'type': 'integer', 'minimum': 1}, 'minItems': 2, 'maxItems': 2,
                  'description': 'The two atom-map numbers of the bond.'},
    'before': {'type': 'number', 'enum': [0, 1, 1.5, 2, 3], 'description': 'Bond order before the step; 0 means no bond.'},
    'after': {'type': 'number', 'enum': [0, 1, 1.5, 2, 3], 'description': 'Bond order after the step; 0 means the bond breaks.'}},
    'required': ['atom_maps', 'before', 'after'], 'additionalProperties': False}

STEP = {'type': 'object', 'additionalProperties': False, 'properties': {
    'bond_changes': {'type': 'array', 'items': BOND_CHANGE, 'minItems': 1,
                     'description': 'Every bond whose order changes in this elementary step, by atom-map numbers of the current mixture.'},
    'products': {'type': 'array', 'items': S, 'minItems': 1,
                 'description': 'SMILES of the species this step forms, or of the whole resulting mixture.'},
    'event_id': {'type': 'string', 'minLength': 1,
                 'description': 'An event_id copied from an earlier receipt (matching_legal_events, events or continuation_options). Never invent one.'},
    'family': {'type': 'string', 'minLength': 1, 'maxLength': 120,
               'description': 'Exact engine reaction family name or rule id, when you know it. Narrows matching; omit when unsure.'},
    'atom_maps': {'type': 'array', 'items': {'type': 'integer', 'minimum': 1}, 'minItems': 1, 'maxItems': 8, 'uniqueItems': True,
                  'description': 'Atom-map numbers of the reacting site. Use when the step is given by products or family without bond_changes, so matching stays on that site. Not used when submit=true.'},
    'photons': {'type': 'integer', 'minimum': 0,
                'description': '1 if this step is a photon absorption, 0 if it is not. Omit to allow either.'},
    'consumes_oxygen': {'type': 'boolean', 'description': 'true if this step takes O2 from the open oxygen supply, false if not. Omit to allow either.'},
    'auto_materialize': {'type': 'boolean',
                         'description': 'Only for a canvas structure whose * marks have periodic connections: when true, the engine first attaches copies of the drawn unit toward the atoms the step needs (at most 4 attachments), then checks the step once. For a define_structure material nothing is attached; attach a segment yourself. Not used when submit=true.'},
    'resonance_form': {'type': ['integer', 'string'],
                       'description': 'Which drawing of the resulting state to return: a 0-based resonance-form index or the SMILES of that form. Changes only the drawing, never the chemistry. Not used when submit=true.'},
    'step_summary': {'type': 'string', 'minLength': 1, 'maxLength': 240,
                     'description': 'One plain sentence (at most 240 characters) in the conversation language naming the site and what changes. No atom-map numbers. Not used when submit=true.'}},
    'anyOf': [{'required': ['bond_changes']}, {'required': ['products']}, {'required': ['event_id']}]}

SUBMIT_FIELDS = ('bond_changes', 'products', 'family', 'photons', 'consumes_oxygen', 'event_id')
VERIFY_ONLY_FIELDS = ('atom_maps', 'auto_materialize', 'resonance_form', 'step_summary')


def _schema(name, description, properties, required=(), extra=None):
    params = {'type': 'object', 'properties': properties, 'required': list(required), 'additionalProperties': False}
    if extra:
        params.update(extra)
    return {'type': 'function', 'function': {'name': name, 'description': description, 'parameters': params}}


def define_structure_schema():
    return _schema('define_structure', (
        'Record the starting structure of the material: one mapped SMILES you write yourself. Use it for every polymer '
        'or molecule you study: a chain segment with its real end groups, several repeat units, a random copolymer '
        'sequence, a branched or crosslinked network, a radical, ion or defect at one site, or a complete finite molecule. '
        'You decide how much of the material to write and in what order the units appear. A real end group is written as its atoms '
        '(a hydroxyl chain end is written O). Where the chain continues beyond the written segment, and when you want to extend it, write *. '
        + STAR + ' '
        'mapped_smiles: atom-map numbers ([C:5]) are optional; unmapped real atoms and all hydrogens are numbered by the '
        'engine after your highest number, and the receipt lists every number. Each real-atom map number may be used once. '
        'Each * is bonded to exactly one atom; give a * its own map number ([*:100]) if you may attach a segment there later. '
        'attach: lengthen the structure recorded by the previous define_structure call instead of rewriting it. Each item '
        'names the [*:N] to replace (at=N) and segment_smiles. The first atom written in segment_smiles bonds to the atom '
        'that carried that *, with the same bond order; the segment may contain its own * marks. Use either mapped_smiles '
        'or attach, not both. Attaching, like any new definition, replaces the starting structure. Check the next steps from the start. '
        'The reactant pool is the structure you write here. Components separated by a dot are separate species in that pool. '
        'A connected component that carries a * is the polymer fragment. Every other disconnected component is an ordinary '
        'reactant of that pool, with its own atom maps; it is not part of the chain. '
        'To bring in another polymer chain, or a species the supply rules treat as unlimited, write it as its own component. If steps have already been accepted, writing new dot-separated components adds them to the current mixture and keeps those steps. '
        'If the user named a product, stated that the work is in the dark or under light, described acid, base, or hydrolysis, '
        'or stated the O2 electronic term or an open air supply, '
        'fill targets, photons, ionic, oxygen_term and oxygen_reservoir on this call. You may also set or change them later with another define_structure call; omitted fields keep their previous values. '
        'Neutral O2 written as its own component (O=O or [O][O]) is an oxygen species. Set oxygen_term, or it is recorded as unknown '
        'and no triplet or singlet O2 step will run. The drawing does not choose the term, and the engine does not infer it from air or heat. '
        'Ozone is not O2. A disconnected three-oxygen component is its own species. Write neutral ozone as [O-][O+]=O; that is the drawing concerted ozone plus alkene cycloaddition uses. '
        'A diradical, cyclic, or OOO drawing is recorded as written, including any implicit hydrogens, and is not rewritten into [O-][O+]=O. '
        'If the drawing is not that Lewis structure, ozone cycloaddition will not run, and the receipt says so and how to write it. '
        'Do not set oxygen_term on ozone, and do not treat ozone formal charges as a reason to open ionic channels. '
        'This is not a separate task-building step. If you leave them unset, the job has no named product and does not forbid light: '
        'a submitted pathway is then recorded only as a verified sequence, not as a path to a named product, and photo rules remain allowed. '
        'Ionic channels stay off unless the written structure already contains a real ion, in which case they are opened automatically and the receipt shows ionic true. '
        'The formal charges in Lewis ozone [O-][O+]=O are not a real ion and do not open ionic channels. '
        'The receipt lists every recorded target, the light condition (unspecified, dark, open illumination, or the numeric cap), whether ionic channels are on, '
        'pool_species (each connected component as polymer_fragment, molecule, oxygen, or ozone, with its atom maps; a component that continues has open_ports, each with written_star_map of that *, the real anchor_map it is on, and bond_order; a * is not an atom; for O2, oxygen_term), '
        'and oxygen_reservoir. If written O2 is unknown, oxygen_term_unassigned is true and oxygen_how says how to set oxygen_term or oxygen_reservoir. '
        'If a three-oxygen component is present, ozone_how says whether it is Lewis ozone, or why ozone steps will not run and how to write [O-][O+]=O. '
        'Do not ask the user to turn ionic chemistry on or off; set ionic here from what they already said. '
        'On success the result lists written_smiles, every continuation mark (written map number, the atom it is on, bond '
        'order), the real formula, the number of connected components. Every real atom may react. On failure every problem in the input is listed. ' + ENVELOPE), {
        'name': {'type': 'string', 'minLength': 1, 'maxLength': 200, 'description': 'Name of the material, as you will refer to it.'},
        'mapped_smiles': {'type': ['string', 'null'], 'description': 'The whole structure, including every separate species in the reactant pool. Null when attach is used.'},
        'attach': {'type': ['array', 'null'], 'minItems': 1, 'items': {'type': 'object', 'additionalProperties': False,
                   'required': ['at', 'segment_smiles'], 'properties': {
                       'at': {'type': 'integer', 'minimum': 1, 'description': 'N of the [*:N] in the recorded structure that this segment replaces.'},
                       'segment_smiles': {'type': 'string', 'minLength': 1, 'description': 'The segment. Its first written atom bonds where the * was. New map numbers must not repeat ones already used.'}}},
                   'description': 'Segments to attach at * marks of the recorded structure. Null when writing a whole structure.'},
        'assumptions': {'type': 'array', 'items': {'type': 'string', 'maxLength': 400},
                        'description': 'Each structural or condition choice the user did not state, one sentence each. May be empty.'},
        'targets': {'type': ['array', 'null'],
                    'description': 'The products the user named. Omit to keep a previously recorded list. Null or an empty list means no named product. Each item needs mode and either smiles or smarts, not both. mode=formed: the product need only appear at some step and may be consumed later. mode=final: it must still be in the mixture at the end. smiles is a complete molecule. smarts is a substructure (for a backbone feature use scope=polymer_fragment). scope is molecule, fragment, or polymer_fragment; default molecule for smiles and fragment for smarts. Use polymer_fragment for a feature on the polymer chain: the match must lie on a connected component that carries a continuation mark. '
                                   'A small molecule written beside the chain is not the chain. A * is never part of a target. '
                                   'A path counts only when every listed product is satisfied, and only when a step of that path produced it. '
                                   'A product already in the starting mixture is not a found path.',
                    'items': {'type': 'object', 'additionalProperties': False, 'required': ['mode'],
                              'properties': {
                                  'smiles': {'type': ['string', 'null'], 'description': 'Complete-molecule SMILES of this product. Null when smarts is used.'},
                                  'smarts': {'type': ['string', 'null'], 'description': 'Substructure SMARTS of this product. Null when smiles is used.'},
                                  'name': {'type': ['string', 'null'], 'maxLength': 120, 'description': 'Optional short name, for example HCl.'},
                                  'scope': {'type': 'string', 'enum': ['molecule', 'fragment', 'polymer_fragment'],
                                            'description': 'molecule for a free complete molecule. polymer_fragment for a feature on the chain: the matched atoms must sit on a connected component that carries a continuation mark, not on a disconnected small molecule in the same written structure. fragment for another substructure.'},
                                  'mode': {'type': 'string', 'enum': ['formed', 'final'],
                                           'description': 'formed: appears at some step. final: still present at the end.'}}}},
        'photons': {'type': ['integer', 'null'], 'minimum': 0,
                    'description': 'User-stated light condition. 0 if the user said dark, no light, or thermal / thermo-oxidative work without illumination: photo rules are then forbidden. null if the user stated illumination without a finite dose: light is open and a path must absorb at least one photon. A positive integer if the user stated a finite photon cap. Omit only when the user said nothing about light; omission does not forbid photo rules and does not change a previously recorded value. Do not add light the user did not state.'},
        'ionic': {'type': 'boolean',
                  'description': 'User-stated ionic condition. True if the user described acid, base, hydrolysis, or other ionic chemistry: proton transfer and other ionic elementary steps are then allowed. False if the user required a non-ionic process. Omit only when the user said nothing about this; omission keeps the previous value, and if none was recorded ionic channels stay off, unless the written structure already contains a real ion: they are then opened automatically and the receipt shows ionic true. Do not ask the user to change this field; set it here from what they already said. If a step is rejected only because ionic channels are off, and the request involves acid, base or hydrolysis, set ionic=true and retry.'},
        'oxygen_term': {'type': ['string', 'null'],
                        'enum': ['X3Sigma_g-', 'a1Delta_g', 'b1Sigma_g+', 'unknown', None],
                        'description': 'Electronic term of every neutral O2 written as its own component in mapped_smiles. '
                                       'X3Sigma_g- for ground-state triplet O2 (ordinary air). a1Delta_g for O2(a1Δg). '
                                       'b1Sigma_g+ for O2(b1Σg+). unknown when the term is not known: O2 steps then will not run. '
                                       'Omit to keep the previous value; if none was recorded, written O2 is unknown. '
                                       'Null clears a previous value, and written O2 is then unknown. '
                                       'Do not set this when the structure contains no written O2. Do not also set oxygen_reservoir. '
                                       'The drawing O=O or [O][O] does not itself choose a term. Ozone [O-][O+]=O and any other three-oxygen drawing are not O2 and do not take this field.'},
        'oxygen_reservoir': {'type': ['string', 'null'],
                             'enum': ['X3Sigma_g-', 'a1Delta_g', None],
                             'description': 'An open oxygen supply that is not written as a molecule. '
                                            'X3Sigma_g- for ambient air. a1Delta_g for a stated open singlet supply. '
                                            'Null clears it. Omit to keep the previous value; if none was recorded there is no open supply. '
                                            'Do not also draw O2 in mapped_smiles. Do not invent a finite O2 count for an open supply. '
                                            'A step that takes O2 from this supply uses consumes_oxygen; the receipt then shows available_oxygen_supply and its event_id.'}},
        required=('name', 'mapped_smiles', 'assumptions'))


def check_steps_schema():
    return _schema('check_steps', (
        'Check elementary steps against the engine rules. The engine checks atom and charge conservation and whether a '
        'built-in or added rule produces exactly this step; it does not rank chemistry and does not search. '
        'submit=false (checking): steps must contain exactly one step. It is checked against the mixture chosen by '
        'start_from. If it is accepted, the resulting mapped mixture becomes the latest state and the receipt returns it '
        'so you can propose the next step. If it is rejected, problems lists every reason found and the receipt lists the '
        'legal events at that site (event_id, bond changes, products). '
        'The receipt leads with state, then checked_atom_instances. '
        'Each state row is one connected instance, not an engine token and not a name or a formula. Identity is atom_maps: the real atoms of that component. Two instances with the same mapped graph are two rows when their atom_maps differ. mapped_smiles is that component only. A * drawn there is a continuation mark, not an atom, and it has no atom map. open_ports, when present, are those marks: written_star_map is the number written on that *, anchor_map is the real atom it is attached to, bond_order is the bond of that mark. kind is polymer_region when the instance has open continuation, oxygen for an O2 species (oxygen_term is its recorded term), otherwise complete_species. token_kind and unmapped smiles are kept only as extra fields; do not use them as identity. '
        'checked_atom_instances lists every map in the proposed bond_changes, or in the returned event when the proposal named no maps. '
        'Each entry is the instance that contained that map in the mixture the step was checked against. '
        'If the map is not in that mixture, not_in_current_state is true. If the map is on several instances, in_several_instances lists them. '
        'Every bond_changes list in the receipt (event, nearby_legal_events, matching_legal_events) carries the same atom_instances on each edit. '
        'On accepted, state is the mixture after the step. On rejected, ambiguous or deferred, state is the unchanged mixture the step was checked against. '
        'These labels do not change whether the step is accepted. '
        'submit=true (delivering the pathway): steps is the complete ordered pathway from the initial mixture of the '
        'current task; start_from must be "start" or omitted. The engine checks every step and that the final mixture '
        'contains every target. An accepted submit records the pathway as engine-verified; this is how to deliver '
        'a mechanism unless a checked step already recorded it (see below). If any step or the target check fails, nothing is recorded and problems says which step number '
        'failed and why; a target mismatch says whether connectivity, stereochemistry, charge or radical count differs. '
        'An accepted submit=false step that forms every target also records the pathway as engine-verified '
        '(recorded_path=true in its receipt); a later submit=true is then not needed. '
        'Fields atom_maps, auto_materialize, resonance_form and step_summary are only used when submit=false; with submit=true '
        'they are ignored and the receipt names them in ignored_fields. '
        'start_from: "latest" (default) continues from the last accepted step; "start" restarts from the initial mixture; '
        '{"prefix_digest"} or {"path_digest","step_number"} selects a recorded intermediate mixture (copy the digest from a '
        'receipt; step_number is 1-based and starts after that step). Selecting an intermediate requires steps=[]; the '
        'receipt returns the selected mixture, then check the next step with start_from="latest". '
        'A step needs at least one of bond_changes, products or event_id. If a step needs atoms beyond a * of the written '
        'structure, the receipt says so and names the *: attach a segment there with define_structure. '
        'route_hypothesis (at most 320 characters) is a brief candidate route toward the target, given on the first check. '
        'Give step_summary on every check. If the site, electronic state or rule is unclear, call inspect with what=mixture '
        'and atom_maps (and family) first, and choose one of the returned event_id values. When a step needs O2 from the open supply and the '
        'receipt shows available_oxygen_supply, check that event_id as a step. '
        'Written O2 is a molecule in the mixture; its electronic term is the oxygen_term recorded by define_structure. '
        'Triplet O2 capture requires oxygen_term X3Sigma_g- on that written O2, or oxygen_reservoir X3Sigma_g- with no drawn O2. '
        'If the term is unknown, or there is no open supply, the receipt says so and repeats how to set oxygen_term or oxygen_reservoir; '
        'the capture step will not appear among the legal events until one of those is set. A step that only redraws resonance or adds '
        'nothing is not a chemical step. '
        + ENVELOPE), {
        'submit': {'type': 'boolean', 'description': 'false: check one step and advance. true: deliver the complete pathway.'},
        'steps': {'type': 'array', 'items': STEP, 'description': 'submit=false: exactly one step (or [] to only select an intermediate). submit=true: every step in order, at least one.'},
        'start_from': {'description': '"latest", "start", {"prefix_digest": ...} or {"path_digest": ..., "step_number": n}.',
                       'anyOf': [{'type': 'string', 'enum': ['latest', 'start']},
                                 {'type': 'object', 'additionalProperties': False, 'required': ['prefix_digest'],
                                  'properties': {'prefix_digest': {'type': 'string', 'pattern': '^[a-f0-9]{64}$'}}},
                                 {'type': 'object', 'additionalProperties': False, 'required': ['path_digest', 'step_number'],
                                  'properties': {'path_digest': {'type': 'string', 'pattern': '^[a-f0-9]{64}$'},
                                                 'step_number': {'type': 'integer', 'minimum': 1}}}]},
        'route_hypothesis': {'type': 'string', 'minLength': 1, 'maxLength': 320,
                             'description': 'Optional, at most 320 characters: the candidate route you are testing.'}},
        required=('submit', 'steps'))


def search_schema():
    return _schema('search', (
        'Let the engine search for pathways in the current task. It enumerates legal steps; it does not judge plausibility. '
        'scope="task": search the prepared task from the latest verified state, with the task depth and budgets (an unset '
        'depth uses 12). It runs only after at least one chemical step of this task was accepted by check_steps; otherwise '
        'it is deferred with code chemical_step_not_accepted. '
        'scope="gap": search 1 or 2 steps from the latest verified mixture to target_smiles, an explicit nearby '
        'intermediate you name (depth 1 or 2, default 2; budget optional). Also requires an accepted step. '
        'scope="continue": resume or widen the previous search from its checkpoint (optional depth, path_count 1-100). Use '
        'only when the user asks to continue or widen it. '
        'Fields that the chosen scope does not use are listed as problems. A partial result caused by the shared time budget '
        'includes truncation_note. path_count 0 with stop_reason user_stopped is a stopped search, not an exhausted one. A '
        'miss is not proof that the reaction cannot occur. '
        'A recorded path always contains at least one step that produced the target. A target already present in the starting '
        'mixture is not a path; the receipt then says target_already_present and which species and atom maps matched, and path_count does not include it. '
        'polymer_fragment on a target matches only a connected component that carries a continuation mark, not a disconnected small molecule written beside the chain. '
        + ENVELOPE), {
        'scope': {'type': 'string', 'enum': ['task', 'gap', 'continue']},
        'target_smiles': {'type': 'string', 'minLength': 1, 'description': 'scope=gap only: the nearby intermediate to reach.'},
        'depth': {'type': 'integer', 'minimum': 1, 'description': 'scope=gap: 1 or 2. scope=continue: new depth limit.'},
        'budget': {'type': 'integer', 'minimum': 1, 'description': 'scope=gap only: maximum states to expand.'},
        'path_count': {'type': 'integer', 'minimum': 1, 'maximum': 100, 'description': 'scope=continue only: number of pathways wanted.'}},
        required=('scope',))


SEARCH_FIELDS = {'task': (), 'gap': ('target_smiles', 'depth', 'budget'), 'continue': ('depth', 'path_count')}

INSPECT_FIELDS = {
    'mixture': ('atom_maps', 'family', 'candidate_limit', 'species_offset', 'resonance_form'),
    'structure': ('source', 'view', 'atom_ids'),
    'paths': ('view', 'event_id', 'path_rank', 'step_number', 'atom_maps', 'rule_id', 'previous_hit'),
    'receipt': ('call_id', 'tool'),
}


def inspect_schema():
    return _schema('inspect', (
        'Read recorded facts. Never changes the structure, task or mixture and never ends the turn. what selects the source: '
        'what="mixture": the current mapped mixture. species is the current state as connected instances. '
        'Each state row is one connected instance, not an engine token and not a name or a formula. Identity is atom_maps: the real atoms of that component. Two instances with the same mapped graph are two rows when their atom_maps differ. mapped_smiles is that component only. A * drawn there is a continuation mark, not an atom, and it has no atom map. open_ports, when present, are those marks: written_star_map is the number written on that *, anchor_map is the real atom it is attached to, bond_order is the bond of that mark. kind is polymer_region when the instance has open continuation, oxygen for an O2 species (oxygen_term is its recorded term), otherwise complete_species. token_kind and unmapped smiles are kept only as extra fields; do not use them as identity. '
        'Add atom_maps and/or family to list the legal '
        'events at those atoms (all listed atoms must take part); candidate_limit 1-6 (default 4); species_offset pages the '
        'species list; resonance_form chooses the drawing only. '
        'what="structure": graph facts of the recorded starting structure (source="research", default) or of the canvas '
        '(source="drawing"); view is summary, atoms, changes (canvas only) or continuation; atom_ids like "a5" narrow the atoms. '
        'what="paths": recorded pathways; view is summary, bond_changes, oxygen_fate or local_structure. For local_structure '
        'give event_id ("last" works), or path_rank with step_number, and optionally atom_maps or rule_id; previous_hit=true '
        'reads the latest earlier search with pathways. '
        'what="receipt": earlier tool receipts of this conversation; call_id for one call, tool to filter by tool name, '
        'neither for the 5 most recent. '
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
                  'description': 'show only: current checks the drawn reactants against the current verified mixture; illustration is a labelled schematic that verifies nothing.'},
        **canvas}
    return _schema('draw', (
        'Draw chemistry. action="show" puts a structure or reaction drawing in the chat (reactants, optional products, '
        'caption, basis). A drawing is never a verified step and never answers a mechanism request; only check_steps with '
        'submit=true does. action="canvas" edits the workbench canvas: kind=replace with mapped_smiles, kind=edit with '
        'atom_edits and bond_edits (canvas atom ids aN), or kind=assemble with units. Applied canvas edits can be undone and '
        'do not change the research structure. The canvas is only for communicating a structure. To use it as the research structure, the user must ask for that explicitly. '
        + STAR + ' Fields of the other action are reported as problems. ' + ENVELOPE),
        props, required=('action',))


def model_tool_definitions(s, internal):
    """Model-facing tools. ``internal`` is the full internal list (used to copy shared schemas)."""
    by_name = {t['function']['name']: t for t in internal}
    tools = [define_structure_schema()]
    tools.append(check_steps_schema())
    tools.append(search_schema())
    tools.append(inspect_schema())
    tools.append(draw_schema())
    for name in ('review_paths', 'request_user_decision', 'report_infeasible'):
        tools.append(deepcopy(by_name[name]))
    review = tools[-3]['function']
    review['description'] = (
        'After check_steps(submit=true) or search has recorded an engine-verified pathway, save the reader-facing report. '
        'selected_ranks are the recorded pathway numbers to report, in their original rank order; excluded lists ranks left '
        'out with a reason each; report explains each elementary reaction in figure order. Does not verify or deliver a '
        'pathway. ' + ENVELOPE)
    tools[-1]['function']['description'] = (
        'End the run after a real attempt when the task as stated cannot be satisfied. A real attempt is check_steps or search. reason (1-4000 characters) is the final '
        'answer and names the constraint that blocks the task. ' + ENVELOPE)
    for name in ('web_search', 'read_source', 'propose_added_rule', conversation_title.TOOL):
        if name in by_name:
            tools.append(deepcopy(by_name[name]))
    return tools


PUBLIC = ('define_structure', 'check_steps', 'search', 'inspect', 'draw', 'review_paths',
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
            if steps:
                problems.append({'code': 'select_with_steps', 'field': 'steps', 'actual': len(steps), 'expected': 0,
                                 'message': 'Selecting an intermediate takes steps=[]; check the next step afterwards with start_from="latest".'})
            if args.get('submit'):
                problems.append({'code': 'select_with_submit', 'field': 'submit', 'actual': True, 'expected': False,
                                 'message': 'A submitted pathway always starts from the initial mixture; use start_from="start".'})
            if problems:
                raise ToolProblems(problems)
            return 'select_intermediate', dict(start), {}
        if args.get('submit'):
            if not steps:
                problems.append({'code': 'no_steps', 'field': 'steps', 'actual': 0, 'expected': 'at least 1',
                                 'message': 'submit=true needs the complete ordered pathway.'})
            if start == 'latest' and 'start_from' in args:
                problems.append({'code': 'submit_start', 'field': 'start_from', 'actual': start, 'expected': 'start or omitted',
                                 'message': 'A submitted pathway always starts from the initial mixture.'})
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
                                 'message': 'submit=false checks exactly one step. Send the next step after this one is accepted, or the whole pathway with submit=true.'}])
        step = steps[0]
        internal = {'state_id': 'start' if start == 'start' else None,
                    'bond_changes': step.get('bond_changes'), 'family': step.get('family'),
                    'photons': step.get('photons'), 'consumes_oxygen': step.get('consumes_oxygen')}
        for key in ('products', 'atom_maps', 'event_id', 'auto_materialize', 'resonance_form', 'step_summary'):
            if key in step:
                internal[key] = step[key]
        if args.get('route_hypothesis'):
            internal['route_hypothesis'] = args['route_hypothesis']
        return 'verify_step', internal, {}
    if name == 'search':
        scope = args.get('scope')
        problems = _unused(args, SEARCH_FIELDS.get(scope, ()), 'scope', scope)
        if scope == 'gap' and not args.get('target_smiles'):
            problems.append({'code': 'target_smiles_missing', 'field': 'target_smiles', 'actual': None, 'expected': 'a SMILES',
                             'message': 'scope=gap needs target_smiles, the nearby intermediate to reach.'})
        if scope == 'gap' and args.get('depth') not in (None, 1, 2):
            problems.append({'code': 'gap_depth', 'field': 'depth', 'actual': args.get('depth'), 'expected': '1 or 2',
                             'message': 'A gap search is 1 or 2 steps deep.'})
        if problems:
            raise ToolProblems(problems)
        if scope == 'task':
            return 'search_paths', {'task_digest': s.get('task_digest')}, {}
        if scope == 'gap':
            return 'search_gap', {k: args[k] for k in ('target_smiles', 'depth', 'budget') if k in args}, {}
        return 'continue_search', {'resume_requested': True, 'task_digest': s.get('task_digest'),
                                   **{k: args[k] for k in ('depth', 'path_count') if k in args}}, {}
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
