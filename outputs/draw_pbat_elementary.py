"""Draw new state-aware PBAT route results as a black-on-white phone figure."""
import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw
from draw_pbat_mobile import (B, WIDTH, MARGIN, blocks, font, formula, gap,
                              reaction, text, FAMILIES, ORIGIN, RISK)
from report_pbat_elementary import EVENT_LABEL, O2_LABEL, OPERATION_LABEL, oxygen_balance_text, EXTRA_FLAG_LABEL

FAMILIES = {**FAMILIES,
            'fragment correlation release': '相关片段分离',
            'product electronic relaxation': '产物电子弛豫',
            'conditional internal conversion': '条件性内转换',
            'conditional intersystem crossing': '条件性系间窜越',
            'conditional triplet energy transfer': '条件性三重态能量转移',
            'excited peroxide O-O cleavage': '激发过氧键断裂',
            'peroxide electronic excitation': '过氧键吸光激发',
            'excited carbonyl alpha cleavage': '激发羰基 α 断裂',
            'QOOH cyclic ether / OH concerted': '过氧自由基协同成环',
            'Korcek gamma-ketohydroperoxide cyclization': '过氧化物协同成环',
            'Korcek cyclic peroxide concerted fragmentation': '环过氧化物协同裂解'}


def draw_text(draw, xy, value, size):
    """Use the math-capable fallback font for electronic-term superscripts."""
    x, y = xy
    for ch in value:
        f = font(size, ch in '₂₃ₗᵣᵢⱼΔβΣ⁻⁺¹³')
        draw.text((x, y + size), ch, font=f, fill='black', anchor='ls')
        x += draw.textlength(ch, font=f)


def energy_value(value):
    return '待定' if value is None else f'{value:+.0f}'


def oxygen_description(labels):
    names = [O2_LABEL.get(s['oxygen_term'], 'O₂(电子态待定)')
             for s in labels if s.get('oxygen_term')]
    for state in labels:
        names += ['O₂(相关片段，电子态待定)'] * state.get('oxygen_in_ensemble', 0)
    return '，'.join(names) if names else '无独立 O₂'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--input', type=Path, default=B / 'pbat_elementary_region_paths.json')
    ap.add_argument('--out', type=Path, default=B / 'pbat_elementary_mobile.png')
    args = ap.parse_args()
    data = json.loads(args.input.read_text(encoding='utf-8'))
    text('PBAT 光氧老化', 64, 8)
    text('逐步候选 CO₂ 路径', 53, 22)
    text('模型区段 AA / AT / TT；不预设必经中间体。', 33, 14)
    text('A 表示己二酸片段，T 表示对苯二甲酸片段，中间为丁二醇桥。', 32, 14)
    text('A 为活动区；F 为保留原连接的冻结部分，p 是真实边界键；需要时活动区扩大。', 32, 10)
    formula(r'F_i^{(p_j)}{-}A{-}F_k^{(p_l)}')
    text('图来自受保护封端的有限模型，碰到边界的候选需扩展真实链段后核查。', 32, 14)
    text('吸光、电子态转换、转移及断键分别记录。只有吸光事件增加光子次数。', 32, 14)
    text('同一连通物种最多两个未成对电子。羰基 α 断裂时可在同一事件内恢复 C=O 图示。', 32, 14)
    text('化学反应后的产物不继承原吸光节点的激发资格；产物电子态另行记录。', 32, 14)
    text('O₂ 的 X³Σg⁻、a¹Δg、b¹Σg⁺ 及未知态分别标注；图中 O=O 是结构示意。', 32, 14)
    text('本轮可条件性生成 a 态；b 态仅定义，未搜索其生成分支。', 32, 14)
    text('形式 ΔH 是平均键能差；态修正包括已知偏置，未知即标待定。两者都不是势垒。', 32, 14)
    text('吸光的键能差不是光子能量或波长；本次没有运行 DFT。', 32, 14)
    text('吸光次数是所列序列经回环和无关分子旁支裁剪后的次数，不代表已证明全局最少。', 32, 15)
    text('按整分子裁剪可能保留远端变化；路径使用 O₂ 不等于 O₂ 直接形成该 CO₂。', 32, 15)
    if not data['routes']:
        text('本轮搜索未得到可回放显示的路径；不代表这些反应不可能。', 34, 20)
    previous_section = None
    for i, route in enumerate(data['routes'], 1):
        section = '暗反应路径' if route['photons'] == 0 else '吸光路径'
        if section != previous_section:
            gap(20)
            blocks.append(('rule', None, None))
            gap(20)
            text(section, 48, 10)
            previous_section = section
        gap(20)
        blocks.append(('rule', None, None))
        gap(22)
        text(f"{i}. {route['name']}", 42, 12)
        text(f"本路径吸光 {route['photons']} 次；{oxygen_balance_text(route['O2_net_consumed'])}。", 32, 12)
        origins = '，'.join(ORIGIN.get(o['C_role'], o['C_role']) + '，映射号 ' + str(o['C_map'])
                           for o in route['CO2_origins'])
        text('CO₂ 碳来源：' + origins, 30, 12)
        end = route['endpoint_energy']
        text('端态形式 ΔH ' + energy_value(end.get('dH_bond_kJ_mol'))
             + '；态修正 ' + energy_value(end.get('dH_state_aware_kJ_mol')) + ' kJ/mol。', 30, 10)
        for risk in route['risks']:
            text('注意：' + EXTRA_FLAG_LABEL.get(risk, RISK.get(risk, risk)), 29, 8)
        if route['protected_boundary_pending']:
            text('接近受保护封端，须扩展真实聚合链后验证。', 29, 10)
        for step in route['steps']:
            kind = step.get('event_kind') or ('photon_absorption' if step['photons'] else 'chemical_reaction')
            label = EVENT_LABEL.get(kind, kind)
            family = FAMILIES.get(step['family'], step['family'])
            heading=label if label==family else label+' · '+family
            text(f"第 {step['step']} 步 · {heading}", 33, 8)
            if step.get('event_operations'):
                text('本事件内：' + '、'.join(OPERATION_LABEL.get(op, op) for op in step['event_operations']), 27, 8)
            if step.get('source_excitation_consumed'):
                text('原吸光节点的激发资格不传给产物。', 27, 7)
            if step['expanded']['added_atoms']:
                text('活动区扩大，边界连接口随之更新。', 28, 7)
            if step['expanded']['protected_boundary_pending']:
                text('接近受保护边界，待扩窗。', 28, 7)
            before = oxygen_description(step['before_states'])
            after = oxygen_description(step['after_states'])
            if before != '无独立 O₂' or after != '无独立 O₂':
                text('O₂ 电态：' + before + ' → ' + after, 27, 8)
            reaction(step)
            en = step['energy']
            text('吸光 ' + str(step['photons']) + ' 次；形式 ΔH '
                 + energy_value(en.get('dH_bond_kJ_mol')) + '；态修正 '
                 + energy_value(en.get('dH_state_aware_kJ_mol')) + ' kJ/mol。', 30, 22)
            if step['photons']:
                text('吸收波段和光子能量：待定。', 28, 12)
    gap(12)
    blocks.append(('rule', None, None))
    gap(20)
    text('读图说明', 39, 12)
    text('[E] 表示显式记录的激发或待定电子态；态能缺失时不得按 0 计算。', 30, 12)
    text('尖括号 pair 表示相关片段整体；分离后电子态仍可待定，如有弛豫则另记。笼逃逸动力学待定。', 30, 12)
    text('同一编号的 e 标记同一环闭合键；∥ 表示片段通过冻结部分相连。', 30, 12)
    text('模型仅提供可能路径，自旋面、极小值、几何与势垒需要后续验证。', 30, 16)
    if data['deferred']:
        text(f"有 {len(data['deferred'])} 条候选暂未完成长链回放，详情见配套数据。", 30, 16)
    height = 110 + sum(value if kind == 'gap' else size + 16 if kind == 'text'
                       else value.height + 6 if kind == 'math' else 2 for kind, value, size in blocks)
    image = Image.new('RGB', (WIDTH, height), 'white')
    draw = ImageDraw.Draw(image)
    y = 55
    for kind, value, size in blocks:
        if kind == 'gap':
            y += value
        elif kind == 'text':
            draw_text(draw, (MARGIN, y), value, size)
            y += size + 16
        elif kind == 'math':
            image.paste(value, ((WIDTH - value.width) // 2, y))
            y += value.height + 6
        else:
            draw.line((MARGIN, y, WIDTH - MARGIN, y), fill='black', width=2)
            y += 2
    assert y < height
    image.save(args.out, optimize=True)
    prefix = args.out.with_suffix('')
    image.crop((0, 0, WIDTH, min(height, 2600))).save(str(prefix) + '_preview.png')
    metadata = {'size': image.size, 'source_sha256': hashlib.sha256(args.input.read_bytes()).hexdigest(),
                'routes_drawn': len(data['routes']),
                'steps_drawn': sum(len(r['steps']) for r in data['routes']),
                'deferred_count': len(data['deferred'])}
    Path(str(prefix) + '_layout.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding='utf-8')
    print('SAVED', args.out, image.size, flush=True)


if __name__ == '__main__':
    main()
