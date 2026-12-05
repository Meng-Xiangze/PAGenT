"""Next-action hints grounded solely in the tool's recorded result.

Hints do not execute tools or alter a receipt outcome. They distinguish the
observable facts from permissible follow-ups; the user's request still decides
whether any further action is wanted.
"""

SEARCH = {'search_paths', 'continue_search'}
DRAW_EDIT = {'propose_drawing_edit', 'resolve_drawn_structure'}
FACTS = {
    'build_search_task': ('task_digest', 'target_structure', 'element_inventory', 'initial_state',
                          'structure_source', 'search', 'focus', 'reason', 'reason_code', 'message', 'detail'),
    'verify_step': ('pool', 'n', 'accepted_step', 'pool_established', 'before', 'after', 'replaced', 'verified_change', 'electron_rearrangement', 'problems', 'reason',
                    'reason_code', 'message', 'under_current_expansion_of_the_chain'),
    'draw_chemistry': ('reason_code', 'reference_prefix', 'reactant_mismatches', 'balance_delta', 'chemical_drawing'),
    'inspect_current_mixture': ('candidate_focus', 'candidate_status', 'legal_candidates', 'window_failures'),
    'submit_mechanism': ('recorded_path', 'verification', 'candidates', 'reason', 'explanation', 'step_number', 'step_receipt', 'final_state', 'reason_code', 'message', 'detail'),
    'report_infeasible': ('reason', 'explanation', 'report', 'reason_code', 'message', 'detail'),
    'search_gap': ('applied_steps', 'state', 'target_reached', 'recorded_path', 'verification',
                   'unapplied_families', 'unreplayed', 'gap_target_reached', 'target_structure', 'stop_reason', 'expanded', 'reason', 'reason_code', 'message', 'detail'),
    'search_paths': ('paths', 'candidates', 'path_count', 'replay_status', 'verification',
                     'stop_reason', 'network_summary', 'checkpoint_exists', 'task_used', 'reason_code', 'message', 'detail'),
    'inspect_paths': ('status', 'reason', 'source', 'paths', 'replay_status', 'verification', 'local_structure',
                      'reply', 'oxygen_flow', 'network_summary', 'input_ledger'),
    'propose_drawing_edit': ('actual_structure', 'reference', 'completion_required', 'changes'),
    'inspect_structure': ('status', 'facts', 'reason', 'unmatched_atom_ids', 'reply'),
    'define_material': ('name', 'structure', 'actual_backbone_elements', 'actual_formula', 'repeat_smiles'),
    'define_explicit_context': ('material_reference', 'structure', 'active_atom_maps', 'external_components', 'cutoffs', 'cutoff_summary'),
    'confirm_task': ('task_digest', 'confirmed'),
    'confirm_material': ('structure_sha256', 'confirmed', 'already_confirmed'),
    'use_drawn_structure': ('reference', 'structure_sha256', 'confirmed', 'after_save'),
    'review_paths': ('selected_ranks', 'report', 'review_saved'),
    'inspect_tool_receipt': ('receipts',),
    'web_search': ('results', 'status'),
    'read_source': ('excerpt', 'focus_status', 'source_url', 'evidence_level', 'figures_inspected', 'candidate_image_links'),
}
FACTS['continue_search'] = FACTS['search_paths']
FACTS['resolve_drawn_structure'] = FACTS['propose_drawing_edit']


ACCEPTED_ZH = '这一步已接受，n 加一。读这份完整物料池。接受这一步不是任务完成。再判断目标是否合理；尚未完整回答原问题时，自己写下一步。'
ACCEPTED_EN = ('This step is accepted and n increases by 1. Read this complete pool. Accepting this step is not the task being complete. '
               'Judge whether the goal is reasonable; if the original question is not yet fully answered, write the next step yourself.')
WAITING_ZH = ('规则已通过，这一步还没有接受：物料池没有更新，n 不变。after 是规则的原始产物。'
              '在不违背规则原意的前提下，本步产物是否需要电子重排，使电子态能量更低，并为下一步反应做准备？'
              '调用 decide_rearrangement 回答：需要就提交重排，不需要就说明理由。')
WAITING_EN = ("The rule passed. This step is not accepted yet: the pool is not updated and n is unchanged. after is the rule's original product. "
              "Without going against the rule's intent, do this step's products need an electronic rearrangement, so that their electronic state "
              'is lower in energy and ready for the next step? Answer with decide_rearrangement: submit the rearrangement if one is needed, '
              'or declare none_needed and say why.')
REARRANGEMENT_REJECTED_ZH = ('电子重排没有通过。物料池不变，n 不变，这一步仍在等待。problems 列出了全部原因。'
                             '修改后用 decide_rearrangement 再提交，或声明不需要并说明理由。')
REARRANGEMENT_REJECTED_EN = ('The electronic rearrangement did not pass. The pool is unchanged, n is unchanged, and this step is still waiting. '
                             'problems lists every reason. Submit a revised one with decide_rearrangement, or declare none_needed and say why.')


def product_molecules(result):
    """The molecules formed in this accepted step, not the rest of the pool."""
    if not isinstance(result, dict):
        return []
    after = result.get('after') or result.get('pool') or {}
    if isinstance(after, dict):
        mols = after.get('molecules') or []
    elif isinstance(after, list):
        mols = after
    else:
        mols = []
    by_id = {row.get('mol_id'): row for row in mols if isinstance(row, dict) and row.get('mol_id')}
    new = (result.get('replaced') or {}).get('new_molecules') or []
    ids = [row.get('mol_id') for row in new if isinstance(row, dict) and row.get('mol_id')]
    return [by_id[i] for i in ids if i in by_id]


def electronic_state_summary(result, language='en'):
    """Compact facts: unpaired electrons and formal charges on this step's product molecules."""
    mols = product_molecules(result)
    if not mols:
        return ''
    zh = language != 'en'
    none = '无' if zh else 'none'
    sep = '、' if zh else ', '
    parts = []
    for mol in mols:
        unpaired, charges = [], []
        for atom in mol.get('atoms') or []:
            if not isinstance(atom, dict):
                continue
            number = atom.get('number')
            element = atom.get('element')
            if number is None or not element:
                continue
            unpaired_count = atom.get('unpaired_electrons') or 0
            charge = atom.get('formal_charge') or 0
            if unpaired_count > 0:
                unpaired.append(f'{number} {element} {unpaired_count}')
            if charge:
                sign = f'{charge:+d}'
                charges.append(f'{number} {element} {sign}')
        if zh:
            parts.append(f"{mol.get('mol_id')}：单电子 {sep.join(unpaired) or none}；形式电荷 {sep.join(charges) or none}")
        else:
            parts.append(f"{mol.get('mol_id')}: unpaired electrons {sep.join(unpaired) or none}; formal charge {sep.join(charges) or none}")
    if zh:
        return '本步产物电子状态：' + '。'.join(parts) + '。'
    return "This step's products: " + '. '.join(parts) + '.'


def waiting_step_guidance(result, language='en'):
    """Receipt of a step whose rule passed: the rearrangement question and the product electronic-state facts."""
    view = {'after': (result or {}).get('after'), 'replaced': (result or {}).get('replaced')}
    if language == 'en':
        summary = electronic_state_summary(view, 'en')
        return WAITING_EN + ((' ' + summary) if summary else '')
    return WAITING_ZH + electronic_state_summary(view, 'zh')


_STORAGE_REASON_CODES = {
    'light_required_no_photon_absorption',
    'photo_oxidation_no_dioxygen_step',
    'duplicate_mechanism_signature',
    'duplicate_route',
    'path_quota_reached',
    'output_path_quota',
    'external_path_predicate_rejected',
}


def receipt_guidance(tool, result, language='zh', evidence=None):
    """One primary action and, only where warranted, a bounded alternative.

    `usable_facts` are pointers into the supplied evidence, not new claims.
    `required_evidence` names receipt fields or missing prerequisites rather than
    fabricated argument values. No hint authorizes a new action on its own.
    """
    visible = result if evidence is None else evidence
    zh = language != 'en'
    status = result.get('status')
    reason = result.get('reason')
    replay = (result.get('verification') or {}).get('status')

    def action(code, cn, en, target=None, required=()):
        value = {'code': code, 'text': cn if zh else en}
        if target:
            value['tool'] = target
        if required:
            value['required_evidence'] = list(required)
        return value

    def bundle(primary, *alternatives):
        fields = (*FACTS.get(tool, ()), 'question', 'reason', 'error_detail', 'error', 'error_code')
        facts = list(dict.fromkeys(k for k in fields if k in visible and visible[k] not in (None, [], {}, '')))
        return {'next_action': primary, 'usable_facts': facts, 'alternatives': list(alternatives)}

    def give(code, cn, en, target=None, required=()):
        return bundle(action(code, cn, en, target, required))

    def wait():
        return give('wait_for_user', '向用户呈现具体缺项并等回答；不要猜值，也不要继续执行。',
                    'Present the specific missing information and wait for the user; do not guess or proceed.',
                    required=('user_answer',))

    def review():
        return give('review_grounded_path', '只依据已回放的实际路径撰写机理；逐步核对物种、改键与参与条件。',
                    'Write the mechanism only from replayed paths, checking species, edits and participating conditions step by step.',
                    'review_paths', tuple(k for k in ('paths', 'candidates', 'verification', 'replay_status') if k in visible))

    def replay_needed():
        return give('report_unverified_candidate', '候选尚未通过回放，不写成已核验结果；说明当前缺口。',
                    'Do not present this candidate as verified; state the missing replay evidence.',
                    required=('passed_replay',))

    def no_hit():
        return give('report_no_hit', '说明在实际范围内未命中及停止原因；不要自动续搜、放宽限制或断言反应不可能。',
                    'Report the miss within the actual bounds and why the run stopped. Do not resume, widen bounds, or claim impossibility.',
                    required=('stop_reason',) if 'stop_reason' in visible else ())

    if tool == 'draw_chemistry' and result.get('not_a_mechanism_answer'):
        return give('continue_mechanism_engine',
                    '这张图不是逐步反应机理图，也不判断问题是否答完。用户画出的结构是问题的上下文。若这是机理问题且你判断合规，按主循环探索第 n 步并用工具层验证；已完成时再调用工具输出已验证步骤的机理图。没有建立任务或设定目标的工具。',
                    'This drawing is not the stepwise mechanism figure, and it does not judge whether the question is answered. A structure the user drew is context of the question. If this is a mechanism question and you judge it in order, explore step n in the main loop and have the tool layer verify it. When it is complete, call the tool that outputs the figure of the verified steps. There is no tool that builds a task or sets a target.')
    if tool == 'submit_mechanism' and status == 'accepted':
        return give('write_text_after_figure',
                    '逐步反应机理图已输出。现在按图的顺序写文字机理讲解，如实说明这条路径的可能性。写完即任务完成，把对话框交还给人类。不要再用工具判断任务是否完成。',
                    'The stepwise mechanism figure has been output. Now write the text explanation in figure order, and state honestly how plausible the path is. After that the task is complete. Hand the dialog back to the human. Do not call another tool to judge whether the task is complete.')
    if tool == 'draw_chemistry' and result.get('unverified_knowledge_answer'):
        return give('state_unverified_answer',
                    '用户明确要求不使用工具或引擎。可以作答，但必须明文写出此回答未经核验。',
                    'The user explicitly asked not to use tools or the engine. You may answer, and the answer must plainly say it is unverified.')
    if tool == 'draw_chemistry' and result.get('reason_code') == 'reactants_do_not_match_current_state':
        return give('anchor_drawing_to_recorded_state',
                    '按 reactant_mismatches 里 same_heavy_atom_inventory 的 recorded_smiles 重画反应物，或从当前已核验混合物复制 smiles。不要为了对上而增删原子、氢或自由基。若画的是不同前提下的独立示意，标明它不是当前路径的一步。',
                    'Redraw each reactant by copying recorded_smiles from reactant_mismatches[].same_heavy_atom_inventory[].recorded_smiles, or from the current verified mixture. Do not add or remove atoms, hydrogens, or radicals to force a match. Show a different starting assumption only as a separate illustration, not a step of this path.',
                    'draw_chemistry', ('reference_prefix', 'reactant_mismatches'))
    if tool == 'report_infeasible' and (result.get('reason_code') or reason) == 'attempt_required':
        return give('attempt_before_concluding',
                    '先做回执 detail 里列出的真实尝试，再判断无法完成，并写明挡住任务的约束。',
                    'Make one of the attempts listed in detail before concluding the task cannot be done, and name the constraint that blocks it.',
                    required=('detail',))
    if result.get('reason_code') in _STORAGE_REASON_CODES and tool in ('submit_mechanism', 'search_paths', 'continue_search', 'search_gap'):
        return give('read_storage_gate',
                    'message 写出路径未能保存的门。能满足该门就改步骤；若所述约束无法同时满足，在真实尝试后用 report_infeasible 写明挡住任务的约束。',
                    'message names the storage gate that blocked this path. Change the steps if they can meet that gate. If the stated constraints cannot be satisfied together, call report_infeasible after a real attempt and name the blocking constraint.',
                    required=('message', 'reason_code'))
    if status == 'waiting_user' or (tool == 'request_user_decision' and result.get('question')):
        return wait()
    if status == 'interrupted' or result.get('stop_reason') == 'user_stopped':
        if result.get('path_count') == 0:
            return give('honor_stop',
                        'path_count 为 0 且 stop_reason 为 user_stopped：搜索被停下，不是搜完了，也不是反应不存在。只报告已保存的进度。',
                        'path_count 0 with stop_reason user_stopped is a stopped search, not an exhausted one, and not evidence that no reaction exists. Stay stopped and report only saved progress.')
        return give('honor_stop', '保持停止；只报告已保存的进度，不把未回放候选当结果。',
                    'Stay stopped and report only saved progress. Do not present unreplayed candidates as results.')
    if status == 'deferred':
        if reason == 'awaiting_user_clarification':
            return wait()
        if reason == 'task_reference_not_observed':
            return give('observe_task_receipt', '先读任务回执并核对当前任务摘要；不得沿用旧摘要。',
                        'Read the build receipt first and use its current task digest, never the old digest.',
                        required=('current_task_digest',))
        if reason == 'chemical_step_not_accepted':
            return give('prepare_or_correct_step', '根据已收到的续链选项或具体改键修正验证；没有通过的化学步骤，不启动搜索。',
                        'Use the returned continuation option or fix the concrete edits. Do not search without an accepted chemical step.',
                        'verify_step')
        if reason == 'gap_not_local':
            return give('specify_local_gap', '若确实接不上，只补到明确的近中间体，深度 1–2；否则继续验下一步。',
                        'If this specific segment is unresolved, give a concrete nearby intermediate and depth 1–2; otherwise verify the next step.')
        if reason == 'global_search_not_automatic':
            return give('keep_local_or_report_gap', '从当前混合物继续逐步核对；局部无解就说明缺口，不自动重跑全局。',
                        'Continue verification from the current mixture, or report the local gap. Do not restart a global search automatically.',
                        'verify_step')
        if reason == 'resume_not_requested':
            return give('wait_for_explicit_resume', '保持当前状态，只有用户明确要求恢复才续搜。',
                        'Keep the current state. Resume only after the user explicitly asks.')
        if reason in ('candidate_route_not_checked', 'verified_prefix_available', 'confirmed_canvas_edit_not_requested'):
            if reason == 'confirmed_canvas_edit_not_requested':
                return give('use_confirmed_canvas', '不重画。要研究反应时，用 define_structure 记录研究结构，再用 check_steps 核验。只有用户明确要求才改图。',
                            'Do not redraw. To study a reaction, record the research structure with define_structure, then check steps with check_steps. Edit the canvas only when explicitly requested.',
                            'define_structure')
            return give('verify_concrete_step', '能提出具体改键就先核对这一步；不要凭空重搜或跨段补缺。',
                        'Verify the concrete next bond changes first; do not restart or skip ahead.',
                        'verify_step', ('candidate_bond_changes',))
        return give('resolve_prerequisite', '先满足回执指出的前置条件；不要重复同一调用。',
                    'Resolve the reported prerequisite before issuing another call.')
    if result.get('error'):
        code = result.get('error_code')
        error = str(result['error'])
        if code in ('budget_requires_user', 'authorization_required') or any(
                part in error for part in ('Waiting for the user answer', 'Quote the actual user', 'explicitly requested or approved', 'approve this depth')):
            return wait()
        if code in ('invalid_arguments', 'validation_error') or result.get('error_detail'):
            return give('correct_reported_fields', '仅按回执指出的字段和实际结构修正。条件没写明时选定合理读法，写入 assumptions 后继续；只有互相矛盾或无法实现时才询问。不要原样重试。',
                        'Correct only the reported fields from actual chemistry. If a condition is unstated, record a plausible assumption and continue; ask only when the request is contradictory or impossible. Do not retry unchanged.',
                        required=('corrected_arguments',))
        if 'task_digest' in error:
            return give('observe_task_receipt', '读取当前任务回执中的摘要，勿沿用旧值。',
                        'Read the current task digest from the build receipt, not an older digest.',
                        required=('current_task_digest',))
        if error.startswith(('Build a task before', 'Build a validated task')):
            return give('define_structure', '先用 define_structure 记录研究结构，再核验步骤。', 'Record the research structure with define_structure, then check the steps.',
                        'define_structure')
        if 'No saved search checkpoint' in error:
            return give('report_missing_checkpoint', '没有检查点，不能声称已续搜，也不从头自动重跑。',
                        'No checkpoint is available. Do not claim continuation or restart automatically.')
        return give('report_or_correct_tool_error', '说明调用未完成；只在回执已指出可修复输入时修正，不把故障当反应拒绝。',
                    'The call did not complete. Correct inputs only when the receipt identifies a fixable input issue; a tool error is not a chemical rejection.')

    if tool == 'verify_step' and 'pool' in result:
        if status == 'waiting_for_rearrangement_decision':
            return give('decide_rearrangement',
                        waiting_step_guidance(visible, 'zh'),
                        waiting_step_guidance(visible, 'en'),
                        'decide_rearrangement', ('before', 'after', 'replaced', 'n'))
        if status == 'accepted':
            return give('use_accepted_state', ACCEPTED_ZH, ACCEPTED_EN,
                        'verify_step', ('pool', 'n', 'replaced', 'verified_change'))
        if result.get('rearrangement_decision'):
            return give('revise_rearrangement', REARRANGEMENT_REJECTED_ZH, REARRANGEMENT_REJECTED_EN,
                        'decide_rearrangement', ('problems', 'pool', 'n'))
        if result.get('reason_code') == 'needs_expand_chain' or result.get('under_current_expansion_of_the_chain'):
            return give('revise_step_n_unchanged',
                        '这一步未通过。n 不变，物料池不变。problems 列出了全部原因。若需要在开口的 * 上把当前链再接一段，调用 expand_chain。那不是化学反应，n 不变。',
                        'This step did not pass. n is unchanged and the pool is unchanged. problems lists every reason. If more of the current chain is needed at an open *, call expand_chain. That is not a chemical step, and n does not change.',
                        'verify_step', ('problems', 'pool', 'n', 'under_current_expansion_of_the_chain'))
        if result.get('reason_code') == 'step_ambiguous':
            return give('revise_step_n_unchanged',
                        '这些改键对应不止一种已验证的变化。n 不变，物料池不变。把这一步之后的结构写出来，只用当前原子编号，让其中只有一种对得上。离开碳的氢写在它落到的那个原子上，写成不带编号的 [H]，不要给它编造编号。不要选用 event_id。',
                        'These bond changes match more than one verified change. n is unchanged and the pool is unchanged. Write the structures after this step, with the current atom numbers, so only one change matches. A hydrogen that left a carbon is an H atom on the atom it moved to; write that H as [H] with no number. Do not invent its number. Do not choose an event_id.',
                        'verify_step', ('problems', 'pool', 'n'))
        return give('revise_step_n_unchanged',
                    '这一步未通过。n 不变，物料池不变。problems 列出了全部原因。按这些原因修正这一步，然后回到判断目标是否合理。不要把拒绝当成任务失败或任务完成。不要请工具列出合法事件。',
                    'This step did not pass. n is unchanged and the pool is unchanged. problems lists every reason. Revise this step from those reasons, then return to judging whether the goal is reasonable. Do not treat the rejection as the task having failed or as the task being complete. Do not ask the tools to list legal events.',
                    'verify_step', ('problems', 'pool', 'n'))
    if tool == 'verify_step':
        if result.get('status') == 'truncated' or result.get('reason_code') == 'replay_time_bound':
            return give('retry_after_time_bound', '恢复已验证前缀时用完了时间预算。这不是化学拒绝。同一会话里已核对过的前缀会被复用，可以重试这一步。',
                        'The time budget ran out while restoring the verified prefix. This is not a chemical rejection. Retry the same step; the prefix already checked in this session is reused.')
        reason_code = result.get('reason_code')
        if reason_code in ('invalid_mapped_edits', 'mapped_state_mismatch'):
            return give('correct_mapped_input', '按实际当前图核对原子编号和反应前键级；此回执不表示化学规则拒绝了这一步。',
                        'Check the atom maps and before bond orders against the current graph. This receipt is not a chemical rule rejection.',
                        'verify_step', ('mapped_edit_issues',))
        if reason_code == 'invalid_product_smiles':
            return give('correct_product_notation', '修正回执指出无法解析的产物结构，不凭空改为别的物种。',
                        'Correct the product notation at the reported positions; do not substitute a different species.',
                        'verify_step', ('invalid_product_indices',))
        if reason_code == 'submitted_products_inventory_mismatch':
            return give('check_product_against_inventory', '检查产物是否写错或是否确实缺少已明确的初始物种；不要凭空补库存。',
                        'Check for a miswritten product or a genuinely specified missing initial species; do not invent inventory.',
                        required=('element_inventory',))
        if reason_code == 'matching_bond_edits_excluded_by_options':
            return give('review_matching_event_options', '实际枚举有同样的改键，但提交的反应族或条件把它排除了。核对差异；只修正误填字段，不放宽用户条件。',
                        'The same edits were enumerated but excluded by the submitted family or options. Inspect the differences, correcting only mis-entered fields without relaxing the user’s conditions.',
                        required=('matching_edit_conflicts',))
        if reason_code == 'matching_bond_edits_different_products':
            return give('check_matching_event_products', '引擎有同一组改键，但提交的产物不匹配。核对映射和组分，再判断能否修正。',
                        'The engine enumerated the same edits, but the submitted products do not match. Check the mapped structures and components before correcting the proposal.',
                        required=('matching_edit_conflicts',))
        if reason_code == 'returned_event_does_not_match':
            return give('use_current_event_or_proposal', '旧或不匹配的事件编号不能在当前状态使用。用当前回执选事件，或提交具体改键。',
                        'A stale or mismatched event ID cannot be used in this state. Use a current returned event or submit concrete bond changes.',
                        'verify_step')
        if reason_code == 'window_insufficient':
            return give('report_atoms_outside_window',
                        '窗口还没包含这一步需要的原子。missing_atom_maps 列出窗口外的所需原子编号。continuation_options 列出每个 event_id 以及它物化的原子编号。该步骤尚未核验。',
                        'The window does not yet hold the atoms this step needs. missing_atom_maps lists the required atom maps outside the window. continuation_options lists each event_id and the atom maps that event materializes. The edit is not verified.',
                        'verify_step', ('continuation_options', 'missing_atom_maps'))
        if reason_code == 'window_too_small':
            return give('report_window_too_small',
                        '当前窗口装不下这一步。这不是缺规则。该步骤尚未核验。detail 列出窗口外的内容。chemical_step 为 false 且结构前后相同的窗口激活不是化学步骤。',
                        'The current window cannot host this step. This is not a missing rule. The edit is not verified. detail lists what is outside the window. A window activation with chemical_step false and the same structure before and after is not a chemical step.',
                        'verify_step', ('detail',))
        if reason_code == 'state_policy':
            return give('report_dropped_event',
                        '这些改键曾被生成，随后被状态或合法性检查去掉。reason 是该检查的原文。',
                        'These edits were generated and then dropped by a state or legality check. reason is that check’s error.',
                        required=('reason', 'deferred_candidates'))
        if reason_code == 'no_matching_rule':
            return give('report_no_matching_rule',
                        '所需原子都已物化，内置规则没有匹配这一步。这时才可以说规则没覆盖。不要再当成窗口不够。',
                        'Every required atom is materialized and no built-in rule matches. Only now is a missing rule the finding. Do not treat this as a short window.',
                        'verify_step')
        if status == 'accepted':
            return give('use_accepted_state', ACCEPTED_ZH, ACCEPTED_EN,
                        'verify_step', ('pool', 'n', 'replaced', 'verified_change'))
        if result.get('reason_code') == 'step_ambiguous':
            return give('revise_step_n_unchanged',
                        '这些改键对应不止一种已验证的变化。n 不变，物料池不变。把这一步之后的结构写出来，只用当前原子编号，让其中只有一种对得上。离开碳的氢写在它落到的那个原子上，写成不带编号的 [H]，不要给它编造编号。不要选用 event_id。',
                        'These bond changes match more than one verified change. n is unchanged and the pool is unchanged. Write the structures after this step, with the current atom numbers, so only one change matches. A hydrogen that left a carbon is an H atom on the atom it moved to; write that H as [H] with no number. Do not invent its number. Do not choose an event_id.',
                        'verify_step', ('problems', 'pool', 'n'))
        if status != 'accepted':
            return give('revise_step_n_unchanged',
                        '这一步未通过。n 不变，物料池不变。problems 列出了全部原因。按这些原因修正这一步，然后回到判断目标是否合理。不要把拒绝当成任务失败或任务完成。不要请工具列出合法事件。',
                        'This step did not pass. n is unchanged and the pool is unchanged. problems lists every reason. Revise this step from those reasons, then return to judging whether the goal is reasonable. Do not treat the rejection as the task having failed or as the task being complete. Do not ask the tools to list legal events.',
                        'verify_step', ('problems', 'pool', 'n'))
    if tool in ('search_gap', 'search_paths', 'continue_search', 'build_search_task', 'confirm_task'):
        return give('no_task_or_search_tool',
                    '没有建立任务、设定目标或按目标搜索的工具。不要把产物写入任何工具。按主循环探索第 n 步，交给工具层验证。',
                    'There is no tool that builds a task, sets a target, or searches toward a target. Do not write a product into any tool. Explore step n in the main loop and have the tool layer verify it.')
    if status in ('rejected', 'invalid') or result.get('validated') is False or result.get('verified') is False:
        return give('report_rejected_input', '说明回执中的具体不匹配；只用已确认的信息修正，不自行补物料或放宽约束。',
                    'Report the actual mismatch. Use confirmed information to correct it; do not add material or relax constraints on your own.')
    if tool == 'build_search_task' and result.get('validated'):
        return give('use_prepared_task', '任务已准备、尚未搜索。有研究请求时依据实际起始混合物核对第一步；只要求准备就停在这里。',
                    'The task is prepared, not searched. If research was requested, check a first step using the actual initial mixture; stop if only preparation was requested.',
                    'verify_step', ('initial_state', 'task_digest'))
    if tool in DRAW_EDIT:
        if result.get('completion_required'):
            return give('resolve_only_missing_connectivity', '画布已有草稿；只处理回执列出的连接缺项。连接可确定才补，确实未知才问。',
                        'A draft is displayed. Address only the listed connectivity gaps: resolve known connections, and ask if the chemistry is genuinely unknown.',
                        required=('completion_required',))
        return give('use_visible_drawn_structure', '画布已更新；仅绘图就结束，不再重画或自动搜索。',
                    'The canvas was updated. For a drawing-only request, stop; do not redraw or search automatically.')
    if tool in ('define_material', 'define_explicit_context'):
        return give('use_actual_material', '核对回传的实际结构。名称不是结构。',
                    'Check the actual returned structure. A name is not the structure.')
    if tool == 'use_drawn_structure' and result.get('after_save') in ('prepare', 'proceed'):
        return give('define_structure', '画布只用于交流结构。要研究反应时，用 define_structure 记录研究结构。',
                    'The canvas is only for communicating a structure. To study a reaction, record the research structure with define_structure.',
                    'define_structure')
    if tool == 'web_search' and status == 'results':
        return give('read_public_source', '检索结果仅作入口；读到可靠来源正文后再引用其中的事实。',
                    'Search results are leads only; read a reliable source before citing its claims.',
                    'read_source', ('results',))
    if tool == 'read_source' and status == 'extracted':
        if result.get('focus_status') == 'not_located' or not result.get('excerpt'):
            return give('report_source_gap', '正文未定位到要求的内容；不能把文章主题或图链接当证据。',
                        'The requested content was not located. A paper topic or an image link is not evidence.')
        return give('cite_extracted_text_only', '只引用已读到的正文；不要声称已查看图或补充数据。',
                    'Cite only the extracted text; do not claim figures or supplemental data were inspected.', required=('excerpt',))
    if tool in ('web_search', 'read_source'):
        return give('report_public_source_limit', '说明本次查找的实际限制；若有独立可信公开来源再用它，不绕过访问障碍。',
                    'State the actual retrieval limitation; use a different credible public source if available, without bypassing access barriers.')
    if tool == 'inspect_tool_receipt':
        return give('report_recorded_tool_facts', '区分实际调用回执与事后解释；没有记录就明确说明。',
                    'Separate recorded tool facts from retrospective interpretation, and say when no receipt exists.')
    if tool == 'inspect_paths' and replay not in ('passed', None):
        return replay_needed()
    if tool in ('confirm_material', 'confirm_task', 'use_drawn_structure', 'review_paths'):
        return give('report_saved_action', '说明实际确认或保存了什么；不因确认就自动执行后续工具。',
                    'Report what was confirmed or saved. Confirmation alone does not start another tool.')
    return give('use_returned_evidence', '按当前请求使用回执里的事实；无后续需求就直接答复。',
                'Use the returned evidence for the current request; answer directly when nothing further is needed.')
