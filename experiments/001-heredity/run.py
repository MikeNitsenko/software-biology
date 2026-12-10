"""Illustrative external contract checker for trusted, hand-written code only."""
import json
from variants import Original, Rewritten, Regressed

def evaluate(factory):
    app = factory()
    scores = [app.get_score()]
    for order in ('a', 'b', 'a', 'c', 'b'):
        app.complete_order(order)
        scores.append(app.get_score())
    return {'scores': scores, 'nonnegative': all(x >= 0 for x in scores),
            'expected_trace': scores == [0, 1, 2, 2, 3, 3]}

if __name__ == '__main__':
    results = {v.__name__: evaluate(v) for v in (Original, Rewritten, Regressed)}
    print(json.dumps({'kind': 'hand_written_fixture', 'results': results}, indent=2))
    if not (results['Original']['expected_trace'] and results['Rewritten']['expected_trace'] and not results['Regressed']['expected_trace']):
        raise SystemExit(1)
