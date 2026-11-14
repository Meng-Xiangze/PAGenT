"""Neutral beta-HCl elimination as a local elementary-event candidate.

This template is based only on a C(Cl)-C(H) structure and is independent of
the identity of the molecule or polymer. It is not a computed transition
state, and does not establish whether a four-center geometry is accessible.
"""


def generate(rule,s,info):
    """Eliminate HCl while forming a neighboring C=C in one candidate event."""
    nb=info['neighbors'];r=info['r'];q=info['q'];seen=set()
    for x in range(rule.n):
        if rule.elements[x]!='Cl' or r[x] or q[x] or len(nb[x])!=1:continue
        a=nb[x][0]
        if rule.elements[a]!='C' or s[rule.ix(a,x)]!=1:continue
        component=next(c for c in info['components'] if a in c)
        if any(r[k] or q[k] for k in component):continue
        for b in nb[a]:
            if b==x or rule.elements[b]!='C' or s[rule.ix(a,b)]!=1:continue
            # This saturated template excludes vinyl/aryl alternatives, which
            # may require different geometry, valence and/or energetics.
            if any(s[rule.ix(a,k)]!=1 for k in nb[a]):continue
            if any(s[rule.ix(b,k)]!=1 for k in nb[b]):continue
            for h in nb[b]:
                if rule.elements[h]!='H' or h in (a,b,x) or s[rule.ix(b,h)]!=1:continue
                if s[rule.ix(x,h)]:continue
                target=list(s)
                for i,j,d in ((a,x,-1),(b,h,-1),(a,b,1),(x,h,1)):
                    target[rule.ix(i,j)]+=d
                target=tuple(target);new=rule.info(target)
                if new is None or new['key']==info['key']:continue
                edits=[{'atoms':list(rule.pairs[k]),'before':s[k],'after':target[k]}
                       for k in range(len(s)) if s[k]!=target[k]]
                sig=(new['key'],tuple((tuple(e['atoms']),e['before'],e['after']) for e in edits))
                if sig in seen:continue
                seen.add(sig)
                yield target,new,{'family':'neutral beta-HCl elimination',
                    'event_kind':'chemical','channel':'dissociation','photons':0,
                    'event_operations':['hydrogen_transfer','bond_cleavage','bond_formation','bond_order_change'],
                    'physical_edits':edits,'resonance_edits':[],'edits':edits,
                    'spin_validated':False,'geometry_unverified':True,
                    'elementary_status':'local concerted four-center graph candidate; geometry, surface and barrier pending',
                    'evidence':{'grade':'pending',
                        'scope':'Graph template only; same formal net change may proceed via other surfaces or a stepwise mechanism.'}}
