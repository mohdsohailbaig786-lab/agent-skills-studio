"""Optional Dimaag v4: default-off companion, never replaces Vazir core.
Usage: python3 skills/vazir/dimaag/vazir_dimaag.py 'hello'; --test
Context: per-instance RAM only, last VAZIR_DIMAAG_CONTEXT_LINES messages
(default 6, clamped 0..40; 0 disables). Each stored message is one line,
up to 512 characters; clear_context() erases it. Opt-in sends history too.
Input: question string; env VAZIR_DIMAAG_ENABLED=1 opts in (default off).
API: Dimaag(enabled=None, core=None).reply(question). Pass the caller's
existing rule responder as core(question); its result is preserved unchanged.
Output: JSON source/answer/status; invalid or incomplete questions raise
ValueError. No files or third-party dependencies. Network only when explicitly enabled;
OPENROUTER_API_KEY from env, VAZIR_DIMAAG_MODEL defaults to openrouter/free.
VAZIR_DIMAAG_MODELS optionally lists 1-3 comma-separated free model routes.
Default: free router, Llama 3.2 3B :free, Gemma 3 4B :free (availability varies).
Each route is tried once in order; all failures fall back to core.
Only :free IDs or openrouter/free; no paid fallback or plugins. Model availability
and free quotas vary; no key/network/valid response means core fallback.
Opt-in sends question to OpenRouter; selftests mock all external calls.
Without an installed responder the offline rule asks for an explicit module;
this companion never executes guessed actions or changes vazir.py.
"""
import argparse
import json
import os
import re
from urllib import request

VERSION = 4


def core_rules(question):
    return 'Vazir core: choose an explicit module and supply its required JSON fields.'


def switch(value):
    return value is True or (isinstance(value, str) and value.strip().lower() in ('1', 'true', 'yes', 'on'))


class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError('redirect refused')


def free_model(model):
    return isinstance(model, str) and bool(re.fullmatch(r'[A-Za-z0-9_.:/-]{1,160}', model)) and (model.endswith(':free') or model == 'openrouter/free')


def send(model, messages):
    # Verified free-only policy: https://openrouter.ai/docs/guides/routing/model-variants/free
    # No paid models, plugins, tools, alternate hosts, redirects or add-ons.
    if not free_model(model):
        raise ValueError('only free model IDs allowed')
    key = os.environ.get('OPENROUTER_API_KEY', '').strip()
    if not key:
        raise ValueError('OPENROUTER_API_KEY missing')
    payload = {'model': model, 'messages': messages, 'max_tokens': 256, 'plugins': []}
    req = request.Request('https://openrouter.ai/api/v1/chat/completions',
                          data=json.dumps(payload).encode('utf-8'),
                          headers={'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'})
    with request.build_opener(NoRedirect()).open(req, timeout=8) as response:
        data = response.read(65537)
    if len(data) > 65536:
        raise ValueError('response too large')
    value = json.loads(data)['choices'][0]['message']['content']
    if not isinstance(value, str) or not value.strip() or len(value) > 16000:
        raise ValueError('invalid reply')
    return value.strip()


def models():
    raw = os.environ.get('VAZIR_DIMAAG_MODELS')
    if raw is None:
        raw = os.environ.get('VAZIR_DIMAAG_MODEL', 'openrouter/free') + ',meta-llama/llama-3.2-3b-instruct:free,google/gemma-3-4b-it:free'
    selected = [part.strip() for part in raw.split(',')]
    if not 1 <= len(selected) <= 3 or not all(free_model(part) for part in selected):
        raise ValueError('configure one to three free model IDs')
    return list(dict.fromkeys(selected))


def context_lines():
    raw = os.environ.get('VAZIR_DIMAAG_CONTEXT_LINES', '6')
    try:
        value = int(raw)
    except (ValueError, TypeError):
        return 6
    return max(0, min(40, value))


class Dimaag:
    def __init__(self, enabled=None, core=None):
        self.enabled = switch(os.environ.get('VAZIR_DIMAAG_ENABLED', '') if enabled is None else enabled)
        self._history = []
        self.core = core if core is not None else core_rules
        if not callable(self.core):
            raise ValueError('core must be callable')

    def clear_context(self):
        self._history.clear()

    def _finish(self, question, result):
        limit = context_lines()
        if self.enabled and limit:
            answer = result['answer']
            if not isinstance(answer, str):
                answer = '[core rules response]'
            for role, content in (('user', question), ('assistant', answer)):
                self._history.append({'role': role, 'content': ' '.join(content.splitlines())[:512]})
            self._history[:] = self._history[-limit:]
        else:
            self.clear_context()
        return result

    def reply(self, question):
        if not isinstance(question, str) or not question.strip() or len(question) > 8000:
            raise ValueError('question must be nonblank text of at most 8000 characters')
        question = question.strip()
        limit = context_lines()
        self._history[:] = self._history[-limit:] if self.enabled and limit else []
        messages = [dict(item) for item in self._history] + [{'role': 'user', 'content': question}]
        status = 'Dimaag off: core rules' if not self.enabled else 'No optional API configured: core rules'
        if self.enabled:
            if not os.environ.get('OPENROUTER_API_KEY', '').strip():
                status = 'OPENROUTER_API_KEY missing: core rules'
            else:
                try:
                    routes = models()
                except ValueError:
                    routes = []
                for model in routes:
                    try:
                        answer = send(model, messages)
                        return self._finish(question, {'source': 'llm', 'answer': answer, 'status': 'optional free API', 'model': model})
                    except Exception:
                        # Continue without logging private exceptions or making a paid call.
                        continue
                status = 'All free routes unavailable or invalid: core rules'
        return self._finish(question, {'source': 'core', 'answer': self.core(question), 'status': status})


def switch_selftest():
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


def api_selftest():
    import sys
    from unittest.mock import patch, MagicMock
    module = sys.modules[__name__]
    with patch.dict(os.environ, {}, clear=True), patch.object(module, 'send') as mocked:
        assert 'missing' in Dimaag(True).reply('hello')['status']
        mocked.assert_not_called()
    env = {'OPENROUTER_API_KEY': 'mock-not-a-secret'}
    with patch.dict(os.environ, env, clear=True), patch.object(module, 'send', return_value='test reply') as mocked:
        assert Dimaag(True).reply(' hi ')['answer'] == 'test reply'
        assert mocked.call_args.args[1] == [{'role': 'user', 'content': 'hi'}]
        mocked.reset_mock()
        Dimaag(False).reply('no network')
        mocked.assert_not_called()
    with patch.dict(os.environ, env, clear=True), patch.object(module, 'send', side_effect=OSError('private detail')):
        result = Dimaag(True).reply('test')
        assert result['source'] == 'core' and 'private detail' not in str(result)
    for model in ('paid/model', '', None, 'x:free?plugins=paid', 'x:free\n'):
        assert not free_model(model)
    assert free_model('example/model:free') and free_model('openrouter/free')
    with patch.dict(os.environ, env, clear=True), patch.object(request, 'build_opener') as build:
        response = build.return_value.open.return_value.__enter__.return_value
        response.read.return_value = b'{"choices":[{"message":{"content":" ok "}}]}'
        assert send('openrouter/free', [{'role': 'user', 'content': 'hi'}]) == 'ok'
        req = build.return_value.open.call_args.args[0]
        payload = json.loads(req.data)
        assert payload['model'] == 'openrouter/free' and payload['plugins'] == []
        assert build.return_value.open.call_args.kwargs['timeout'] == 8
        for data in (b'{}', b'not json', b'{"choices":[]}', b'{"choices":[{"message":{"content":" "}}]}', b'x' * 65537):
            response.read.return_value = data
            try:
                send('openrouter/free', [])
            except (ValueError, KeyError, IndexError, TypeError):
                pass
            else:
                raise AssertionError('expected invalid response')
        build.reset_mock()
        try:
            send('paid/model', [])
        except ValueError:
            pass
        else:
            raise AssertionError('paid route accepted')
        build.assert_not_called()
    try:
        NoRedirect().redirect_request(None, None, 302, '', {}, 'https://example.com')
    except ValueError:
        pass
    else:
        raise AssertionError('redirect accepted')


def chain_selftest():
    import sys
    from unittest.mock import patch
    routes = 'test/one:free,test/two:free,test/three:free'
    env = {'OPENROUTER_API_KEY': 'mock', 'VAZIR_DIMAAG_MODELS': routes}
    with patch.dict(os.environ, env, clear=True):
        for failures in (0, 1, 2):
            effects = [OSError('unavailable')] * failures + ['answer']
            with patch.object(sys.modules[__name__], 'send', side_effect=effects) as mocked:
                result = Dimaag(True).reply('hi')
                assert result['source'] == 'llm' and mocked.call_count == failures + 1
                assert result['model'] == routes.split(',')[failures]
        with patch.object(sys.modules[__name__], 'send', side_effect=TimeoutError('private')) as mocked:
            assert Dimaag(True).reply('hi')['source'] == 'core'
            assert [call.args[0] for call in mocked.call_args_list] == routes.split(',')
        for bad in ('', 'paid/model', 'a:free,,b:free', ','.join(['a:free'] * 4)):
            with patch.dict(os.environ, {'VAZIR_DIMAAG_MODELS': bad}), patch.object(sys.modules[__name__], 'send') as mocked:
                assert Dimaag(True).reply('hi')['source'] == 'core'
                mocked.assert_not_called()
        with patch.dict(os.environ, {'VAZIR_DIMAAG_MODELS': 'a:free,a:free,b:free'}):
            assert models() == ['a:free', 'b:free']


def context_selftest():
    import sys
    from unittest.mock import patch
    env = {'OPENROUTER_API_KEY': 'mock', 'VAZIR_DIMAAG_CONTEXT_LINES': '2'}
    with patch.dict(os.environ, env, clear=True), patch.object(sys.modules[__name__], 'send', return_value='hello\nfriend') as mocked:
        brain = Dimaag(True)
        brain.reply('my name is A')
        brain.reply('what is my name?')
        messages = mocked.call_args.args[1]
        assert messages[0]['content'] == 'my name is A'
        assert messages[1]['content'] == 'hello friend'
        assert messages[2]['content'] == 'what is my name?'
        assert len(brain._history) == 2 and not Dimaag(True)._history
        brain.reply('x' * 8000)
        assert all(len(item['content']) <= 512 for item in brain._history)
        brain.clear_context()
        assert brain._history == []
        with patch.dict(os.environ, {'VAZIR_DIMAAG_CONTEXT_LINES': '0'}):
            brain.reply('no history')
            assert not brain._history
        brain.reply('retained')
        brain.enabled = False
        brain.reply('off')
        assert not brain._history
    for raw, expected in (('broken', 6), ('-2', 0), ('999', 40), ('0', 0)):
        with patch.dict(os.environ, {'VAZIR_DIMAAG_CONTEXT_LINES': raw}):
            assert context_lines() == expected
    with patch.dict(os.environ, {}, clear=True):
        brain = Dimaag(True)
        assert brain.reply('offline context')['source'] == 'core'
        assert len(brain._history) == 2


def selftest():
    from unittest.mock import patch
    with patch.dict(os.environ, {}, clear=True):
        switch_selftest()
        api_selftest()
        chain_selftest()
        context_selftest()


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
