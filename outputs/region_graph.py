"""A/F/port views of a retained atom graph. Boundary cuts are never bonds broken.
No dummy atoms or capping H are inserted into the chemistry graph.
"""
from copy import deepcopy
import networkx as nx

class RegionGraph:
    def __init__(self,graph,active,atom_budget=500):
        self.graph=deepcopy(graph);self.active=set(active);self.atom_budget=atom_budget
        if not self.active<=set(self.graph):raise ValueError('Unknown active atom')
        self._fragment_atoms={};self._ports={};self._next_f=1
    def ensure_support(self,required,context_radius=0):
        required=set(required)
        if not required<=set(self.graph):return {'status':'window_insufficient','reason':'unknown atoms','added_atoms':[]}
        support=set(required);front=set(required)
        for _ in range(context_radius):
            front={v for u in front for v in self.graph.neighbors(u)}-support
            support|=front
        # Expose existing attached hydrogens; do not create any.
        support|={v for u in list(support) for v in self.graph.neighbors(u) if self.graph.nodes[v].get('element')=='H'}
        proposed=self.active|support
        if any(self.graph.nodes[u].get('unexpanded_boundary') for u in proposed):
            return {'status':'window_insufficient','reason':'continuation beyond explicit input required','added_atoms':[]}
        if len(proposed)>self.atom_budget:
            return {'status':'window_insufficient','reason':'active atom budget','added_atoms':[]}
        added=sorted(proposed-self.active);self.active=proposed
        return {'status':'ready','added_atoms':added}
    def apply(self,edits,attrs=None,required=None,context_radius=0):
        attrs=attrs or {};needed=set(required or ())|set(attrs)
        needed|={e[k] for e in edits for k in ('a','b')}
        # Validate preconditions before changing either partition or chemistry.
        for e in edits:
            old=self.graph.get_edge_data(e['a'],e['b'],{}).get('order',0)
            if old!=e['before']:raise ValueError(('Bond precondition mismatch',e,old))
        status=self.ensure_support(needed,context_radius)
        if status['status']!='ready':return status
        frozen=set(self.graph)-self.active;before=deepcopy(self.graph.subgraph(frozen))
        for e in edits:
            if e['after']:self.graph.add_edge(e['a'],e['b'],order=e['after'])
            elif self.graph.has_edge(e['a'],e['b']):self.graph.remove_edge(e['a'],e['b'])
        for u,a in attrs.items():self.graph.nodes[u].update(a)
        assert nx.utils.graphs_equal(before,self.graph.subgraph(frozen))
        return status
    def view(self):
        fragments=[];atom_to_f={};used=set()
        for atoms in sorted(nx.connected_components(self.graph.subgraph(set(self.graph)-self.active)),key=lambda x:sorted(x)):
            old=[(len(atoms&prev),fid) for fid,prev in self._fragment_atoms.items() if fid not in used and atoms&prev]
            if old:fid=max(old)[1]
            else:fid='F'+str(self._next_f);self._next_f+=1
            used.add(fid);self._fragment_atoms[fid]=set(atoms)
            for u in atoms:atom_to_f[u]=fid
            fragments.append({'id':fid,'atoms':sorted(atoms)})
        ports=[]
        for a,b,edge in sorted(self.graph.edges(data=True)):
            if (a in self.active)==(b in self.active):continue
            active,frozen=(a,b) if a in self.active else (b,a)
            bond=tuple(sorted((a,b)))
            if bond not in self._ports:self._ports[bond]='p'+str(len(self._ports)+1)
            ports.append({'id':self._ports[bond],'active_atom':active,'frozen_atom':frozen,
                          'order':edge['order'],'fragment':atom_to_f[frozen]})
        return {'active_atoms':sorted(self.active),'frozen_fragments':fragments,'ports':ports,
                'full_components':[sorted(c) for c in nx.connected_components(self.graph)]}
    def snapshot(self):
        return {'atoms':[{'id':u,**a} for u,a in sorted(self.graph.nodes(data=True))],
                'bonds':[{'a':a,'b':b,**e} for a,b,e in sorted(self.graph.edges(data=True))],
                'partition':self.view()}
