"""Vazir CORE v9: explicit compatible routes, offline stdlib orchestration.
Usage: python3 skills/vazir/vazir.py language '{"text":"नमस्ते"}'
       python3 skills/vazir/vazir.py haath '{"command":"copy","source":"a.txt","destination":"b.txt"}'
       python3 skills/vazir/vazir.py version  # one-line versions/router status
       python3 skills/vazir/vazir.py health   # loaded/loadable, not engine readiness
       python3 skills/vazir/vazir.py stats    # process-local completion counts
       python3 skills/vazir/vazir.py --test
Python API: run(module, **kwargs); existing six routes and attributes preserved.
Inputs: module plus JSON object; new module command names are in COMMANDS.
Outputs: JSON, except version's single text line. Errors: Roman Urdu, nonzero CLI
exit; Python retains TypeError/ValueError/KeyError/OSError categories, otherwise
RuntimeError. A broken optional module is omitted, not imported as a command.
Core adds no third-party dependencies or internet calls. Explicit components
retain their own opt-in networking/local-runtime requirements: Talash fetches,
Dimaag defaults off, Connecter defaults offline; OCR/audio/media need local tools.
No automatic retries. Connector options are explicit booleans; approved defaults
remain unchanged. Example: connecter {"command":"github-repos"} stays offline.
Connector commands: platform-method with hyphens; options holds constructor flags.
Multi-post targets: {label:{platform,options,fields}}; requires approved=true.
Dimaag reply keeps one process-local instance/context, configured on first reply;
clear-context erases it. Plugin operations execute TRUSTED local code, not a sandbox.
CLI run takes argv:[text,...] and captures code/output/error. API serve starts a
blocking local server only when explicitly requested; tests never bind sockets.
Env: VAZIR_CORE_DISABLED=name,name; VAZIR_CORE_<NAME>_ENABLED=on/off.
VAZIR_CORE_LOG selects JSONL metadata file (default ~/.vazir/core.log);
VAZIR_CORE_LOG_LINES caps retention (default 200, max 10000). Best effort,
single-writer; args, results, credentials and exception text are never logged.
Commands may write their explicit outputs and the metadata log. Imports neither
create files nor invoke commands, hooks, plugin code, external engines or servers.
Hooks: register_hook('before'/'after', callback), unregister_hook(stage, callback).
Callbacks get module/command/ok only; failures are isolated, recursion suppressed.
Stats reset on process restart; they are not durable cross-process totals.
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


# Failed-import proxies isolate broken legacy components.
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


def command_route(_module, command=None, **kwargs):
    name = _module
    command = command or {'kaan': 'transcribe', 'chor': 'analyze',
                          'talash': 'fetch', 'dimaag': 'reply', 'connecter': 'status',
                          'cli': 'help', 'plugin': 'list', 'api': 'skills'}.get(name)
    if command not in COMMANDS[name]:
        raise ValueError('Ghalat command: ' + str(command))
    target = load_module(name)
    if name in LATE_COMMANDS:
        return _late_dispatch(name, command, target, kwargs)
    if name == 'chor' and command == 'report':
        return target.style_report(target.analyze_video(**kwargs))
    return getattr(target, COMMANDS[name][command])(**kwargs)


for _name in COMMANDS:
    ROUTES[_name] = functools.partial(command_route, _name)


def router_selftest():
    from types import SimpleNamespace
    for name, commands in COMMANDS.items():
        if name in LATE_COMMANDS:
            continue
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
    if module in ('health', 'stats', 'version'):
        return ROUTES[module](**kwargs)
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



# CORE v9 discovers only installed, complete public adapters, never guesses code.
_CONNECTOR_CLASSES = {'youtube': 'YouTube', 'telegram': 'Telegram',
                      'tiktok': 'TikTok', 'meta': 'Meta', 'x': 'X',
                      'gmail': 'Gmail', 'github': 'GitHub'}
_CONNECTOR_METHODS = {
    'youtube': ('stats', 'latest_videos', 'comments', 'upload'),
    'telegram': ('send', 'read'), 'tiktok': ('post', 'status'),
    'meta': ('facebook', 'instagram', 'post'), 'x': ('post',),
    'gmail': ('read', 'send', 'reply'),
    'github': ('repos', 'deploy_status', 'actions_stats'),
}
LATE_COMMANDS = {
    'dimaag': {'decide': 'decide_skill', 'reply': 'Dimaag', 'clear-context': 'Dimaag'},
    'connecter': dict({'status': 'Connector', 'multi-post': 'multi_post'}, **{
        platform + '-' + method.replace('_', '-'): _CONNECTOR_CLASSES[platform]
        for platform, methods in _CONNECTOR_METHODS.items() for method in methods}),
    'cli': {'help': 'help_list', 'run': 'main'},
    'plugin': {'install': 'install_plugin', 'list': 'list_plugins',
               'uninstall': 'uninstall_plugin', 'run': 'run_plugin'},
    'api': {'skills': 'list_skills', 'docs': 'docs', 'call': 'call_skill', 'serve': 'serve'},
}
_LATE_STATUS = {}
_BRAIN = None


def _register_late_modules():
    for name, commands in LATE_COMMANDS.items():
        ROUTES.pop(name, None)
        COMMANDS.pop(name, None)
        try:
            target = load_module(name)
            if not all(callable(getattr(target, fn, None)) for fn in commands.values()):
                raise ValueError('incomplete')
            if name == 'dimaag' and not all(callable(getattr(target.Dimaag, m, None))
                                            for m in ('reply', 'clear_context')):
                raise ValueError('incomplete')
            if name == 'connecter':
                for platform, methods in _CONNECTOR_METHODS.items():
                    cls = getattr(target, _CONNECTOR_CLASSES[platform])
                    if not all(callable(getattr(cls, method, None)) for method in methods + ('test_connection',)):
                        raise ValueError('incomplete')
            COMMANDS[name] = dict(commands)
            ROUTES[name] = functools.partial(command_route, name)
            _LATE_STATUS[name] = 'ready'
        except Exception:
            _LATE_STATUS[name] = 'missing-or-incomplete'


def _adapter(target, platform, options=None):
    if platform not in _CONNECTOR_CLASSES:
        raise ValueError('Platform ghalat hai.')
    options = {} if options is None else options
    allowed = {'online', 'enabled', 'free_access', 'standard_tier', 'app_approved'}
    if not isinstance(options, dict) or set(options) - allowed or any(type(v) is not bool for v in options.values()):
        raise ValueError('Adapter options sirf wazeh boolean flags hon.')
    return getattr(target, _CONNECTOR_CLASSES[platform])(**options)


def _late_dispatch(name, command, target, kwargs):
    global _BRAIN
    if name == 'dimaag':
        if command == 'decide':
            return target.decide_skill(**kwargs)
        if _BRAIN is None:
            _BRAIN = target.Dimaag()
        if command == 'clear-context':
            if kwargs:
                raise TypeError('clear-context ke arguments nahi hain')
            _BRAIN.clear_context()
            return {'cleared': True}
        return _BRAIN.reply(**kwargs)
    if name == 'connecter':
        kwargs = dict(kwargs)
        if 'approved' in kwargs and type(kwargs['approved']) is not bool:
            raise ValueError('approved boolean hona chahiye')
        if command == 'multi-post':
            targets = kwargs.pop('targets')
            if not isinstance(targets, dict) or not 1 <= len(targets) <= 8:
                raise ValueError('Targets ghalat hain.')
            plan = {}
            for label, row in targets.items():
                if not isinstance(row, dict) or set(row) - {'platform', 'options', 'fields'}:
                    raise ValueError('Target adhura hai.')
                fields = row.get('fields', {})
                if not isinstance(fields, dict):
                    raise ValueError('Target fields object hon.')
                plan[label] = (_adapter(target, row['platform'], row.get('options')), fields)
            return target.multi_post(targets=plan, **kwargs)
        options = kwargs.pop('options', None)
        if command == 'status':
            platform = kwargs.pop('platform', 'github')
            if kwargs:
                raise TypeError('Status arguments ghalat hain.')
            return _adapter(target, platform, options).test_connection()
        platform, method = command.split('-', 1)
        return getattr(_adapter(target, platform, options), method.replace('-', '_'))(**kwargs)
    if name == 'cli' and command == 'run':
        from contextlib import redirect_stdout, redirect_stderr
        from io import StringIO
        argv = kwargs.pop('argv', None)
        if kwargs or not isinstance(argv, list) or not all(isinstance(v, str) for v in argv):
            raise ValueError('CLI argv text ki list ho.')
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            try:
                status = target.main(argv)
            except SystemExit as exc:
                status = exc.code
        return {'code': status or 0, 'output': out.getvalue(), 'error': err.getvalue()}
    return getattr(target, LATE_COMMANDS[name][command])(**kwargs)


def version():
    try:
        enabled, state = config(), 'ok'
    except ValueError:
        enabled, state = {}, 'invalid'
    routes = ','.join(name + ':' + ('on' if enabled.get(name) else 'off') for name in sorted(ROUTES))
    late = ','.join(name + ':' + state for name, state in sorted(_LATE_STATUS.items()))
    return 'Vazir CORE v2-v9 | config=' + state + ' | router=' + routes + ' | modules=' + late


ROUTES['version'] = version
_register_late_modules()


def late_selftest():
    from types import SimpleNamespace
    assert all(_LATE_STATUS.get(name) in ('ready', 'missing-or-incomplete') for name in LATE_COMMANDS)
    # Every ready plain function and class adapter is dispatched under mocks.
    for name in tuple(LATE_COMMANDS):
        if name not in ROUTES:
            continue
        for command, function in LATE_COMMANDS[name].items():
            fake = SimpleNamespace(**{function: lambda **kw: kw})
            if name == 'dimaag' and command != 'decide':
                brain = SimpleNamespace(reply=lambda **kw: kw, clear_context=lambda: None)
                with patch(__name__ + '._BRAIN', brain), patch(__name__ + '.load_module', return_value=fake):
                    if command == 'reply':
                        assert run(name, command=command, question='hello') == {'question': 'hello'}
                    else:
                        assert run(name, command=command) == {'cleared': True}
            elif name == 'connecter' and command == 'multi-post':
                fake.multi_post = lambda **kw: {'labels': sorted(kw['targets'])}
                with patch(__name__ + '._adapter', return_value=object()), patch(__name__ + '.load_module', return_value=fake):
                    assert run(name, command=command, text='hello', approved=False,
                               targets={'one': {'platform': 'telegram'}}) == {'labels': ['one']}
            elif name == 'connecter':
                method = 'test_connection' if command == 'status' else command.split('-', 1)[1].replace('-', '_')
                adapter = SimpleNamespace(**{method: lambda **kw: kw})
                with patch(__name__ + '._adapter', return_value=adapter), patch(__name__ + '.load_module', return_value=fake):
                    assert run(name, command=command) == {}
            elif name == 'cli' and command == 'run':
                fake.main = lambda argv: 0
                with patch(__name__ + '.load_module', return_value=fake):
                    assert run(name, command=command, argv=['--help'])['code'] == 0
            else:
                with patch(__name__ + '.load_module', return_value=fake):
                    assert run(name, command=command, marker='messy') == {'marker': 'messy'}
        try:
            run(name, command='not-a-command')
        except ValueError:
            pass
        else:
            raise AssertionError('unknown late command accepted')
    with patch.dict(ROUTES), patch.dict(COMMANDS), patch.dict(_LATE_STATUS):
        with patch(__name__ + '.load_module', side_effect=ImportError('missing')):
            _register_late_modules()
        assert all(name not in ROUTES and _LATE_STATUS[name] == 'missing-or-incomplete' for name in LATE_COMMANDS)
        assert run('language', text='missing optional modules are isolated')
    assert len(run('version').splitlines()) == 1
    assert 'CORE v2-v9' in run('version')
    if 'connecter' in ROUTES:
        assert not run('connecter', command='github-repos')['ok']  # offline by default
        try:
            run('connecter', command='github-repos', options={'online': 'false'})
        except ValueError:
            pass
        else:
            raise AssertionError('ambiguous online flag accepted')
    if 'plugin' in ROUTES:
        with tempfile.TemporaryDirectory() as tmp:
            assert run('plugin', command='list', directory=tmp) == []
    if 'dimaag' in ROUTES:
        assert isinstance(run('dimaag', command='decide', question='remember this'), dict)
        with patch(__name__ + '._BRAIN', None):
            assert isinstance(run('dimaag', question='hello'), dict)
            assert run('dimaag', command='clear-context')['cleared']
    if 'api' in ROUTES:
        assert run('api', command='call', payload={'module': 'language', 'command': 'analyze',
                                                 'args': {'text': 'kaise ho'}})
    if 'cli' in ROUTES:
        with patch.dict(os.environ, {'VAZIR_CLI_HISTORY_LIMIT': '0'}):
            assert run('cli', command='run', argv=['language', 'analyze', 'kaise', 'ho'])['code'] == 0
    if 'plugin' in ROUTES:
        with tempfile.TemporaryDirectory() as tmp:
            source, directory = Path(tmp) / 'test_plugin.py', Path(tmp) / 'installed'
            source.write_text("NAME='core-test'\nDESCRIPTION='Offline test'\ndef run(text):\n    return text.strip()\n", encoding='utf-8')
            run('plugin', command='install', source=str(source), directory=str(directory))
            assert run('plugin', command='run', name='core-test', text=' hello ', directory=str(directory)) == 'hello'
            run('plugin', command='uninstall', reference='core-test', directory=str(directory))
            assert run('plugin', command='list', directory=str(directory)) == []
    assert health()['ok']
    assert callable(vars(language).get('analyze'))  # legacy API introspection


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
            core_cli_selftest()
            late_selftest()
            stats_selftest()
            hooks_selftest()
            health_selftest()
            errors_selftest()
            logging_selftest()
            config_selftest()
            _selftest()



def core_cli_selftest():
    from contextlib import redirect_stdout, redirect_stderr
    from io import StringIO
    with patch.object(sys, 'argv', ['vazir.py', 'version']), redirect_stdout(StringIO()) as out:
        main()
    assert len(out.getvalue().splitlines()) == 1 and out.getvalue().startswith('Vazir CORE v2-v9')
    for argv in (['language'], ['language', '{'], ['language', '[]'], ['language', '{}']):
        with patch.object(sys, 'argv', ['vazir.py'] + argv), redirect_stderr(StringIO()) as err:
            try:
                main()
            except SystemExit as exc:
                assert exc.code == 2 and 'Traceback' not in err.getvalue()
            else:
                raise AssertionError('incomplete CLI request accepted')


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
        if args.module is None:
            raise ValueError('Module aur JSON request dein.')
        if args.request is None and args.module in ('health', 'stats', 'version'):
            payload = {}
        elif args.request is None:
            raise ValueError('Module aur JSON request dein.')
        else:
            payload = json.loads(args.request)
        if not isinstance(payload, dict):
            raise ValueError('request must be a JSON object')
        result = run(args.module, **payload)
        print(result if args.module == 'version' else json.dumps(result, ensure_ascii=False))
    except Exception as exc:
        parser.error(str(exc))




if __name__ == '__main__':
    main()
