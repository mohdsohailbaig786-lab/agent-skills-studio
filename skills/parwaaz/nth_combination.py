"""Select a lexicographic combination by zero-based position, without enumeration.

Usage: python3 nth_combination.py '{"values":[10,20,30,40],"size":2,"index":4}'
Inputs: JSON object with values, size, index; vectors have 1–64 integers, each
with absolute value at most 10**9. Output: JSON integer or array.
Invalid/incomplete inputs exit 2. Standard library only; no network.
Run with --test for offline self-tests.
"""
# Adapted from https://github.com/more-itertools/more-itertools
# Upstream commit: a49d0c5db3087f8788b0c0c9cf11769e1240850d
# MIT; Copyright (c) 2012 Erik Rose. License: https://github.com/more-itertools/more-itertools/blob/a49d0c5db3087f8788b0c0c9cf11769e1240850d/LICENSE
# Permission is hereby granted, free of charge, to any person obtaining a copy of
# this software and associated documentation files (the "Software"), to deal in
# the Software without restriction, including without limitation the rights to
# use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies
# of the Software, and to permit persons to whom the Software is furnished to do
# so, subject to the following conditions:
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

import json
import sys


def integer(value):
    if type(value) is not int or abs(value)>10**9:
        raise ValueError('bounded integer required')
    return value


def vector(values):
    if not isinstance(values,list) or not 1<=len(values)<=64:
        raise ValueError('expected 1 to 64 integers')
    return [integer(value) for value in values]


def solve(data):
    if not isinstance(data,dict) or not all(key in data for key in ["values","size","index"]):
        raise ValueError('missing required fields')
    from math import comb
    values=vector(data["values"]); size=integer(data["size"]); index=integer(data["index"])
    n=len(values)
    if not 0<=size<=n or not 0<=index<comb(n,size): raise ValueError("invalid size or index")
    result=[]
    for i,x in enumerate(values):
        if not size: break
        count=comb(n-i-1,size-1)
        if index<count:
            result.append(x); size-=1
        else: index-=count
    return result


def selftest():
    assert solve({"values":[10,20,30,40],"size":2,"index":4}) == [20,40], 'normal'
    assert solve({"values":[2,2,-1],"size":0,"index":0}) == [], 'messy'
    try:
        solve({})
    except ValueError:
        pass
    else:
        raise AssertionError('adhura input accepted')


if __name__ == '__main__':
    if sys.argv[1:] == ['--test']:
        selftest()
        print('PASS')
    else:
        try:
            if len(sys.argv)!=2 or len(sys.argv[1])>200000:
                raise ValueError('expected one bounded JSON argument')
            print(json.dumps(solve(json.loads(sys.argv[1]))))
        except (ValueError, RecursionError) as error:
            print(error,file=sys.stderr)
            sys.exit(2)
