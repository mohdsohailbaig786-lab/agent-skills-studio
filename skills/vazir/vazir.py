"""Route explicit local requests to the six Vazir skills.
Usage: python3 skills/vazir/vazir.py language '{"text":"नमस्ते"}'
Python API: run(module, **kwargs); self-tests: --test.
Input: module name and a JSON object of operation arguments. Output: JSON.
Invalid arguments and skill failures exit nonzero. Offline; OCR needs local
Pillow, Tesseract and language data. Files are touched only by explicit requests.
"""
import argparse
import json
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

if __package__:
    from .language import vazir_language as language
    from .planner import vazir_planner as planner
    from .memory import vazir_memory as memory
    from .knowledge import vazir_knowledge as knowledge
    from .voice import vazir_voice as voice
    from .vision import vazir_vision as vision
else:
    from language import vazir_language as language
    from planner import vazir_planner as planner
    from memory import vazir_memory as memory
    from knowledge import vazir_knowledge as knowledge
    from voice import vazir_voice as voice
    from vision import vazir_vision as vision


def memory_action(path, action, category, **fields):
    if action not in ('save', 'recall', 'forget'):
        raise ValueError('unknown memory action')
    return getattr(memory.Memory(path), action)(category, **fields)


def search(path, query, limit=5):
    index = knowledge.build_index(path)
    return {'hits': index.search(query, limit), 'warnings': index.warnings}


def speak(text, path=None):
    if path is None:
        return voice.tokenize(text)
    voice.write_wav(text, path)
    return {'path': str(path)}


ROUTES = dict(language=language.analyze, planner=planner.plan,
              memory=memory_action, knowledge=search, voice=speak,
              vision=vision.analyze)


def run(module, **kwargs):
    if module not in ROUTES:
        raise ValueError('unknown module')
    return ROUTES[module](**kwargs)


def selftest():
    assert run('language', text='  नमस्ते ، موسم!  ')
    assert run('planner', goal='Prepare release') is not None
    assert run('voice', text='Hello नमस्ते!')
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        path = root / 'memory.json'
        fields = dict(path=path, category='preferences', key='language')
        run('memory', action='save', value='Hindi', **fields)
        assert run('memory', action='recall', **fields) == 'Hindi'
        assert run('memory', action='forget', **fields)
        (root / 'notes.txt').write_text('Refund policy', encoding='utf-8')
        assert run('knowledge', path=root, query='refund')['hits'][0]['source'] == 'notes.txt'
        assert run('knowledge', path=root, query='')['hits'] == []
    with patch.dict(ROUTES, vision=lambda path: {'text': path}):
        assert run('vision', path='page.png') == {'text': 'page.png'}
    for module, args, error in [('language', {}, TypeError),
                                ('missing', {}, ValueError),
                                ('voice', {'text': '!!!'}, ValueError)]:
        try:
            run(module, **args)
        except error:
            continue
        raise AssertionError('expected request failure')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('module', nargs='?', choices=tuple(ROUTES))
    parser.add_argument('request', nargs='?')
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
        print('Vazir integration selftests PASS')
        return
    try:
        if args.module is None or args.request is None:
            raise ValueError('module and JSON request are required')
        payload = json.loads(args.request)
        if not isinstance(payload, dict):
            raise ValueError('request must be a JSON object')
        print(json.dumps(run(args.module, **payload), ensure_ascii=False))
    except (ValueError, TypeError, KeyError, OSError, vision.VisionError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
