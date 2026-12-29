"""Render underscore-delimited field labels, removing a trailing _id; not prose simplification.

Usage: python3 skills/shaheen/humanize.py TEXT (or --test).
Inputs: one string. Output: one JSON value. No implicit trimming or case folding
except the transformations explicitly implemented below. Non-string API inputs
raise TypeError; missing CLI arguments cause a usage error.
Network: none. Standard library only; import has no side effects.
Limitations: Unicode code points, not grapheme clusters; short inputs recommended.
Phonetic keys are heuristic, not identity evidence or language identification.
"""
# Source: https://github.com/jpvanhal/inflection
# Upstream: https://github.com/jpvanhal/inflection/blob/1d1699df2a988bc3038326d1663ee2510df33a69/inflection/__init__.py
# License: MIT. Adaptation: standalone CLI, strict string guard, offline tests;
# upstream algorithm retained; jellyfish deprecation warning omitted.
# Copyright (c) 2012-2026 Janne Vanhala (upstream module credit)
# Copyright (C) 2012-2020 Janne Vanhala (upstream LICENSE)
# 
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
# 
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
# 
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

import argparse
import json
import re

def _check_type(s):
    if not isinstance(s, str):
        raise TypeError('expected str')

def humanize(word: str) -> str:
    """
    Capitalize the first word and turn underscores into spaces and strip a
    trailing ``"_id"``, if any. Like :func:`titleize`, this is meant for
    creating pretty output.

    Examples::

        >>> humanize("employee_salary")
        'Employee salary'
        >>> humanize("author_id")
        'Author'

    """
    _check_type(word)
    word = re.sub(r"_id$", "", word)
    word = word.replace('_', ' ')
    word = re.sub(r"(?i)([a-z\d]*)", lambda m: m.group(1).lower(), word)
    word = re.sub(r"^\w", lambda m: m.group(0).upper(), word)
    return word

def selftest():
    assert humanize('employee_salary') == 'Employee salary', 'normal'
    assert humanize('AUTHOR_id') == 'Author', 'messy'
    assert humanize('') == '', 'incomplete'
    try:
        humanize(None)
    except TypeError:
        pass
    else:
        raise AssertionError('non-string input must fail')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    parser.add_argument('text', nargs='?')
    args = parser.parse_args()
    if args.test:
        selftest()
        print('PASS')
    elif args.text is None:
        parser.error('text is required unless --test is supplied')
    else:
        try:
            print(json.dumps(humanize(args.text), ensure_ascii=False))
        except (TypeError, ValueError) as error:
            parser.error(str(error))
