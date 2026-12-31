"""VOICE companion: narration-controlled music ducking with hold and release.
Usage: python3 skills/bijli/voice_duck_envelope.py input.json
Example: {"voice":[0,1,0,0],"bed":[1,1,1,1],"threshold":0.2,
          "floor":0.25,"hold":0,"release":2}
Output: JSON {gain, samples}; bed is multiplied by a bounded gain envelope.
Threshold is inclusive on absolute voice amplitude. Attack is instantaneous;
hold counts following quiet samples; release linearly returns to unity in N
quiet samples after hold. New activity resets hold/release, not audio length.
Inputs: equal-length finite normalized mono arrays, <=100000 samples each;
threshold (0,1], floor [0,1], integer hold/release 0..100000. Defaults below.
Failure: bad JSON, missing/invalid fields or I/O exits 2. --test is offline.
No network, packages, output files or import-time effects. Not speech detection,
a compressor, loudness mastering, or a mixer: voice is NOT added to the bed.
"""
import json
import math
import sys


def number(value, low, high):
    if type(value) not in (int, float) or not low <= value <= high:
        raise ValueError('finite numeric value outside bounds')
    return float(value)


def vector(value):
    if not isinstance(value, list) or len(value) > 100000:
        raise ValueError('expected <=100000 normalized samples')
    return [number(x, -1, 1) for x in value]


def count(value):
    if type(value) is not int or not 0 <= value <= 100000:
        raise ValueError('integer control outside 0..100000')
    return value


def run(data):
    voice, bed = vector(data['voice']), vector(data['bed'])
    if len(voice) != len(bed):
        raise ValueError('voice and bed lengths differ')
    threshold = number(data.get('threshold', 0.1), 0, 1)
    if threshold == 0:
        raise ValueError('threshold must be positive')
    floor = number(data.get('floor', 0.25), 0, 1)
    hold = count(data.get('hold', 0))
    release = count(data.get('release', 0))
    remaining, progress, gain = 0, release, 1.0
    gains = []
    for sample in voice:
        if abs(sample) >= threshold:
            gain, remaining, progress = floor, hold, 0
        elif remaining:
            remaining -= 1
        elif progress < release:
            progress += 1
            gain = floor + (1 - floor) * progress / release
        else:
            gain = 1.0
        gains.append(gain)
    return {'gain': gains, 'samples': [x * g for x, g in zip(bed, gains)]}


def selftest():
    def normal():
        result = run({'voice':[0,1,0,0], 'bed':[1,1,1,1], 'release':2})
        assert result == {'gain':[1,0.25,0.625,1], 'samples':[1,0.25,0.625,1]}
        assert run({'voice':[-0.5,0,0,0], 'bed':[1]*4,
                    'threshold':0.5, 'hold':1, 'release':2})['gain'] == [0.25,0.25,0.625,1]
        assert run({'voice':[1,0,1,0], 'bed':[1]*4, 'release':2})['gain'] == [0.25,0.625,0.25,0.625]
    def messy():
        assert run({'voice':[], 'bed':[]}) == {'gain':[], 'samples':[]}
        assert run({'voice':[1,0], 'bed':[-1,1], 'floor':0})['samples'] == [0,1]
        assert run({'voice':[1,0], 'bed':[1,1], 'floor':1, 'hold':2})['gain'] == [1,1]
        assert run({'voice':[0,0], 'bed':[1,-1], 'release':10})['gain'] == [1,1]
    def adhura():
        for data in ({}, {'voice':[1], 'bed':[]}, {'voice':[True], 'bed':[1]},
                     {'voice':[float('nan')], 'bed':[1]}, {'voice':[float('inf')], 'bed':[1]},
                     {'voice':[0]*100001, 'bed':[]}, {'voice':'x', 'bed':[]},
                     *({'voice':[], 'bed':[], **bad} for bad in
                       ({'hold':True}, {'release':-1}, {'release':100001},
                        {'floor':2}, {'threshold':0}, {'threshold':'0.2'}))):
            try:
                run(data)
            except (KeyError, ValueError, TypeError):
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
