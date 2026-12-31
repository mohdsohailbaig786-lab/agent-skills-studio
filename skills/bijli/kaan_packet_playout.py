"""Offline fixed-deadline speech packet playout audit (not a network receiver).

Usage: python3 skills/bijli/kaan_packet_playout.py input.json
       python3 skills/bijli/kaan_packet_playout.py --test
API: run(dict) -> JSON-compatible dict. Example input:
{"count":3,"frame_ms":20,"delay_ms":30,"packets":[{"seq":0,"arrival_ms":12}]}
Sequence 0 is generated at time zero; seq n at n*frame_ms. Every expected
sequence 0..count-1 has deadline delay_ms+n*frame_ms on the SAME clock.
Earliest arrival wins; equality is on time. Missing and late frames need
concealment. Returns deadlines/status, slack, duplicate count, longest loss
burst and concealment milliseconds. Input order need not be arrival order.
No decoding, adaptive jitter buffer, actual concealment, ASR, socket access,
clock estimation, wraparound sequence numbers or speech quality claim.
All times are supplied milliseconds; binary floats approximate boundaries.
Stdlib only, no network, writes or import-time I/O. Invalid input raises
ValueError; CLI input/I/O errors exit 2. JSON <=1M chars; count <=4096,
packets <=8192; unknown keys ignored. Booleans/nonfinite values rejected.
"""
import argparse
import copy
import json
import math
import sys


def _number(value, label, low, high):
    if type(value) not in (int, float) or not math.isfinite(value) or not low <= value <= high:
        raise ValueError(label + ' out of range')
    return value


def run(data):
    if not isinstance(data, dict):
        raise ValueError('input must be an object')
    count = data.get('count')
    if type(count) is not int or not 0 <= count <= 4096:
        raise ValueError('count must be an integer 0..4096')
    frame = _number(data.get('frame_ms'), 'frame_ms', 0.001, 1000)
    delay = _number(data.get('delay_ms'), 'delay_ms', 0, 60000)
    packets = data.get('packets')
    if not isinstance(packets, list) or len(packets) > 8192:
        raise ValueError('packets must be a list of at most 8192 objects')
    arrivals = {}
    duplicates = 0
    for packet in packets:
        if not isinstance(packet, dict):
            raise ValueError('packet must be an object')
        seq = packet.get('seq')
        if type(seq) is not int or not 0 <= seq < count:
            raise ValueError('sequence outside expected range')
        arrival = _number(packet.get('arrival_ms'), 'arrival_ms', 0, 86400000)
        if arrival < seq * frame:
            raise ValueError('arrival precedes generation on supplied clock')
        if seq in arrivals:
            duplicates += 1
            arrivals[seq] = min(arrivals[seq], arrival)
        else:
            arrivals[seq] = arrival
    rows = []
    totals = {'on_time': 0, 'late': 0, 'missing': 0}
    burst = longest = 0
    for seq in range(count):
        deadline = delay + seq * frame
        arrival = arrivals.get(seq)
        status = 'missing' if arrival is None else ('on_time' if arrival <= deadline else 'late')
        totals[status] += 1
        burst = 0 if status == 'on_time' else burst + 1
        longest = max(longest, burst)
        rows.append({'seq': seq, 'deadline_ms': deadline, 'arrival_ms': arrival,
                     'slack_ms': None if arrival is None else deadline - arrival,
                     'status': status})
    lost = totals['late'] + totals['missing']
    return {'frames': rows, 'counts': totals, 'duplicates': duplicates,
            'concealment_ms': lost * frame, 'longest_loss_frames': longest,
            'loss_fraction': lost / count if count else None}


def selftest():
    normal = {'count': 4, 'frame_ms': 20, 'delay_ms': 30, 'packets': [
        {'seq': 0, 'arrival_ms': 30}, {'seq': 1, 'arrival_ms': 51},
        {'seq': 3, 'arrival_ms': 65}]}
    saved = copy.deepcopy(normal)
    out = run(normal)
    assert out['counts'] == {'on_time': 2, 'late': 1, 'missing': 1}
    assert out['longest_loss_frames'] == 2 and out['concealment_ms'] == 40
    assert out['loss_fraction'] == 0.5 and out['frames'][1]['slack_ms'] == -1
    assert normal == saved
    messy = {'count': 2, 'frame_ms': 10, 'delay_ms': 0, 'packets': [
        {'seq': 1, 'arrival_ms': 15}, {'seq': 0, 'arrival_ms': 0},
        {'seq': 1, 'arrival_ms': 10}, {'seq': 1, 'arrival_ms': 12}]}
    assert run(messy)['duplicates'] == 2
    assert run(messy)['counts']['on_time'] == 2
    messy['packets'].reverse()
    assert run(messy)['counts']['on_time'] == 2
    assert run({'count': 0, 'frame_ms': 20, 'delay_ms': 0, 'packets': []})['loss_fraction'] is None
    assert run(dict(normal, packets=[]))['longest_loss_frames'] == 4
    assert run({'count': 4096, 'frame_ms': 1000, 'delay_ms': 60000, 'packets': []})['concealment_ms'] == 4096000
    invalid = [None, {}, dict(normal, count=True), dict(normal, count=4097),
               dict(normal, frame_ms=0), dict(normal, frame_ms='20'),
               dict(normal, delay_ms=float('nan')), dict(normal, delay_ms=True),
               dict(normal, packets={}), dict(normal, packets=[{}]),
               dict(normal, packets=[None]), dict(normal, packets=[{'seq': True, 'arrival_ms': 0}]),
               dict(normal, packets=[{'seq': 4, 'arrival_ms': 80}]),
               dict(normal, packets=[{'seq': 1, 'arrival_ms': 19}]),
               dict(normal, packets=[{'seq': 0, 'arrival_ms': float('inf')}]),
               dict(normal, packets=[{'seq': 0, 'arrival_ms': False}]),
               dict(normal, packets=[{'seq': 0, 'arrival_ms': 1}] * 8193)]
    for bad in invalid:
        try:
            run(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input accepted')
    print('kaan_packet_playout: normal, messy, adhura PASS')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', nargs='?')
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
        return 0
    if not args.input:
        parser.error('input JSON path required')
    try:
        with open(args.input, encoding='utf-8') as source:
            raw = source.read(1000001)
        if len(raw) > 1000000:
            raise ValueError('JSON exceeds 1000000 characters')
        print(json.dumps(run(json.loads(raw)), ensure_ascii=False, allow_nan=False))
        return 0
    except (OSError, ValueError, UnicodeError, RecursionError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
