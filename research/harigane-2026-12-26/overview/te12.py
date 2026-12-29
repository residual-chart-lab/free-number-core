"""TE witness for HARIGANE 12. python -IB te12.py PATH_TO_WAYPOINTS_2
Read only. Upstream experiment requires the pinned local Time Engine code.
Exact rational tests. The JSON on stdout supplies all source and probe coordinates.
"""
import sys
import json
from pathlib import Path
from fractions import Fraction as Q


def diag(a,b):
    return tuple(tuple(Q(v) if i==j else Q(0) for j in range(3))
                 for i,v in enumerate((a,b,1-a-b)))


def triple(y):
    assert y==diag(y[0][0], y[1][1])
    return [y[i][i] for i in range(3)]


def scalar(q):
    assert q[1:]==(0,0,0)
    return q[0]


def main(root):
    sys.dont_write_bytecode=True
    sys.path[:0]=[str(root/'research/specimen-06'), str(root/'integrations/inquiry')]
    from run06 import initial_state, next_context
    import rr61_study as study
    from recursive_upper_decoder import AffineLetter,certify_word,promote_word
    c=study.m.cycle
    b=initial_state(study)
    assert len(b.stock)==7 and b.stock.index(b.designated_head)==3
    assert b.result==(-1,0,0,0)
    for j in range(3):
        assert [tuple(t.weights) for t in b.stock[j].leaves()]==[
            tuple(int(i==j) for i in range(6))]
        assert b.library[j].source.endpoint==diag(int(j==0),int(j==1))

    def move(state,h,context=None):
        y=next_context(study,state) if context is None else context
        t=c.run_round(state,y,b.stock[h])
        assert t.phase=='IDLE' and t.rounds[-1].route=='produced'
        assert t.upper.live.accumulated==b.result
        assert t.stock[:-1]==state.stock and t.stock[-1].level==2
        assert t.outputs[-1].cell.beta==(b.stock[h],t.stock[-1])
        assert t.outputs[-1].level==3 and scalar(t.outputs[-1].visible)==1
        return t

    def response(s,h,y):
        req=c.request_boundary(s,h)
        assert req.phase=='WAIT_CONTEXT'
        r=c.accept_context(req,y)
        assert r.phase=='OPEN'
        return scalar(r.pending.trial_response)

    def joint(states,h,trial,visible,ys):
        xs=[]
        assert len(states[0].stock)==len(states[1].stock)
        assert [e.kind for e in states[0].events[len(b.events):]]==[
               e.kind for e in states[1].events[len(b.events):]]
        for t in states:
            p=t.rounds[-1].pending
            assert p.head==b.stock[h]
            assert scalar(p.trial_response)==trial
            assert scalar(p.plan.wanted_action)==scalar(t.stock[-1].visible)==visible
            (leaf,)=t.stock[-1].leaves()
            x=leaf.weights[0]
            assert leaf.weights==(x,1-x,0,0,0,0)
            xs.append(x)
        assert xs[0]!=xs[1]
        if ys is None:
            ys=[diag(0,2)]+[diag(1-x,2-x) for x in xs]
        rows=[]
        for t,x in zip(states,xs):
            vals=[response(t,t.stock[-1],y) for y in ys]
            assert vals==[1-2*(x*y[0][0]+(1-x)*y[1][1]) for y in ys]
            # No older single stock head has exactly the new probe responses.
            for old in t.stock[:-1]:
                assert any(old.kernel(y)!=t.stock[-1].kernel(y) for y in ys)
            # Neither the latest terminal output nor the other branch's
            # correction is silently available as the next level-two head.
            for forbidden in (t.outputs[-1], states[1-xs.index(x)].stock[-1]):
                try:c.request_boundary(t,forbidden)
                except ValueError as exc:
                    assert 'published level-two stock item' in str(exc)
                else:raise AssertionError('unexpected publication')
            rows.append(vals)
        assert rows[0][0]==rows[0][1]!=rows[0][2]
        assert rows[1][0]==rows[1][2]!=rows[1][1]
        default=[[response(t,None,y) for y in ys] for t in states]
        assert default[0]==default[1]
        return dict(source=[triple(s.rounds[-1].pending.arrived_context) for s in states],
                    trial=trial,visible=visible,endpoint=-1,consumer_output=1,
                    x=xs,probes=[triple(y) for y in ys],rows=rows,default_head3=default)

    prev=[move(move(b,i),1-i) for i in (0,1)]
    states=[move(s,2) for s in prev]
    native=joint(states,2,Q(1537,1536),Q(-1536,1537),None)
    sources=[s.rounds[-1].pending.arrived_context for s in states]
    native['old_sources_test']=[]
    native['reuse_cross']=[]
    native['same_history_x']=[]
    mid=diag(*[(sources[0][i][i]+sources[1][i][i])/2 for i in (0,1)])
    native['reuse_midpoint']=triple(mid)
    def check_joint(s,i,j,y,x1,x2):
        r1,r2=[response(s,s.stock[k],y) for k in (i,j)]
        u1,u2=(1-r1)/2,(1-r2)/2
        d=(u1-u2)/(x1-x2)
        assert diag(u1+(1-x1)*d,u1-x1*d)==y
    alts=[]
    for idx,s in enumerate(states):
        coeff=[]
        for h in s.stock[7:]:
            (leaf,)=h.leaves()
            x=leaf.weights[0]
            assert leaf.weights==(x,1-x,0,0,0,0)
            coeff.append(x)
        assert len(set(coeff))==3
        native['same_history_x'].append(coeff)
        for y in [*sources,mid]:
            check_joint(s,0,1,y,Q(1),Q(0))
            check_joint(s,8,9,y,*coeff[-2:])
        before=[response(s,b.stock[2],y) for y in sources]
        after=[response(s,s.stock[-1],y) for y in sources]
        assert before[0]==before[1] and after[0]!=after[1]
        native['old_sources_test'].append(dict(head2=before,latest=after))
        reuse=[]
        for n,y in enumerate([*sources,mid]):
            earlier=c.accept_context(c.request_boundary(prev[idx],b.stock[2]),y)
            assert earlier.phase=='OPEN'
            assert c.resolve_open(earlier).phase=='PLANNED'
            nxt=c.run_round(s,y,b.stock[2])
            row=dict(route=nxt.rounds[-1].route,
                     word=[nxt.stock.index(u) for u in nxt.outputs[-1].cell.beta],
                     stock=len(nxt.stock),endpoint=scalar(nxt.upper.live.accumulated))
            direct=n==idx
            assert row['route']==('reused' if direct else 'produced')
            assert row['word']==[2,9 if direct else 10]
            assert row['stock']==(10 if direct else 11)
            assert row['endpoint']==-1
            assert nxt.rounds[-1].pending.trial_response==earlier.pending.trial_response
            assert scalar(earlier.pending.trial_response)==native['trial']
            assert scalar(nxt.outputs[-1].cell.beta[-1].visible)==native['visible']
            reuse.append(row)
        native['reuse_cross'].append(reuse)
        # Counterfactual. Same lower start and same requested lower target.
        # Use ordinary certificate checks; do not publish into the real stock.
        p=s.rounds[-1].pending
        c0=triple(p.arrived_context)[-1]
        assert c0==Q(-1,3072)
        w=((1+native['visible'])/2-c0)/(1-3*c0)
        leaf=AffineLetter((w,w,1-2*w,0,0,0),s.library)
        cert=certify_word(p.plan.lower_start,(leaf,),p.plan.lower_target)
        alt=promote_word(cert)
        for y in sources:
            assert scalar(alt.kernel(y))==native['visible']
        assert scalar(alt.visible)==native['visible'] and alt not in s.stock
        assert c.resume(p.decoded,extra_word=(alt,)).state.live.accumulated==s.result
        alts.append(alt)
    assert alts[0].leaves()==alts[1].leaves()
    native['alternative_weights']=alts[0].leaves()[0].weights
    small=joint([move(b,0,diag(2,i)) for i in (3,4)],0,Q(-3),Q(1,3),
                [diag(0,2),diag(-4,-5),diag(-2,-3)])
    assert small['x']==[Q(7,3),Q(5,3)]
    return dict(rr61_inputs=study.INPUT_SHA,native_012_vs_102=native,
                explicit_context_control=small)


if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    print(json.dumps(main(Path(sys.argv[1]).resolve()),default=str,indent=2))
