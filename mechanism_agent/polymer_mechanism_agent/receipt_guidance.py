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
    'verify_step': ('event', 'state', 'reaction_view', 'steps', 'target_reached', 'recorded_path', 'verification',
                    'matching_legal_events', 'matching_event_count', 'nearby_legal_events', 'reason',
                    'target_structure', 'element_inventory', 'continuation_options', 'continuation_required', 'continuation_reason',
                    'bond_edit_feedback', 'mapped_edit_issues', 'matching_edit_conflicts', 'matching_edit_count', 'window_failures',
                    'invalid_product_indices', 'reason_code', 'message', 'detail', 'rule_skips', 'step_kind', 'chemical_step', 'available_oxygen_supply'),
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
    'catalog': ('materials', 'capabilities'),
    'inspect_tool_receipt': ('receipts',),
    'web_search': ('results', 'status'),
    'read_source': ('excerpt', 'focus_status', 'source_url', 'evidence_level', 'figures_inspected', 'candidate_image_links'),
}
FACTS['continue_search'] = FACTS['search_paths']
FACTS['resolve_drawn_structure'] = FACTS['propose_drawing_edit']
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
                    '这张图不是机理答案。用户没有明确说不用工具或不经过引擎。请定义材料或上下文，建立搜索任务，核验步骤，并调用 submit_mechanism。不要停在示意上，也不要因为只有一步就改作知识问答。',
                    'This drawing is not the mechanism answer. The user did not explicitly say to skip tools or the engine. Define the material or context, build the search task, verify the steps, and call submit_mechanism. Do not stop on an illustration, and do not reclassify a single step as a knowledge question.')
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
                return give('use_confirmed_canvas', '不重画。研究已确认画布时用 CURRENT 建任务；只有用户明确要求才改图。',
                            'Do not redraw. Use CURRENT to prepare a study of the confirmed canvas; edit only when explicitly requested.',
                            'build_search_task')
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
            return give('prepare_task', '先建立用户要求的任务并核对回执。', 'Prepare the requested task and check its receipt.',
                        'build_search_task')
        if 'No saved search checkpoint' in error:
            return give('report_missing_checkpoint', '没有检查点，不能声称已续搜，也不从头自动重跑。',
                        'No checkpoint is available. Do not claim continuation or restart automatically.')
        return give('report_or_correct_tool_error', '说明调用未完成；只在回执已指出可修复输入时修正，不把故障当反应拒绝。',
                    'The call did not complete. Correct inputs only when the receipt identifies a fixable input issue; a tool error is not a chemical rejection.')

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
            return give('extend_main_chain_window',
                        '窗口还没包含这一步需要的原子。这不是缺规则。优先选 continuation_options 里 adds 为 main_chain 的 event_id，不带改键再调 verify_step；或带 auto_materialize 再核验。不要调用 propose_added_rule，也不要给出未经核验的候选。',
                        'The window does not yet hold the atoms this step needs. This is not a missing rule. Prefer the continuation_options entry whose adds field is main_chain, call verify_step with that event_id and no bond edits, or retry with auto_materialize. Do not call propose_added_rule and do not give an unverified candidate.',
                        'verify_step', ('continuation_options', 'missing_atom_maps'))
        if reason_code == 'window_too_small':
            return give('extend_window_before_concluding',
                        '当前窗口还装不下这一步。这不是缺规则，也不是未经核验的候选。按回执补窗口或改步骤。chemical_step 为 false 且结构前后相同的窗口激活不是必须的前置步骤。',
                        'The current window cannot host this step yet. This is not a missing rule and not an unverified candidate. Extend the window or correct the step. A window activation with chemical_step false and the same structure before and after is not a required prerequisite.',
                        'verify_step', ('detail',))
        if reason_code == 'no_matching_rule':
            return give('report_no_matching_rule',
                        '所需原子都已物化，内置规则没有匹配这一步。这时才可以说规则没覆盖。不要再当成窗口不够。',
                        'Every required atom is materialized and no built-in rule matches. Only now is a missing rule the finding. Do not treat this as a short window.',
                        'verify_step')
        if result.get('continuation_required') and result.get('continuation_options') and status != 'accepted':
            if result.get('continuation_reason') == 'exact_edit_needs_window_support':
                return give('use_explicit_continuation', '链中部的这组改键要先展开回执里的真实续链（continuation_required，引擎族 polymer.materialize_real_continuation）。优先选 adds 为 main_chain 的选项，side_group 只物化侧基。若继续这条路线，只用返回的 event_id 再调 verify_step，不附加改键；再用新映射复核原步骤。当前化学步骤还未验证。这不是缺规则。',
                            'This mid-chain edit is rejected with continuation_required until the real continuation is materialized (engine family polymer.materialize_real_continuation). Prefer the option whose adds field is main_chain; side_group only materializes a side group. If pursuing this route, call verify_step with the returned event_id and no bond edits, then recheck the original step on the new mapped state. The chemical step is not yet verified. This is not a missing rule.',
                            'verify_step', ('continuation_options',))
            return give('use_explicit_continuation', '链中部改键要先物质化真实续链。只从回执的 continuation_options 里选一个 event_id，不带改键调用 verify_step；未选前不要将反应记为已通过。',
                        'A mid-chain edit needs the real continuation materialized first. Call verify_step with one event_id from continuation_options and no bond edits. Do not count the reaction as accepted yet.',
                        'verify_step', ('continuation_options',))
        if result.get('continuation_required') and status != 'accepted':
            return give('report_missing_continuation', '当前缺少此位点的接续信息。只在确实缺用户定义的连接时提问，不凭空延长链。',
                        'The site lacks continuation information. Ask only if user-defined connectivity is genuinely missing; do not invent a chain extension.',
                        required=('continuation_required',))
        if status == 'ambiguous':
            return give('disambiguate_event', '有多条匹配；选回执中的确切位点或 event_id。未选择前不推进状态。',
                        'More than one event matched. Select an exact mapped site or returned event_id; do not advance before resolving it.',
                        'verify_step', ('matching_legal_events',))
        if status == 'rejected' and result.get('bond_edit_feedback'):
            return bundle(action('correct_reported_bond_edits', '按差异回执核对具体改键；只有实际匹配才提交修正方案。',
                                 'Check the exact bond-edit differences. Submit a correction only when it really matches the requested step.',
                                 'verify_step', ('bond_edit_feedback',)),
                          action('report_no_supported_step', '没有适用事件就说明，不能说通过。',
                                 'If none fits, report the unsupported step; do not claim acceptance.'))
        if status == 'rejected' and result.get('nearby_legal_events'):
            return bundle(action('compare_candidate_events', '比较实际改键、同位素、氢和产物，只有符合意图的事件才重提。',
                                 'Compare the actual bond changes, isotopes, hydrogens and products. Re-propose only a matching event.',
                                 'verify_step', ('nearby_legal_events',)),
                          action('report_no_supported_step', '没有适用事件就明确说明，不把邻近事件当通过。',
                                 'If none fits, report the unsupported step; do not treat nearby events as accepted.'))
        if status == 'accepted':
            if result.get('step_kind') == 'supply':
                return give('use_supplied_oxygen', '已补入新鲜氧气。用新状态的实际编号核对反应；补氧不计作反应。', 'Fresh oxygen was supplied. Use the mapped state for chemistry; supply is not a reaction.', 'verify_step', ('state',))
            if result.get('step_kind') in ('representation', 'context_expansion', 'continuation'):
                return give('use_expanded_representation', '接续展开只更新结构表示，不是化学反应。根据新映射核对下一步。',
                            'Continuation expansion changes the representation, not the chemistry. Verify the next reaction using the new mapping.',
                            'verify_step', ('state',))
            if result.get('step_kind') == 'electronic' and result.get('chemical_step') is False:
                return give('use_electronic_state', '使用已确认的电子态，但不把这次更新记为化学改键。',
                            'Use the accepted electronic state without recording the update as a chemical bond change.',
                            'verify_step', ('state',))
            if result.get('target_reached'):
                return review() if result.get('recorded_path') and replay == 'passed' else replay_needed()
            return give('use_accepted_state', '用回执的完整更新混合物提下一步，保留已生成的共存物种。',
                        'Propose the next step from the full accepted mixture, including generated species still present.',
                        'verify_step', ('state',))
    if tool == 'search_gap':
        if status in ('partial', 'unreplayed') or result.get('unreplayed') or result.get('unapplied_families'):
            return give('report_partial_gap_replay', '只使用实际重放的步骤；未重放段不是已验证路径。',
                        'Use only the steps actually replayed. The remaining segment is not verified.',
                        required=tuple(k for k in ('applied_steps', 'state', 'unreplayed', 'unapplied_families') if k in visible))
    if tool == 'search_gap' and status == 'hit':
        if result.get('target_reached'):
            return review() if result.get('recorded_path') and replay == 'passed' else replay_needed()
        if result.get('applied_steps'):
            return give('use_replayed_intermediate', '从实际重放的中间状态继续；中间体命中不代表最终产物命中。',
                        'Continue from the replayed intermediate; an intermediate hit is not a final-product hit.',
                        'verify_step', ('applied_steps',))
        return replay_needed()
    if status in ('no_hit', 'no_results') and tool not in ('web_search', 'read_source'):
        return no_hit()
    if tool in SEARCH:
        if result.get('mode') == 'network':
            return give('report_network', '按回执解释网络范围和事件，不把网络展开当作命中目标的路径。',
                        'Report the network scope and events; a network expansion is not a path to a target.')
        if result.get('path_count') == 0:
            return no_hit()
        if result.get('path_count') or result.get('candidates'):
            return review() if replay == 'passed' else replay_needed()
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
        return give('use_actual_material', '核对回传的实际结构；只在用户要求研究时用该结构建任务。',
                    'Check the actual returned structure and use it for task preparation only if research was requested.')
    if tool == 'use_drawn_structure' and result.get('after_save') in ('prepare', 'proceed'):
        return give('prepare_from_saved_drawing', '若需新任务，使用已保存的 CURRENT；仅准备时不要搜索。',
                    'Use the saved CURRENT drawing if a new task is needed; do not search on a prepare-only request.',
                    'build_search_task')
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
