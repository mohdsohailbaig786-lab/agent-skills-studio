"""KAAN clock calibration from caller-supplied paired timestamp anchors.
run({"anchors":[[0,2],[100,103],[200,204]],"queries":[50]}).
Ordinary least-squares target=offset+scale*source; centered sums, residuals,
drift ppm=(scale-1)*1e6 and query mappings. Residual flag uses abs()>tolerance.
Not audio alignment, ASR, robust outlier rejection or automatic correction.
Both anchor clocks must strictly increase; at least two anchors, <=1024.
All input timestamps in [0,86400], <=4096 queries; extrapolation is explicit.
Mapped times can be negative/outside a recording; no clamping or file writes.
python kaan_clock_calibration.py input.json or --test. Offline stdlib only.
"""
import json
import math


def number(value, low=0, high=86400):
    if type(value) not in (int, float) or not math.isfinite(value) or not low <= value <= high:
        raise ValueError('expected bounded finite timestamp')
    return float(value)


def run(data):
    if not isinstance(data, dict):
        raise ValueError('expected object')
    anchors, queries = data.get('anchors'), data.get('queries', [])
    if not isinstance(anchors, list) or not 2 <= len(anchors) <= 1024:
        raise ValueError('anchors must contain 2..1024 pairs')
    pairs = []
    for pair in anchors:
        if not isinstance(pair, list) or len(pair) != 2:
            raise ValueError('each anchor must be [source,target]')
        x, y = map(number, pair)
        if pairs and (x <= pairs[-1][0] or y <= pairs[-1][1]):
            raise ValueError('both clocks must strictly increase')
        pairs.append((x,y))
    if not isinstance(queries, list) or len(queries) > 4096:
        raise ValueError('queries must be a list of at most 4096 timestamps')
    queries = [number(q) for q in queries]
    tolerance = number(data.get('tolerance', 0.05), 0, 3600)
    mx = math.fsum(p[0] for p in pairs)/len(pairs)
    my = math.fsum(p[1] for p in pairs)/len(pairs)
    variance = math.fsum((x-mx)**2 for x,y in pairs)
    if variance == 0:
        raise ValueError('anchor spread too small for float arithmetic')
    scale = math.fsum((x-mx)*(y-my) for x,y in pairs)/variance
    offset = my-scale*mx
    residuals = [y-(my+scale*(x-mx)) for x,y in pairs]
    mapped = [{'source':q, 'target':my+scale*(q-mx),
               'extrapolated':q < pairs[0][0] or q > pairs[-1][0]} for q in queries]
    values = [scale, offset, (scale-1)*1000000] + residuals + [p['target'] for p in mapped]
    if scale <= 0 or not all(math.isfinite(n) for n in values):
        raise ValueError('unstable calibration')
    return {'scale':scale, 'offset_seconds':offset, 'drift_ppm':(scale-1)*1000000,
            'residual_seconds':residuals,
            'flagged_anchor_indices':[i for i,r in enumerate(residuals) if abs(r)>tolerance],
            'max_abs_residual':max(map(abs,residuals)), 'mapped':mapped}


def selftest():
    d = {'anchors':[[0,2],[100,103],[200,204]], 'queries':[50,0,300,50]}
    saved = json.dumps(d)
    r = run(d)
    assert math.isclose(r['scale'],1.01) and math.isclose(r['offset_seconds'],2)
    assert math.isclose(r['drift_ppm'],10000) and r['flagged_anchor_indices'] == []
    assert r['mapped'][0]['target'] == 52.5 and r['mapped'][2]['extrapolated']
    assert not r['mapped'][1]['extrapolated'] and json.dumps(d) == saved
    r = run({'anchors':[[0,1],[1,2.2],[2,3]], 'tolerance':0.1})
    assert r['flagged_anchor_indices'] == [1]
    r = run({'anchors':[[10,0],[20,10]], 'queries':[0]})
    assert r['mapped'][0]['target'] == -10 and r['mapped'][0]['extrapolated']
    assert run({'anchors':[[0,0],[86400,86400]]})['max_abs_residual'] == 0
    for bad in [None, {}, {'anchors':[[0,0]]}, {'anchors':[[0,0],[0,1]]},
                {'anchors':[[0,1],[1,0]]}, {'anchors':[[0,0],[True,1]]},
                {'anchors':[[0,0],[1,float('nan')]]}, {'anchors':[[0,0],[1]]},
                {'anchors':[[0,0],[1,1]], 'queries':[False]},
                {'anchors':[[0,0],[1,1]], 'tolerance':-1}]:
        try:
            run(bad)
        except ValueError:
            pass
        else:
            raise AssertionError('invalid input accepted')

def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', nargs='?')
    parser.add_argument('--test', action='store_true')
    args = parser.parse_args()
    if args.test:
        selftest()
        print('PASS ' + __file__)
        return
    if not args.input:
        parser.error('provide input.json or --test')
    try:
        with open(args.input, encoding='utf-8') as stream:
            raw = stream.read(1000001)
        if len(raw) > 1000000:
            raise ValueError('JSON exceeds 1000000 characters')
        print(json.dumps(run(json.loads(raw)), ensure_ascii=False, allow_nan=False))
    except (OSError, ValueError, TypeError, OverflowError, RecursionError) as exc:
        parser.exit(2, str(exc) + '\n')


if __name__ == '__main__':
    main()
