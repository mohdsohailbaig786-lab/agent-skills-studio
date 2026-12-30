"""Optional Dimaag v1: default-off companion, never replaces Vazir core.
Usage: python3 skills/vazir/dimaag/vazir_dimaag.py 'hello'; --test
Input: question string; env VAZIR_DIMAAG_ENABLED=1 opts in (default off).
API: Dimaag(enabled=None, core=None).reply(question). Pass the caller's
existing rule responder as core(question); its result is preserved unchanged.
Output: JSON source/answer/status; invalid or incomplete questions raise
ValueError. No files, imports with effects, dependencies or network required.
Without an installed responder the offline rule asks for an explicit module;
this companion never executes guessed actions or changes vazir.py.
"""
import argparse
import json
import os

VERSION = 1


def core_rules(question):
    return 'Vazir core: choose an explicit module and supply its required JSON fields.'


def switch(value):
    return value is True or (isinstance(value, str) and value.strip().lower() in ('1', 'true', 'yes', 'on'))


class Dimaag:
    def __init__(self, enabled=None, core=None):
        self.enabled = switch(os.environ.get('VAZIR_DIMAAG_ENABLED', '') if enabled is None else enabled)
        self.core = core if core is not None else core_rules
        if not callable(self.core):
            raise ValueError('core must be callable')

    def reply(self, question):
        if not isinstance(question, str) or not question.strip() or len(question) > 8000:
            raise ValueError('question must be nonblank text of at most 8000 characters')
        question = question.strip()
        status = 'Dimaag off: core rules' if not self.enabled else 'No optional API configured: core rules'
        return {'source': 'core', 'answer': self.core(question), 'status': status}


def selftest():
    from unittest.mock import patch
    with patch.dict(os.environ, {}, clear=True):
        assert not Dimaag().enabled
        assert Dimaag().reply(' hi ')['source'] == 'core'
        with patch.dict(os.environ, {'VAZIR_DIMAAG_ENABLED': ' YES '}):
            assert Dimaag().enabled and not Dimaag(enabled=False).enabled
    for value in ('0', 'false', 'nonsense', '', 1, [], {}):
        assert not Dimaag(enabled=value).enabled
    assert Dimaag(True).reply('???')['source'] == 'core'
    sentinel = {'rule': 'unchanged'}
    assert Dimaag(core=lambda q: sentinel).reply(' messy!? ')['answer'] is sentinel
    for question in (None, '', ' \n ', 7, {}, [], 'x' * 8001):
        try:
            Dimaag().reply(question)
        except ValueError:
            pass
        else:
            raise AssertionError('expected bad question')
    try:
        Dimaag(core=7)
    except ValueError:
        pass
    else:
        raise AssertionError('expected invalid core')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('question', nargs='?')
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
        print('Dimaag v%d selftests PASS' % VERSION)
        return
    try:
        print(json.dumps(Dimaag().reply(args.question), ensure_ascii=False))
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
