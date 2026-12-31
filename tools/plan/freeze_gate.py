"""May the freeze of V2.3 be asked for? freeze_gate.py [GATE.json]: exit 0 only if every check below passed ON THE CODE AS IT IS NOW.

Written 2026-12-31, after the user asked why every look after a freeze ask found new problems. Three causes: a check had passed on an earlier
commit and the method had changed since; the last independent review had found faults and nobody had looked at the repairs; a kind of check was
missing altogether. So each entry of the gate file names the commit it ran on, and it counts only while the files it depends on are unchanged.

GATE.json: {"checks": {name: {"commit": ..., "result": "pass" | "open" | "fail", "evidence": ...}}, "open": [what is not settled, in words]}."""
import json
import os
import subprocess
import sys

METHOD = ('lgref/identify', 'lgref/bench/methods.py', 'lgref/core')
MEASURE = METHOD + ('lgref/bench', 'src/ggp')
RUN = MEASURE + ('tools/plan/v23run',)
EVERYTHING = ('.',)
#: check: (the files it depends on, what it is)
REQUIRED = {
    'review_method': (METHOD, 'an independent reviewer attacked exactly this method and found nothing serious or moderate that is not settled'),
    'review_records': (RUN, 'an independent reviewer read the run and scoring scripts and rehearsed them; nothing serious or moderate is left'),
    'mutations': (METHOD, 'each step of the method can be broken only with a test failing, or the survivor is explained'),
    'rewordings_declared': (METHOD, 'all declared rewordings, five seeds, 18 games: nothing below V2.2, C3F or 12k; every drop against the last candidate explained'),
    'rewordings_meaning': (METHOD, 'all rewordings by meaning, 18 games, compared with the last candidate'),
    'rewordings_pairs': (METHOD, 'two rewordings one after the other, compared with the last candidate'),
    'copied_helpers': (METHOD, 'helpers written twice, 18 games'),
    'hand_made_texts': (METHOD, 'the 540 check texts and the reviewers\' games'),
    'new_games': (METHOD, 'the eight new games: groups against their authors\' keys, and their rewordings'),
    'order_and_names': (METHOD, 'statements shuffled and names changed: no difference'),
    'removals': (MEASURE, 'rule removal on the 18 games at five seeds'),
    'royal_chess': (METHOD, 'Royal Chess: equivalent wordings, and all groups read by three blind readers'),
    'older_versions': (METHOD, 'the older versions give the groups they always gave'),
    'values': (MEASURE, 'every value in the code is in the registry with evidence, none is unexplained'),
    'documents': (EVERYTHING, 'declaration, decisions, README and audit say what the code does'),
    'suite': (EVERYTHING, 'the full test suite'),
}


def problems(gate, unchanged):
    """What stands in the way, in words. `unchanged(commit, paths)`: are these files now what they were at that commit?"""
    out = ['not settled: %s' % x for x in gate.get('open', ())]
    checks = gate.get('checks', {})
    out += ['unknown check %s' % name for name in sorted(set(checks) - set(REQUIRED))]
    for name, (paths, what) in REQUIRED.items():
        got = checks.get(name)
        if not got:
            out.append('%s was never done (%s)' % (name, what))
        elif got.get('result') != 'pass':
            out.append('%s: %s' % (name, got.get('result')))
        elif not got.get('evidence'):
            out.append('%s names no evidence' % name)
        elif not unchanged(got.get('commit') or '', paths):
            out.append('%s passed at %s, but what it checks has changed since' % (name, got.get('commit') or 'no commit'))
    return out


def unchanged_since(commit, paths, gate_file='docs/paper-a/freeze-gate.json'):
    """Compared with the files on disk, so that an edit not committed counts too. The gate file itself may change."""
    if not commit or subprocess.run(['git', 'cat-file', '-e', commit + '^{commit}'], stderr=subprocess.DEVNULL).returncode:
        return False
    return not subprocess.run(['git', 'diff', '--quiet', commit, '--', *paths, ':(exclude)' + gate_file]).returncode


def main(argv=None):
    path = (argv or ['docs/paper-a/freeze-gate.json'])[0]
    if not os.path.exists(path):
        print('NO: there is no gate file %s' % path)
        return 1
    with open(path) as handle:
        found = problems(json.load(handle), unchanged_since)
    print('\n'.join('NO: %s' % x for x in found) or 'All %d checks passed on the code as it is. The freeze may be asked for.' % len(REQUIRED))
    return 1 if found else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
