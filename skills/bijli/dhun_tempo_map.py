"""DHUN companion: beat-to-sample planning across explicit tempo changes.
Usage: python3 skills/bijli/dhun_tempo_map.py input.json
Example: {"tempo":[{"beat":0,"bpm":120},{"beat":4,"bpm":60}],
          "beats":[0,2,4,5],"sample_rate":1000}
Output: JSON events with beat, seconds and rounded sample; input order retained.
Each tempo applies from its beat until the next change. Integrates piecewise
constant BPM, NOT a tempo ramp, synthesizer, beat detector or audio resampler.
Independent half-up sample rounding avoids accumulating rounded beat lengths.
Inputs: 1..256 strictly increasing changes starting at beat 0, 1..1000 BPM;
0..4096 query beats in 0..1000000; integer sample_rate 1..384000.
Invalid/missing/nonfinite/boolean inputs, oversized JSON or I/O: stderr, exit 2.
--test runs deterministic offline selftest(). Stdlib only; no network, keys,
file writes or import-time I/O. Output timing uses binary floating arithmetic.
"""
import bisect
import json
import math
import sys


def number(value, low, high):
    if type(value) not in (int,float) or not low <= value <= high:
        raise ValueError('finite number outside bounds')
    return float(value)


def run(data):
    tempo, beats, rate = data['tempo'], data['beats'], data['sample_rate']
    if not isinstance(tempo,list) or not 1 <= len(tempo) <= 256:
        raise ValueError('tempo requires 1..256 changes')
    if not isinstance(beats,list) or len(beats) > 4096:
        raise ValueError('beats requires <=4096 queries')
    if type(rate) is not int or not 1 <= rate <= 384000:
        raise ValueError('integer sample_rate 1..384000 required')
    starts, bpms, times = [], [], []
    for change in tempo:
        if not isinstance(change,dict):
            raise ValueError('tempo change must be an object')
        beat = number(change['beat'],0,1000000)
        bpm = number(change['bpm'],1,1000)
        if (not starts and beat != 0) or (starts and beat <= starts[-1]):
            raise ValueError('changes start at zero and strictly increase')
        times.append(0.0 if not starts else times[-1] + (beat-starts[-1])*60/bpms[-1])
        starts.append(beat)
        bpms.append(bpm)
    events = []
    for query in beats:
        beat = number(query,0,1000000)
        i = bisect.bisect_right(starts,beat)-1
        seconds = times[i] + (beat-starts[i])*60/bpms[i]
        events.append({'beat':beat, 'seconds':seconds, 'sample':math.floor(seconds*rate+0.5)})
    return {'events':events}


def selftest():
    def normal():
        result = run({'tempo':[{'beat':0,'bpm':120},{'beat':4,'bpm':60}],
                      'beats':[0,2,4,5], 'sample_rate':1000})['events']
        assert [e['seconds'] for e in result] == [0,1,2,3]
        assert [e['sample'] for e in result] == [0,1000,2000,3000]
        boundary = run({'tempo':[{'beat':0,'bpm':60},{'beat':1,'bpm':120}],
                        'beats':[2,1,0,1], 'sample_rate':3})['events']
        assert [e['sample'] for e in boundary] == [5,3,0,3]
    def messy():
        base = {'tempo':[{'beat':0,'bpm':60}], 'beats':[], 'sample_rate':1}
        assert run(base) == {'events':[]}
        base['beats'] = [0.5,1.5,2.5]
        assert [e['sample'] for e in run(base)['events']] == [1,2,3]
        base['beats'] = [1000000]
        assert run(base)['events'][0]['sample'] == 1000000
    def adhura():
        base = {'tempo':[{'beat':0,'bpm':60}], 'beats':[0], 'sample_rate':1}
        invalid = [{}, *({**base, **bad} for bad in
          ({'tempo':[]}, {'tempo':[{'beat':1,'bpm':60}]},
           {'tempo':[{'beat':0,'bpm':60},{'beat':0,'bpm':90}]},
           {'tempo':[{'beat':0,'bpm':0}]}, {'tempo':[{}]}, {'tempo':[True]},
           {'beats':[True]}, {'beats':[float('nan')]}, {'beats':[float('inf')]},
           {'beats':[-1]}, {'beats':[0]*4097}, {'sample_rate':True},
           {'sample_rate':0}, {'sample_rate':1.5}, {'beats':['1']}))]
        for data in invalid:
            try:
                run(data)
            except (KeyError,ValueError,TypeError):
                pass
            else:
                raise AssertionError('invalid input accepted')
    normal()
    messy()
    adhura()

def main():
    if sys.argv[1:] == ['--test']:
        selftest()
        print('PASS: normal, messy, adhura')
        return
    try:
        if len(sys.argv) != 2:
            raise ValueError('use input.json or --test')
        with open(sys.argv[1], encoding='utf-8') as source:
            text = source.read(1000001)
        if len(text) > 1000000:
            raise ValueError('JSON exceeds 1000000 characters')
        data = json.loads(text)
        if not isinstance(data, dict):
            raise ValueError('expected JSON object')
        print(json.dumps(run(data), ensure_ascii=False, allow_nan=False))
    except (OSError, ValueError, KeyError, TypeError, OverflowError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)


if __name__ == '__main__':
    main()
