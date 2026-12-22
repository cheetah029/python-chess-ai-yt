"""Run frozen-candidate V2.3 (12k) with one setting changed, through the
unchanged experiments runner (#645, sweep plan). Dev games only.

    python tools/sweep3c/run_variant.py weight shared_state 5.0 -- \
        invariance --split dev --games nim --methods lgref_v23_c3f12k ...

The change is made in place on the module's own objects before the
runner starts, so every caller sees it. The record's 'variant' field
names it.
"""
import json
import sys

from lgref.identify import v2


def apply(kind, name, value):
    if kind == 'weight':
        assert name in v2.WEIGHTS, name
        v2.WEIGHTS[name] = float(value)
    elif kind == 'const':
        assert hasattr(v2, name), name
        old = getattr(v2, name)
        setattr(v2, name, type(old)(value))
    else:
        raise SystemExit('unknown kind ' + kind)


def main(argv):
    cut = argv.index('--')
    spec, rest = argv[:cut], argv[cut + 1:]
    if len(spec) == 1:                       # a named variant of tools/sweep3c/variants.py
        sys.path[:0] = ['.']
        from tools.sweep3c import variants
        spec = [spec[0], variants.apply(variants.get(spec[0]))]
    else:
        apply(*spec)
    if '--split' in rest and rest[rest.index('--split') + 1] != 'dev':
        raise SystemExit('the sweep uses development games only')
    from lgref.bench import experiments
    out = rest[rest.index('--out') + 1]
    experiments.main(rest)
    with open(out) as f:
        rec = json.load(f)
    rec['variant'] = spec
    with open(out, 'w') as f:
        json.dump(rec, f)


if __name__ == '__main__':
    main(sys.argv[1:])
