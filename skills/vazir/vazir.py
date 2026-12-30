"""Route explicit local requests to Vazir skills through explicit local commands (CORE v3).
Usage: python3 skills/vazir/vazir.py language '{"text":"नमस्ते"}'
Python API: run(module, **kwargs); self-tests: --test.
Input: module name and a JSON object of operation arguments. Output: JSON.
Invalid arguments and skill failures exit nonzero. Offline; OCR needs local
Pillow, Tesseract and language data. Files are touched only by explicit requests.
"""
import argparse
import functools
import importlib
import os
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





# CORE v2: explicit command allowlists; optional engines load only on request.
COMMANDS = {
    'haath': {'copy': 'copy', 'move': 'move', 'rename': 'rename',
              'zip': 'zip_files', 'unzip': 'unzip', 'batch': 'batch'},
    'kaan': {'transcribe': 'transcribe', 'echo': 'listen_and_speak'},
    'chor': {'analyze': 'analyze_video', 'pattern': 'pattern',
             'report': 'style_report', 'apply': 'apply_style'},
    'talash': {'fetch': 'fetch_url', 'wikipedia-search': 'wikipedia_search',
               'wikipedia-summary': 'wikipedia_summary',
               'duckduckgo-search': 'duckduckgo_search',
               'summarize': 'multi_source_summary', 'report': 'research_report'},
}


def load_module(name):
    prefix = (__package__ + '.') if __package__ else ''
    return importlib.import_module(prefix + name + '.vazir_' + name)


def command_route(name, command=None, **kwargs):
    command = command or {'kaan': 'transcribe', 'chor': 'analyze',
                          'talash': 'fetch'}.get(name)
    if command not in COMMANDS[name]:
        raise ValueError('Ghalat command: ' + str(command))
    target = load_module(name)
    if name == 'chor' and command == 'report':
        return target.style_report(target.analyze_video(**kwargs))
    return getattr(target, COMMANDS[name][command])(**kwargs)


for _name in COMMANDS:
    ROUTES[_name] = functools.partial(command_route, _name)


def router_selftest():
    from types import SimpleNamespace
    for name, commands in COMMANDS.items():
        for command, function in commands.items():
            fake = SimpleNamespace(**{function: lambda **kw: kw})
            if name == 'chor' and command == 'report':
                fake.analyze_video = lambda **kw: kw
                fake.style_report = lambda value: value
            with patch(__name__ + '.load_module', return_value=fake):
                assert run(name, command=command, marker='messy !') == {'marker': 'messy !'}
        try:
            run(name, command='not-a-command')
        except ValueError:
            pass
        else:
            raise AssertionError('unknown command accepted')
    with tempfile.TemporaryDirectory() as tmp:
        src, dst = Path(tmp) / 'source.txt', Path(tmp) / 'copy.txt'
        src.write_text('hello', encoding='utf-8')
        assert run('haath', command='copy', source=src, destination=dst)
        assert dst.read_text(encoding='utf-8') == 'hello'
    assert run('chor', command='pattern', observations={'duration': 10, 'cuts': [2, 5], 'captions': []})



def config():
    """Read VAZIR_CORE_DISABLED and per-module VAZIR_CORE_<NAME>_ENABLED.

    Flags accept 1/0, true/false, yes/no, on/off; invalid flags fail closed.
    Read on each call, never at import. Existing routes default to enabled.
    """
    disabled = {n.strip() for n in os.environ.get('VAZIR_CORE_DISABLED', '').split(',')}
    modules = {}
    for name in ROUTES:
        flag = os.environ.get('VAZIR_CORE_' + name.upper() + '_ENABLED', '1').strip().lower()
        if flag not in ('1', '0', 'true', 'false', 'yes', 'no', 'on', 'off'):
            raise ValueError('Config ghalat hai: ' + name)
        modules[name] = name not in disabled and flag in ('1', 'true', 'yes', 'on')
    return modules


def config_selftest():
    assert config()['language']
    for env in ({'VAZIR_CORE_DISABLED': ' language, haath '},
                {'VAZIR_CORE_LANGUAGE_ENABLED': 'off'}):
        with patch.dict(os.environ, env):
            assert not config()['language']
            try:
                run('language', text='hello')
            except ValueError:
                pass
            else:
                raise AssertionError('disabled route ran')
    with patch.dict(os.environ, {'VAZIR_CORE_LANGUAGE_ENABLED': 'maybe'}):
        try:
            config()
        except ValueError:
            pass
        else:
            raise AssertionError('invalid config accepted')


def run(module, **kwargs):
    if module not in ROUTES:
        raise ValueError('unknown module')
    if not config()[module]:
        raise ValueError('Yeh module band hai: ' + module)
    return ROUTES[module](**kwargs)




def _selftest():
    router_selftest()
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




def selftest():
    with patch.dict(os.environ, {}, clear=True):
        config_selftest()
        _selftest()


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
