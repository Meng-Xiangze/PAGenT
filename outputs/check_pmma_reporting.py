"""Small synthetic replay cases for PMMA report subsequence reduction."""
from pmma_models import build_model
from elementary_event_network import ElementaryBondNetwork
from normalize_pbat_elementary import replay_stateful
from report_pmma_mma import (reduced_subsequence,replay_subsequence,
                             oxygen_events,oxygen_state_names,product_provenance,mma_token,
                             normalize,source_chain_ports,select)


def event(reactants,products,family='test',kind='chemical',photons=0):
    return {'reactant_tokens':reactants,'product_tokens':products,
            'family':family,'event_kind':kind,'photons':photons}


def main():
    # The tokens are deliberately synthetic; these tests check replay only,
    # not the chemical validity of methane/ethene transformations.
    polymer='G|CC';photo='E|synthetic';product='G|C=C';altered='G|[CH2]C'
    ox='O|synthetic_X';oa='O|synthetic_a'
    states={photo:{'graph':'CC','kind':'synthetic'},
            ox:{'graph':'[O:1001]=[O:1002]','kind':'oxygen','term':'X3Sigma_g-'},
            oa:{'graph':'[O:1001]=[O:1002]','kind':'oxygen','term':'a1Delta_g'}}
    assert oxygen_state_names([ox,oa],states)==['³O₂(X³Σg⁻)','¹O₂(a¹Δg)']
    absorption=event([polymer],[photo],'absorption','photon_absorption',1)
    transfer=event([photo,ox],[polymer,oa],'energy transfer','energy_transfer')
    thermal=event([polymer],[product])
    start=[polymer,ox];steps=[absorption,transfer,thermal]
    result,indices,final,complete=reduced_subsequence(start,steps,product,states)
    assert complete and indices==[2] and final[ox]==1 and final[oa]==0
    assert sum(e['photons'] for e in result)==0 and not oxygen_events(result,states)['participated']
    # In contrast, when the route actually uses singlet oxygen, the transfer
    # and excitation remain necessary within the recorded sequence.
    oxygen_use=event([polymer,oa],[product],family='oxygen addition')
    result,indices,_,complete=reduced_subsequence(start,[absorption,transfer,oxygen_use],product,states)
    assert complete and indices==[0,1,2] and oxygen_events(result,states)['participated']
    # A different photoaltered polymer token cannot be replaced with the initial one.
    cleave=event([photo],[altered]);release=event([altered],[product])
    result,indices,_,complete=reduced_subsequence([polymer],[absorption,cleave,release],product,states)
    assert complete and indices==[0,1,2]
    # Even an incomplete bounded optimization returns a replayable result and
    # explicitly signals that minimality has not been established.
    result,indices,final,complete=reduced_subsequence(start,steps,product,states,cap=1)
    assert not complete and indices==[2] and replay_subsequence(start,result,product)==final
    # The unit label boundary can be shifted: both neighbors of a quaternary
    # backbone carbon retain the same local MMA skeleton and side groups.
    model=build_model();unit=model['units'][0]
    core,_=replay_stateful(['G|'+model['smiles']],[],{})
    ports=source_chain_ports(model,core)
    assert {x['side'] for x in ports}=={'left','right'}
    assert {x['anchor_map'] for x in ports}=={model['backbone_maps'][0],model['backbone_maps'][-1]}
    def product_with(backbone_methylene,carbonyl_oxygen):
        return (f"G|[CH2:{backbone_methylene}]=[C:{unit['backbone_quaternary']}]"
                f"([CH3:{unit['pendant_methyl']}])[C:{unit['carbonyl_C']}]"
                f"(=[O:{carbonyl_oxygen}])[O:{unit['ester_O']}][CH3:{unit['methoxy_C']}]")
    local_start=['G|'+model['smiles'],ox]
    for methylene in (unit['backbone_CH2'],model['units'][1]['backbone_CH2']):
        candidate=product_with(methylene,unit['carbonyl_O'])
        assert mma_token(candidate,states)
        provenance=product_provenance(candidate,local_start,states,model)
        assert provenance['intact_local_repeat_skeleton'],provenance
    exchanged=product_with(unit['backbone_CH2'],1001)
    provenance=product_provenance(exchanged,local_start,states,model)
    assert not provenance['intact_local_repeat_skeleton']
    assert any(a['map']==1001 and a['source']=='初始 O₂' for a in provenance['atoms'])
    # A nonreacting O2 component must remain O=O in the rendered final state,
    # never a generic placeholder interpreted as an H atom.
    net=ElementaryBondNetwork(32,atom_limit=12)
    ethane=net.initial('[CH3:1][CH3:2]');spectator=net.initial('[O:1001]=[O:1002]')
    cleavage=next(e for e in net.candidates((ethane,)) if e['family']=='sigma homolysis'
                  and len(e['product_tokens'])==2)
    path={'states':net.descriptors,'start':[ethane,spectator],'steps':[cleavage],
          'model':{'guard_maps':[],'roles':{}},'target':cleavage['product_tokens'][0],
          'ph':0,'title':'spectator rendering','file':'synthetic','index':0,
          'O2_net':0,'oxygen':oxygen_events([cleavage],net.descriptors),
          'MMA_provenance':{},'endpoint_energy':{}}
    viewed=normalize(path)
    assert 'O{=}O' in viewed['final_components_latex'],viewed['final_components_latex']
    # Direct beta and a split homolysis/recombination with exactly the same
    # mapped net bond edits are one display mechanism; the shorter wins.
    def physical(family,maps,changes):
        return {'family':family,'source_atom_maps':maps,'products':['C'],
                'physical_edits':[{'atoms':pair,'before':a,'after':b} for pair,a,b in changes],
                'energy':{'dH_bond_kJ_mol':0}}
    sigma=physical('sigma homolysis',[3,4],[([0,1],1,0)])
    beta=physical('beta scission',[4,5,6],[([0,1],1,2),([1,2],1,0)])
    split=physical('sigma homolysis',[5,6],[([0,1],1,0)])
    pair=physical('radical recombination',[4,5],[([0,1],1,2)])
    template={'flags':[],'file':'synthetic','index':0,'ph':0,
              'oxygen':{'participated':False},'MMA_provenance':{'MMA_heavy_maps':[4,5,19,20,21,22,23]}}
    direct={**template,'steps':[sigma,beta]};decomposed={**template,'steps':[sigma,split,pair]}
    assert select([decomposed,direct],max_per_group=2)==[direct]
    print('PASS: exact-token pruning, provenance, ports, spectator rendering and pathway deduplication')


if __name__=='__main__':main()
