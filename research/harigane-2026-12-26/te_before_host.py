"""Read-only TE experiment. Run python -B te_before_host.py PATH_TO_WAYPOINTS_2.
Only stdout is used. All comparisons use exact native values, not digests.
"""
import itertools
import json
from pathlib import Path
import sys


def main(root):
    sys.dont_write_bytecode = True
    sys.path[:0] = [str(root / 'research/specimen-06'), str(root / 'integrations/inquiry')]
    from run06 import initial_state, next_context
    import rr61_study as study
    engine = study.m.cycle
    base = initial_state(study)
    assert len(base.stock) == 7 and base.result == (-1, 0, 0, 0)

    def step(state, head):
        return engine.run_round(state, next_context(study, state), base.stock[head])

    def accepted(s, item):
        try:
            req = engine.request_boundary(s, item)
        except ValueError as exc:
            if 'published level-two stock item' not in str(exc):
                raise
            return False
        assert req.phase == 'WAIT_CONTEXT'
        return True

    def trial(s, head, context):
        opened = engine.accept_context(engine.request_boundary(s, base.stock[head]), context)
        assert opened.phase == 'OPEN'
        return opened.pending.trial_response

    first = [step(base, i) for i in range(7)]
    assert all(len(s.stock) == 8 and s.stock[:7] == base.stock for s in first)
    results = []
    report = dict(rr61_input_sha256=study.INPUT_SHA, target=list(map(str,base.result)),
                  heads='zero-based originals, compared as (i,j) versus (j,i)',
                  availability='rows = two branches, columns = generated items at same position in either branch',
                  receipt='same endpoint, IDLE, 7 to 8 to 9; equal event kinds; exactly 7 common items',
                  trial='pre-correction response; A,B denote exact equivalence classes within each two-by-two table',
                  pairs=results)
    for i,j in itertools.combinations(range(7), 2):
        x, y = step(first[i], j), step(first[j], i)
        assert x.phase == y.phase == 'IDLE'
        assert x.upper.live.accumulated == y.upper.live.accumulated == base.result
        assert len(x.stock)==len(y.stock)==9 and x.stock[:7]==y.stock[:7]==base.stock
        assert len(set(x.stock)&set(y.stock))==7
        events=lambda s:[e.kind for e in s.events[len(base.events):]]
        assert events(x)==events(y)
        row={'heads':[i,j]}
        for k in (7,8):
            mat = [[accepted(s,t.stock[k]) for t in (x,y)] for s in (x,y)]
            assert mat == [[True,False],[False,True]]
            row[f'item_{k}']=mat
        cx,cy=next_context(study,x),next_context(study,y)
        row['native_contexts_differ'] = cx != cy
        changed=[]
        for head in range(7):
            # Cross both histories with both contexts, for every original head.
            a=trial(x,head,cx)
            b=trial(y,head,cy)
            if a!=b:
                changed.append(head)
            assert trial(y,head,cx)==a and trial(x,head,cy)==b
            row.setdefault('cross_context_by_head',[]).append(
                [['A','B'],['A','B']] if a!=b else [['A','A'],['A','A']])
            if (i,j,head)==(0,1,2):
                diff=[[str(cx[r][c]-cy[r][c]) for c in range(3)] for r in range(3)]
                row['spot_check']={'context_delta':diff,
                                   'kernel_at_x':list(map(str,base.stock[head].kernel(cx))),
                                   'kernel_at_y':list(map(str,base.stock[head].kernel(cy)))}
        row['changed_trial_heads']=changed
        results.append(row)
    report['summaries']={'reversed_pairs':len(results),
                         'different_contexts':sum(p['native_contexts_differ'] for p in results),
                         'different_trials':sum(len(p['changed_trial_heads']) for p in results),
                         'trials_compared':7*len(results)}
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    main(Path(sys.argv[1]).resolve())
