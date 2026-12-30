"""Route explicit local requests to Vazir skills through explicit local commands (CORE v8).
Usage: python3 skills/vazir/vazir.py language '{"text":"नमस्ते"}'
Python API: run(module, **kwargs); self-tests: --test.
Input: module name and a JSON object of operation arguments. Output: JSON.
Invalid arguments and skill failures exit nonzero. Offline; OCR needs local
Pillow, Tesseract and language data. Files are touched only by explicit requests.
"""
import argparse
import functools
import importlib
from datetime import datetime, timezone
import os
import json
import sys
import threading
import tempfile
from pathlib import Path
from unittest.mock import patch


# Lazy proxies preserve Python attributes without loading engines at import.
class _Skill:
    def __init__(self, name):
        self.name = name

    def __getattr__(self, attribute):
        return getattr(load_module(self.name), attribute)


language, planner, memory, knowledge, voice, vision = (
    _Skill(name) for name in ('language', 'planner', 'memory', 'knowledge', 'voice', 'vision'))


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




ROUTES = dict(language=lambda **kw: language.analyze(**kw),
              planner=lambda **kw: planner.plan(**kw),
              memory=memory_action, knowledge=search, voice=speak,
              vision=lambda **kw: vision.analyze(**kw))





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


def _legacy_modules():
    """Keep real module exports for existing CLI/API introspection.

    A failed sibling import is isolated behind a retrying proxy instead of
    preventing the entire router from importing.
    """
    for name in ('language', 'planner', 'memory', 'knowledge', 'voice', 'vision'):
        try:
            globals()[name] = load_module(name)
        except Exception:
            globals()[name] = _Skill(name)


_legacy_modules()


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


def _execute(module, **kwargs):
    if module not in ROUTES:
        raise ValueError('unknown module')
    if not config()[module]:
        raise ValueError('Yeh module band hai: ' + module)
    return ROUTES[module](**kwargs)





def _log_limit():
    try:
        return max(1, min(10000, int(os.environ.get('VAZIR_CORE_LOG_LINES', '200'))))
    except ValueError:
        return 200


def log_command(module, command, ok):
    """Bounded JSONL metadata only: no arguments, results or exception text.

    VAZIR_CORE_LOG selects the file; VAZIR_CORE_LOG_LINES defaults to 200.
    Logging is best-effort, per-process; simultaneous writers may lose entries.
    """
    temporary = None
    try:
        limit = _log_limit()
        path = Path(os.environ.get('VAZIR_CORE_LOG', str(Path.home() / '.vazir' / 'core.log'))).expanduser()
        path.parent.mkdir(parents=True, exist_ok=True)
        lines = []
        if path.exists():
            with path.open('rb') as stream:
                stream.seek(0, 2)
                stream.seek(max(0, stream.tell() - limit * 1024))
                lines = stream.read().decode('utf-8', errors='replace').splitlines()[-(limit - 1):] if limit > 1 else []
        safe_module = module if module in ROUTES else 'unknown'
        safe_command = command if isinstance(command, str) and command in COMMANDS.get(module, {}) else 'default'
        lines.append(json.dumps({'time': datetime.now(timezone.utc).isoformat(),
                                 'module': safe_module, 'command': safe_command, 'ok': ok}))
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent,
                                         prefix='.core-', delete=False) as stream:
            temporary = Path(stream.name)
            stream.write('\n'.join(lines[-limit:]) + '\n')
        temporary.replace(path)
    except (OSError, ValueError, TypeError):
        pass
    finally:
        if temporary is not None and temporary.exists():
            try:
                temporary.unlink()
            except OSError:
                pass



# Trusted in-process plugins may register metadata-only callbacks later.
HOOKS = {'before': [], 'after': []}
HOOK_ERRORS = []
_HOOK_RUNNING = threading.local()


def register_hook(stage, callback):
    if stage not in HOOKS or not callable(callback):
        raise ValueError('Hook stage ya callback ghalat hai.')
    if callback not in HOOKS[stage]:
        HOOKS[stage].append(callback)
    return callback


def unregister_hook(stage, callback):
    if stage not in HOOKS:
        raise ValueError('Hook stage ghalat hai.')
    if callback in HOOKS[stage]:
        HOOKS[stage].remove(callback)
        return True
    return False


def _notify(stage, module, command, ok=None):
    if getattr(_HOOK_RUNNING, 'active', False):
        return
    name = module if isinstance(module, str) and module in ROUTES else 'unknown'
    event = {'module': name, 'command': command if isinstance(command, str)
             and command in COMMANDS.get(name, {}) else 'default', 'ok': ok}
    _HOOK_RUNNING.active = True
    try:
        for callback in tuple(HOOKS[stage]):
            try:
                callback(dict(event))
            except Exception:
                HOOK_ERRORS.append(stage + ': hook nahi chala')
                del HOOK_ERRORS[:-20]
    finally:
        _HOOK_RUNNING.active = False


def hooks_selftest():
    events = []
    with patch.dict(HOOKS, {'before': [], 'after': []}), patch(__name__ + '.HOOK_ERRORS', []):
        before = register_hook('before', lambda e: events.append(('before', e)))
        after = register_hook('after', lambda e: events.append(('after', e)))
        register_hook('before', before)
        assert run('language', text='normal')
        assert [stage for stage, event in events] == ['before', 'after']
        assert events[-1][1]['ok'] is True
        assert 'text' not in events[0][1]
        try:
            run('language')
        except TypeError:
            pass
        assert events[-1][1]['ok'] is False
        register_hook('before', lambda e: (_ for _ in ()).throw(ValueError('secret')))
        assert run('language', text='hook failure is isolated')
        assert HOOK_ERRORS == ['before: hook nahi chala']
        assert unregister_hook('before', before)
        assert not unregister_hook('before', before)
        assert unregister_hook('after', after)
        for stage, callback in [('missing', before), ('before', None)]:
            try:
                register_hook(stage, callback)
            except ValueError:
                pass
            else:
                raise AssertionError('invalid hook accepted')


def run(module, **kwargs):
    ok = False
    _notify('before', module, kwargs.get('command'))
    try:
        result = _execute(module, **kwargs)
        ok = True
        return result
    except Exception as exc:
        kind = next((typ for typ in (TypeError, ValueError, KeyError, OSError)
                     if isinstance(exc, typ)), RuntimeError)
        name = module if isinstance(module, str) and module in ROUTES else 'unknown'
        raise kind('Module ' + name + ' nahi chal saka. Input aur local setup check karein.') from None
    finally:
        _count(module, ok)
        _notify('after', module, kwargs.get('command'), ok)
        log_command(module, kwargs.get('command'), ok)


def logging_selftest():
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / 'commands.jsonl'
        with patch.dict(os.environ, {'VAZIR_CORE_LOG': str(path), 'VAZIR_CORE_LOG_LINES': '2'}):
            for unused in range(3):
                run('language', text='secret not logged')
            rows = [json.loads(line) for line in path.read_text().splitlines()]
            assert len(rows) == 2 and all(r['ok'] for r in rows)
            assert 'secret' not in path.read_text()
            try:
                run('missing')
            except ValueError:
                pass
            assert not json.loads(path.read_text().splitlines()[-1])['ok']
        with patch.dict(os.environ, {'VAZIR_CORE_LOG': str(Path(tmp))}):
            assert run('language', text='log path is a directory')
        with patch.dict(os.environ, {'VAZIR_CORE_LOG_LINES': 'messy'}):
            assert _log_limit() == 200



def errors_selftest():
    for error in (ValueError('secret'), TypeError('secret'), OSError('secret'),
                  RuntimeError('secret'), ImportError('secret')):
        with patch.dict(ROUTES, language=lambda **kw: (_ for _ in ()).throw(error)):
            try:
                run('language', text='hello')
            except Exception as exc:
                assert 'nahi chal saka' in str(exc) and 'secret' not in str(exc)
            else:
                raise AssertionError('failure hidden')
    with patch(__name__ + '.load_module', side_effect=ImportError('missing')):
        try:
            run('kaan', path='missing.wav')
        except RuntimeError as exc:
            assert 'kaan' in str(exc)
        else:
            raise AssertionError('broken import accepted')
    assert run('language', text='still works')



def health():
    """Probe installed callables without running commands or external engines.

    loaded records state before probing; loadable reflects this check.
    Disabled modules are reported, never dispatched. Health is not an engine
    accuracy, credential, network or optional-runtime readiness guarantee.
    """
    names = ('language', 'planner', 'memory', 'knowledge', 'voice', 'vision') + tuple(COMMANDS)
    try:
        enabled = config()
        config_ok = True
    except ValueError:
        enabled, config_ok = {}, False
    modules = {}
    legacy = {'language': 'analyze', 'planner': 'plan', 'memory': 'Memory',
              'knowledge': 'build_index', 'voice': 'tokenize', 'vision': 'analyze'}
    prefix = (__package__ + '.') if __package__ else ''
    for name in names:
        loaded = prefix + name + '.vazir_' + name in sys.modules
        row = {'loaded': loaded, 'enabled': enabled.get(name, False),
               'loadable': False, 'ok': False, 'error': None}
        try:
            target = load_module(name)
            functions = set(COMMANDS[name].values()) if name in COMMANDS else {legacy[name]}
            if not all(callable(getattr(target, function, None)) for function in functions):
                raise ValueError('incomplete module')
            row.update(loadable=True, ok=True)
        except Exception:
            row['error'] = 'Module load nahi hua ya command adhura hai.'
        modules[name] = row
    return {'ok': config_ok and all(row['ok'] for row in modules.values()),
            'config_ok': config_ok, 'modules': modules}


ROUTES['health'] = health


def health_selftest():
    class Fake:
        def __getattr__(self, key):
            return lambda **kw: None
    def loader(name):
        if name == 'kaan':
            raise ImportError('private setup')
        return Fake()
    with patch(__name__ + '.load_module', side_effect=loader):
        result = run('health')
        assert not result['ok'] and not result['modules']['kaan']['loadable']
        assert result['modules']['language']['ok']
        assert 'private' not in json.dumps(result)
    with patch.dict(os.environ, {'VAZIR_CORE_LANGUAGE_ENABLED': 'messy'}):
        assert not health()['config_ok']



# Process-local completion counts; metadata only, no input/result retention.
_COUNTS = {}
_STATS_LOCK = threading.RLock()


def _count(module, ok):
    if not isinstance(module, str) or module not in ROUTES or module in ('health', 'stats', 'version'):
        return
    with _STATS_LOCK:
        row = _COUNTS.setdefault(module, {'attempts': 0, 'succeeded': 0, 'failed': 0})
        row['attempts'] += 1
        row['succeeded' if ok else 'failed'] += 1


def stats():
    """Counts since this process imported core; no disk or cross-process totals.

    Includes failed/disabled calls to known modules, excludes unknown names and
    introspection routes (health/stats/version). Returns detached snapshots.
    """
    with _STATS_LOCK:
        return {'scope': 'process', 'modules': {name: dict(row) for name, row in sorted(_COUNTS.items())}}


ROUTES['stats'] = stats


def stats_selftest():
    with patch(__name__ + '._COUNTS', {}):
        run('language', text='one')
        run('language', text='two')
        try:
            run('language')
        except TypeError:
            pass
        snapshot = run('stats')
        assert snapshot['modules']['language'] == {'attempts': 3, 'succeeded': 2, 'failed': 1}
        snapshot['modules']['language']['attempts'] = 999
        assert stats()['modules']['language']['attempts'] == 3
        assert 'stats' not in stats()['modules']
        try:
            run('unknown')
        except ValueError:
            pass
        assert 'unknown' not in stats()['modules']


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
    with tempfile.TemporaryDirectory() as tmp:
        with patch.dict(os.environ, {'VAZIR_CORE_LOG': str(Path(tmp) / 'test.log')}, clear=True):
            stats_selftest()
            hooks_selftest()
            health_selftest()
            errors_selftest()
            logging_selftest()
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
    except Exception as exc:
        parser.error(str(exc))




if __name__ == '__main__':
    main()
