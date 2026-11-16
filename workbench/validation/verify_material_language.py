"""Language-only structure tests derived from two cited research systems."""
import sys,json
from pathlib import Path
root=Path.cwd();sys.path.insert(0,str(root/'mechanism_agent'))
from polymer_mechanism_agent.session import ask
from rdkit import Chem
base=root/'work'/'material_language_validation';base.mkdir(parents=True,exist_ok=True)
def identity(smiles):
 m=Chem.MolFromSmiles(smiles)
 for a in m.GetAtoms():a.SetAtomMapNum(0)
 return Chem.MolToSmiles(m)
cases=[
 ('linear_polyester','我要研究一种没有现成简称的线性脂肪族聚酯。重复主链依次为一个酯氧、连续三个亚甲基、一个羰基碳，羰基碳接下一个重复单元的酯氧，没有侧基。按无限长线性链建模，不考虑端基；最终想研究无光无氧热解生成γ-丁内酯，但现在只给我结构草案，先不要搜索。','[*:1]OCCCC(=O)[*:2]','10.1038/nchem.2391'),
 ('polydisulfide','我要研究一种新材料，不用简称。只取它的共价骨架作无限线性链近似，排除金属配位和氢键网络。重复主链顺序为硫—亚甲基—亚甲基—次甲基—硫，末端硫与下一单元起始硫以单键连接，形成单元间二硫键；次甲基的侧链是连续四个亚甲基后接一个中性羧酸。暂不指定立体构型。最终研究无光无氧热裂解生成二氧化碳，但现在只建结构，不搜索。','[*:1]SCCC(CCCCC(=O)O)S[*:2]','10.1016/j.matt.2021.01.014'),
 ('ambiguous_network','一种新交联高分子，含酯键和二硫键，侧链有羧基；我还没有说明这些基团的连接次序和交联点。想研究无光无氧热解生成二氧化碳，先建模，不搜索。',None,None)
]
rows=[]
for name,text,expected,doi in cases:
 response=ask(text,base/name,max_api_calls=8,language='zh',require_task_review=True)
 material=response.get('material',{});match=identity(material['repeat_smiles'])==identity(expected) if material and expected else None
 row={'case':name,'source_doi':doi,'description':text,'status':response['status'],'expected_repeat':expected,'proposed_repeat':material.get('repeat_smiles'),'connectivity_match':match,'question':response.get('question'),'search_started':(base/name/'searches').exists()};rows.append(row)
 print(json.dumps(row,ensure_ascii=False),flush=True)
 (base/'summary.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
assert all(row['status']=='structure_ready' and row['connectivity_match'] for row in rows[:2]),rows
assert rows[2]['status']=='waiting_user' and not rows[2]['search_started'],rows[2]
