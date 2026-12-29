"""Offline planner demo.
Run: python3 skills/vazir/examples/planner_demo.py; add --test for checks.
Input: built-in synthetic fixtures. Output: JSON; assertions/errors exit nonzero.
Standard library only; no network, secrets or persistent outputs.
"""
import argparse
import json
import sys
from pathlib import Path


def modules():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from planner import vazir_planner
    return vazir_planner


def demo():
    queue = modules().PlannerQueue('Draft; Review; Publish')
    task = queue.assign()
    titles = []
    while task is not None:
        titles.append(task['title'])
        task = queue.complete(task['id'])
    return titles


def selftest():
    assert demo() == ['Draft', 'Review', 'Publish']
    assert modules().plan('Improve onboarding')['questions']
    try:
        modules().plan(' ')
    except ValueError:
        pass
    else:
        raise AssertionError('empty goal accepted')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
        print('planner demo PASS')
    else:
        print(json.dumps(demo(), ensure_ascii=False))


if __name__ == '__main__':
    main()
