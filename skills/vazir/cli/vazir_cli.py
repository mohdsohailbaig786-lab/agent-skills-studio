"""Vazir CLI v2: explicit offline module commands, never inferred actions.
Usage: python3 skills/vazir/cli/vazir_cli.py language analyze kaise ho
       python3 skills/vazir/cli/vazir_cli.py memory save yaad --path /tmp/memory.json
       python3 skills/vazir/cli/vazir_cli.py planner plan bana
       python3 skills/vazir/cli/vazir_cli.py --test
Inputs: module, its allowlisted command, text/path arguments. Output: UTF-8 JSON.
Failures: argparse usage errors or module failures exit 2 on stderr, no traceback.
Offline, stdlib-only wrapper; no shell, network, model download or dynamic eval.
Voice/OCR/Kaan/Chor may need their existing local optional runtimes for real use.
Only explicit memory/media/file commands write files; memory is plaintext,
single-writer. Default memory: ~/.vazir/memory.json, category conversations,
key note (save overwrites it); pass --key to keep separate notes.
This small CLI exposes the commands listed in COMMANDS, not every component API.
Talash html-text only parses supplied HTML; connecter status stays offline.
Imports are lazy; importing this file does not import or run any component.
"""
import argparse
import contextlib
import importlib
import io
import json
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

VERSION = 2
ROUTED = ('language', 'planner', 'memory', 'knowledge', 'voice', 'vision')
COMMANDS = {
    'language': {'analyze': 'text', 'romanize': 'text', 'intent': 'text'},
    'planner': {'plan': 'text'},
    'memory': {'save': 'text', 'recall': '', 'forget': ''},
    'knowledge': {'search': 'search'},
    'voice': {'speak': 'text'},
    'vision': {'analyze': 'path'},
    'talash': {'html-text': 'text'},
    'dimaag': {'decide-skill': 'text'},
    'connecter': {'status': ''},
    'kaan': {'transcribe': 'path', 'echo': 'pair'},
    'chor': {'analyze': 'path', 'report': 'path'},
    'haath': {'copy': 'pair', 'move': 'pair', 'rename': 'pair'},
}


def load_module(name):
    if name not in COMMANDS:
        raise ValueError('anjaan module')
    root = str(Path(__file__).resolve().parents[3])
    added = root not in sys.path
    if added:
        sys.path.insert(0, root)
    try:
        if name in ROUTED:
            router = importlib.import_module('skills.vazir.vazir')
            return getattr(router, name)
        return importlib.import_module('skills.vazir.' + name + '.vazir_' + name)
    finally:
        if added:
            sys.path.remove(root)


def help_list():
    lines = ['Dastiyab modules aur is CLI ke commands:']
    for module, commands in COMMANDS.items():
        lines.append('  ' + module + ': ' + ', '.join(commands))
    lines += ['', 'Tareeqa: python vazir_cli.py <module> <command> [args]',
              'Misaal: language analyze kaise ho',
              'Misaal: planner plan bana',
              'Misaal: memory save yaad --key meri-note',
              'Command ki tafseel: <module> <command> --help',
              'Talash sirf diya hua HTML saaf karta hai; internet band hai.',
              'Kaan, vision aur media ke liye local runtime alag se chahiye.']
    return '\n'.join(lines)


class RomanParser(argparse.ArgumentParser):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault('description', 'Vazir: apna module aur usi ka command chuno.')
        kwargs.setdefault('epilog', help_list())
        kwargs.setdefault('formatter_class', argparse.RawTextHelpFormatter)
        kwargs.setdefault('allow_abbrev', False)
        super().__init__(*args, **kwargs)
        self._positionals.title = 'Zaroori hisse'
        self._optionals.title = 'Ikhtiyari flags'
        self._actions[0].help = 'yeh madad dikhao aur band karo'

    def format_help(self):
        return super().format_help().replace('usage:', 'Tareeqa:')


def build_parser():
    parser = RomanParser(description='Vazir: seedhe commands, bina internet.')
    parser.add_argument('--test', action='store_true')
    modules = parser.add_subparsers(dest='module')
    for name, commands in COMMANDS.items():
        module = modules.add_parser(name, allow_abbrev=False)
        subs = module.add_subparsers(dest='command')
        for command, shape in commands.items():
            sub = subs.add_parser(command, allow_abbrev=False)
            if shape == 'text':
                sub.add_argument('text', nargs='+')
            elif shape in ('path', 'pair', 'search'):
                sub.add_argument('path')
                if shape == 'pair':
                    sub.add_argument('output')
                if shape == 'search':
                    sub.add_argument('query', nargs='+')
                    sub.add_argument('--limit', type=int, default=5)
            if name == 'memory':
                sub.add_argument('--path', default=str(Path.home() / '.vazir' / 'memory.json'))
                sub.add_argument('--category', choices=('conversations', 'preferences', 'tasks'), default='conversations')
                sub.add_argument('--key', default='note')
            if name == 'voice':
                sub.add_argument('--output')
            if name == 'vision':
                sub.add_argument('--lang', default='eng')
            if name == 'kaan':
                sub.add_argument('--model')
                sub.add_argument('--language', choices=('en', 'hi', 'ur'), default='en')
    return parser


def dispatch(args):
    module = load_module(args.module)
    text = ' '.join(getattr(args, 'text', ())).strip()
    if hasattr(args, 'text') and not text:
        raise ValueError('matn khaali nahi ho sakta')
    name, command = args.module, args.command
    if name == 'language':
        return getattr(module, {'intent': 'detect_intent'}.get(command, command))(text)
    if name == 'planner':
        return module.plan(text)
    if name == 'memory':
        path = Path(args.path).expanduser()
        if command == 'save':
            path.parent.mkdir(parents=True, exist_ok=True)
        store = module.Memory(path)
        if command == 'save':
            return store.save(args.category, args.key, text)
        return getattr(store, command)(args.category, args.key)
    if name == 'knowledge':
        index = module.build_index(args.path)
        return {'hits': index.search(' '.join(args.query), args.limit), 'warnings': index.warnings}
    if name == 'voice':
        if args.output:
            module.write_wav(text, args.output)
            return {'path': args.output}
        return module.tokenize(text)
    if name == 'vision':
        return module.analyze(args.path, lang=args.lang)
    if name == 'talash':
        html = module._Text()
        html.feed(text)
        html.close()
        return {'text': html.text()}
    if name == 'dimaag':
        return module.decide_skill(text)
    if name == 'connecter':
        return module.GitHub(online=False, env={}).repos()
    if name == 'kaan':
        fields = dict(model=args.model, language=args.language)
        if command == 'echo':
            return module.listen_and_speak(args.path, args.output, **fields)
        return module.transcribe(args.path, **fields)
    if name == 'chor':
        result = module.analyze_video(args.path)
        return module.style_report(result) if command == 'report' else result
    return getattr(module, command)(args.path, args.output)


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.test:
        if args.module is not None:
            parser.error('--test ko akela chalao')
        selftest()
        print('Vazir CLI v%d selftests PASS' % VERSION)
        return 0
    if args.module is None or args.command is None:
        parser.print_help()
        return 0
    try:
        result = dispatch(args)
        print(json.dumps(result, ensure_ascii=False, allow_nan=False, default=str))
        return 0
    except Exception as exc:
        # Component exceptions remain local; never dump argv or environment.
        print('Ghalti: ' + type(exc).__name__ + ': command poora nahi hua; inputs aur local runtime jaancho.', file=sys.stderr)
        return 2


def selftest():
    parser = build_parser()
    for words in ([], ['--help'], ['language'], ['language', '--help'], ['memory', 'save', '--help']):
        with patch(__name__ + '.load_module', side_effect=AssertionError('help must not import skills')):
            with contextlib.redirect_stdout(io.StringIO()) as help_out:
                try:
                    code = main(words)
                    assert code == 0
                except SystemExit as exc:
                    assert exc.code == 0
        text = help_out.getvalue()
        assert 'Dastiyab modules' in text and 'Tareeqa:' in text
        for module, commands in COMMANDS.items():
            assert module in text
            assert all(command in text for command in commands)
    def run(words):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = main(words)
        assert code == 0, words
        return json.loads(out.getvalue())
    assert run(['language', 'analyze', '  kaise', 'ho?  '])
    assert run(['planner', 'plan', 'Draft;', 'Review'])
    assert isinstance(run(['language', 'romanize', 'دنیا']), str)
    with tempfile.TemporaryDirectory() as tmp:
        path = str(Path(tmp) / 'memory.json')
        run(['memory', 'save', 'yaad', '--path', path])
        assert run(['memory', 'recall', '--path', path]) == 'yaad'
        assert run(['memory', 'forget', '--path', path])
        Path(tmp, 'notes.txt').write_text('Refund policy', encoding='utf-8')
        assert run(['knowledge', 'search', tmp, 'refund'])['hits']
    assert run(['talash', 'html-text', '<b>Salam</b><script>bad()</script>'])['text'] == 'Salam'
    assert run(['dimaag', 'decide-skill', 'audio'])
    assert not run(['connecter', 'status'])['ok']
    for words in (['missing', 'analyze', 'x'], ['language', 'plan', 'x'],
                  ['language', 'analyze'], ['--test', 'memory', 'recall']):
        with contextlib.redirect_stderr(io.StringIO()):
            try:
                main(words)
            except SystemExit as exc:
                assert exc.code == 2
            else:
                raise AssertionError(words)
    for words in (['language', 'analyze', '   '], ['vision', 'analyze', '/no/such/file'],
                  ['kaan', 'transcribe', '/no/such/file']):
        with contextlib.redirect_stderr(io.StringIO()):
            assert main(words) == 2
    for name, commands in COMMANDS.items():
        for command, shape in commands.items():
            words = [name, command]
            if shape == 'text':
                words += ['kaise', 'ho']
            elif shape in ('path', 'pair', 'search'):
                words += ['input']
                if shape in ('pair', 'search'):
                    words += ['output']
            args = parser.parse_args(words)
            assert args.module == name and args.command == command
    with patch(__name__ + '.load_module', side_effect=RuntimeError('secret test value')):
        with contextlib.redirect_stderr(io.StringIO()) as err:
            assert main(['language', 'analyze', 'hi']) == 2
        assert 'secret test value' not in err.getvalue()


if __name__ == '__main__':
    sys.exit(main())
