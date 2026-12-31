"""Do the older versions still give the groups their kept records were made with? (review 39, 2026-12-31; promised in heldout-final-run.md)

    python older_groups.py texts  GAME TEXTS.json               # at the frozen commit: the description and its 17 declared rewordings
    python older_groups.py groups TEXTS.json OLD.json           # in a clone at the commit of the records: a digest of each version's groups
    python older_groups.py same   TEXTS.json OLD.json RESULT    # at the frozen commit; RESULT = older_GAME.json, exit 1 if anything differs

Run from the root of the clone whose code is asked. Seed 0. Only digests are kept, so nothing about a game can be read from the files. The scorer
(run_check) asks for RESULT before it takes a rewording record of an older version that was made with other grouping code."""
import hashlib
import json
import sys

sys.path[:0] = ['.', 'src']
OLDER = ('random_matched', 'lgref', 'lgref_v2', 'lgref_v21_ra', 'lgref_v22', 'lgref_v23_c3f', 'lgref_v23_c3f12k')


def digest(nodes, grouping):
    """Groups by position in the text, with what is shown twice; independent of the order of the groups."""
    at = {n.node_id: n.index for n in nodes}
    return hashlib.sha256(repr(sorted(sorted(at[s] for s in g) for g in grouping.groups)).encode()).hexdigest()


def texts(game, names=None):
    """{name: text in infix}: as written, and each rewording (`names`, or all declared ones), as this code writes them."""
    from ggp.infix import parse_infix
    from lgref.bench import catalog, final_verdict, rewrites
    with open(catalog.game_path(game), encoding='utf-8') as handle:
        forms = parse_infix(handle.read())
    names = [r for of in final_verdict.FAMILIES.values() for r in of] if names is None else names
    return dict({name: rewrites.to_text(rewrites.rewrite(name, forms, seed=0)[0]) for name in names}, **{'as written': rewrites.to_text(forms)})


def digests(written):
    """{name: {version: digest of its groups}} with the code of this clone."""
    from ggp.infix import parse_infix
    from lgref.bench import methods
    from lgref.identify.clauses import normalize
    known = (methods.METHODS, methods.V2_METHODS, methods.POSTFREEZE, methods.RATING_ONLY)
    out = {}
    for name, text in written.items():
        nodes = normalize(parse_infix(text))
        out[name] = {m: digest(nodes, methods.run(m, nodes, seed=0)) for m in OLDER if any(m in of for of in known)}
    return out


def compare(old, new):
    """(versions that both could be asked for in every text, what differs: [(text, version)])."""
    if set(old) != set(new):
        raise ValueError('not the same texts')
    both = set.intersection(*({m for m in new[t] if m in old[t]} for t in new))
    return sorted(both), sorted((t, m) for t in new for m in both if old[t][m] != new[t][m])


def _json(path, what=None):
    if what is None:
        with open(path) as handle:
            return json.load(handle)
    with open(path, 'w') as handle:
        json.dump(what, handle)


def main(argv):
    from lgref.bench import experiments
    if argv[0] == 'texts':
        _json(argv[2], {'game': argv[1], 'texts': texts(argv[1])})
        return 0
    given = _json(argv[1])
    found = {'commit': experiments.commit(), 'digests': digests(given['texts'])}
    if argv[0] == 'groups':
        _json(argv[2], found)
        return 0
    old = _json(argv[2])
    versions, differ = compare(old['digests'], found['digests'])
    _json(argv[3], {'game': given['game'], 'old': old['commit'], 'commit': found['commit'], 'versions': versions, 'differ': differ})
    print(given['game'], 'the same in %d texts: %s' % (len(found['digests']), ', '.join(versions)) if not differ else 'DIFFER: %s' % differ)
    return 1 if differ else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
