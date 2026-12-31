"""PLANNER: dependency barrier layers, not a resource/time schedule.

API dependency_layers(plan) returns all tasks (including done), grouped by
longest prerequisite depth. IDs are lexical within a layer. No execution.
Run: python skills/vazir/planner/dependency_layers.py --test
"""
from copy import deepcopy
import sys
from vazir_planner import _step_plan, plan_steps


def dependency_layers(value):
    """Return detached structural waves; ignore completion and durations."""
    rows = _step_plan(value)['tasks']
    depths = {}
    for row in rows:
        depths[row['id']] = 1 + max((depths[d] for d in row['depends_on']), default=-1)
    return [sorted(key for key, depth in depths.items() if depth == level)
            for level in range(max(depths.values(), default=-1) + 1)]


def selftest():
    p = plan_steps('Waves', [
        {'id': 'a', 'title': 'A'}, {'id': 'b', 'title': 'B'},
        {'id': 'c', 'title': 'C', 'depends_on': ['a']},
        {'id': 'd', 'title': 'D', 'depends_on': ['b', 'c']}])
    before = deepcopy(p)
    assert dependency_layers(p) == [['a', 'b'], ['c'], ['d']]
    result = dependency_layers(p)
    result[0].clear()
    assert p == before and dependency_layers(p)[0] == ['a', 'b']
    assert dependency_layers(plan_steps('One', [{'id': 'x', 'title': 'X'}])) == [['x']]
    for bad in (None, {}, {'tasks': []}):
        try:
            dependency_layers(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid plan accepted')
    print('PLANNER dependency_layers selftest PASS')


if __name__ == '__main__':
    if sys.argv[1:] != ['--test']:
        raise SystemExit('Use --test; import dependency_layers for advisory API')
    selftest()
