"""Join hard-wrapped lines while retaining paragraph breaks; not sentence segmentation.
Usage: python3 skills/shaheen/unwrap_text.py --test
Library: from skills.shaheen.unwrap_text import unwrap_text
Inputs: see the function signature/docstring below. Outputs: returned text/list.
Failures: invalid types raise TypeError/AttributeError; invalid limits raise ValueError.
No network, dependencies, file writes or import side effects. Tests are offline.
"""
# Source: https://github.com/mahmoud/boltons
# Upstream commit: d31d821d56c8f7756af9c30a864077f2e5855321
# Upstream file: boltons/strutils.py (unwrap_text)
# SPDX-License-Identifier: BSD-3-Clause
# Adaptation: standalone extraction, usage and deterministic selftests.
# Copyright (c) 2013, Mahmoud Hashemi
# 
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions are
# met:
# 
#     * Redistributions of source code must retain the above copyright
#       notice, this list of conditions and the following disclaimer.
# 
#     * Redistributions in binary form must reproduce the above
#       copyright notice, this list of conditions and the following
#       disclaimer in the documentation and/or other materials provided
#       with the distribution.
# 
#     * The names of the contributors may not be used to endorse or
#       promote products derived from this software without specific
#       prior written permission.
# 
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
# "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
# LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR
# A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT
# OWNER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL,
# SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT
# LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE,
# DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY
# THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
# (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
# OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
# 
import re
import typing

def unwrap_text(text, ending='\n\n'):
    r"""
    Unwrap text, the natural complement to :func:`textwrap.wrap`.

    >>> text = "Short \n lines  \nwrapped\nsmall.\n\nAnother\nparagraph."
    >>> unwrap_text(text)
    'Short lines wrapped small.\n\nAnother paragraph.'

    Args:
       text: A string to unwrap.
       ending (str): The string to join all unwrapped paragraphs
          by. Pass ``None`` to get the list. Defaults to '\n\n' for
          compatibility with Markdown and RST.

    """
    all_grafs = []
    cur_graf = []
    for line in text.splitlines():
        line = line.strip()
        if line:
            cur_graf.append(line)
        else:
            all_grafs.append(' '.join(cur_graf))
            cur_graf = []
    if cur_graf:
        all_grafs.append(' '.join(cur_graf))
    if ending is None:
        return all_grafs
    return ending.join(all_grafs)


def selftest():
    assert unwrap_text('one\ntwo') == 'one two'  # normal
    assert unwrap_text('  one  \n two\n\nthree ') == 'one two\n\nthree'  # messy
    assert unwrap_text('') == ''  # incomplete
    assert unwrap_text('one\ntwo', ending=None) == ['one two']
    try:
        unwrap_text(None)
    except AttributeError:
        pass
    else:
        raise AssertionError('invalid input accepted')
    print('unwrap_text: PASS (normal, messy, incomplete, failure)')

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
    else:
        parser.print_help()
      
