"""Turn saved web observations into a condition-by-condition comparison.
Usage: python3 web_evidence.py < observations.json; --test runs offline fixtures.
Input: JSON with conditions (strings) and options (name and evidence mapping).
Each evidence entry has verdict (met/not met), fact, and source.
Output: JSON with each check and an overall verdict. Missing evidence stays unverified.
Invalid input exits 2. Standard library only; no network or credentials.
"""
import json
import sys


def compare(data):
    conditions = data['conditions']
    if not conditions or not all(isinstance(c, str) and c.strip() for c in conditions):
        raise ValueError('Provide nonempty condition names')
    results = []
    for option in data['options']:
        checks = []
        evidence = option.get('evidence', {})
        for condition in conditions:
            item = evidence.get(condition) or {}
            verdict = item.get('verdict')
            fact, source = item.get('fact'), item.get('source')
            if verdict not in ('met', 'not met') or not all(
                isinstance(v, str) and v.strip() for v in (fact, source)
            ):
                verdict = 'unverified'
            checks.append(dict(condition=condition, verdict=verdict, fact=fact, source=source))
        verdicts = {check['verdict'] for check in checks}
        overall = 'not met' if 'not met' in verdicts else ('unverified' if 'unverified' in verdicts else 'met')
        results.append(dict(name=option['name'], verdict=overall, checks=checks))
    return results


def selftest():
    good = dict(verdict='met', fact='Open 09:00–18:00', source='https://example.com/hours')
    bad = dict(verdict='not met', fact='Closes at noon', source='https://example.com/hours')
    options = [dict(name='normal', evidence={'hours': good}),
               dict(name='messy', evidence={'hours': bad}),
               dict(name='incomplete', evidence={'hours': dict(good, source='')})]
    assert [r['verdict'] for r in compare(dict(conditions=['hours'], options=options))] == [
        'met', 'not met', 'unverified']
    try:
        compare(dict(conditions=[], options=[]))
    except ValueError:
        pass
    else:
        raise AssertionError('Empty conditions accepted')


if __name__ == '__main__':
    if sys.argv[1:] == ['--test']:
        selftest()
        print('Self-tests passed')
    else:
        try:
            print(json.dumps(compare(json.load(sys.stdin)), indent=2))
        except (ValueError, KeyError, AttributeError, TypeError) as error:
            print(f'Invalid observations: {error}', file=sys.stderr)
            sys.exit(2)
