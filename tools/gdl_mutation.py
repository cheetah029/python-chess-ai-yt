"""Mutation testing of the engine-vs-GDL lockstep check (issue #450).

The user required on 2026-11-28 that the lockstep check be shown to
CATCH a broken rule, not only to pass on a correct one. For every
statement of the Repetition Rule (step 10), every transition (each
stated once, as after(F, ROLE, MOVE), option A) and the repetition guard
on every legal rule, this makes broken copies of the description:

  delete   the statement removed;
  negate   its last body literal negated (or un-negated);
  unguard  a legal rule's ~repetition_forbids guard dropped.

Each copy is played against the engine on a fixed set of lockstep
scenarios in a FRESH worker process. A mutant is

  killed     the lockstep check reports a disagreement;
  invalid    the broken description does not load or raises;
  survived   every scenario agrees: the check did not notice;
  timeout    the worker exceeded its time limit (reported, never hidden).

A statement whose DELETION survives is one the scenarios never make
matter: it either never fires, or it is redundant. That is the statement
coverage the 2026-11-28 requirement asks for, read off the same run.

Results are appended to --out as one JSON line per mutant, so a stopped
run resumes. Progress is printed per mutant with a timestamp. Run it
through memguard and isolated.sh:

    python3 tools/gdl_mutation.py --out runs/mutation.jsonl --workers 3
"""

import argparse
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import threading
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'src'))
GDL = os.path.join(ROOT, 'docs', 'gdl', 'integrated.gdl')
STEP10 = os.path.join(ROOT, 'docs', 'gdl', 'step10_add_repetition_rule.gdl')
STEP11 = os.path.join(ROOT, 'docs', 'gdl', 'step11_add_tiny_endgame_rule.gdl')

#: (scenario, seed, ply cap) -- the repetition scenarios first, where a
#: broken Repetition Rule shows; then one game from the opening. The
#: caps are the lockstep test's own (tests/test_gdl_lockstep.py).
PLAN = [(name, seed, 250) for seed in (0,) for name in (
    'repetition_kings', 'repetition_rooks', 'repetition_queens',
    'repetition_queen_moves',
    'repetition_knights', 'repetition_bishops', 'repetition_boulder',
    'repetition_pawns_sideways', 'repetition_transform',
    'repetition_manipulate')] + [('opening', 0, None)]

#: Stage 1 for the Tiny Endgame statements (#539): its own scenarios.
TINY_PLAN = [(name, seed, 300) for seed in (0, 1, 2) for name in (
    'tiny_balance', 'tiny_activate_by_capture', 'tiny_boulder',
    'tiny_by_promotion', 'tiny_limit', 'tiny_promotion_takes_royal',
    'tiny_manipulated_promotion_takes_royal')]


def full_plan():
    """Stage 2: every scenario of tests/test_gdl_lockstep.py, with its own
    seeds and caps, so a survivor of stage 1 meets every scenario the
    lockstep test plays."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        'lockstep_test_plan', os.path.join(ROOT, 'tests', 'test_gdl_lockstep.py'))
    text = open(spec.origin).read()
    start = text.index('PLAN = [')
    end = text.index(']\n', start) + 1
    namespace = {}
    exec(text[start:end], namespace)               # nosec B102: our own file
    return [(name, seed, cap) for name, seeds, cap in namespace['PLAN']
            for seed in seeds]


def static_guard_ok(path):
    """The structural rule tests/test_ggp_steps_8_to_11_integrated.py
    enforces: every non-noop legal rule carries ~repetition_forbids."""
    for line in open(path):
        m = re.match(r'legal\(([A-Z_]+),(.*)\) :- ', line.strip())
        if m and m.group(2) != 'noop' and '~repetition_forbids(' not in line:
            return False
    return True


#: A worker that has not finished in this long is stopped and reported.
TIMEOUT_S = 900
#: Resident memory a worker may use before it is stopped and reported.
RSS_CAP_MB = 3500


#: Relations the build adds for fluents whose update reads the after-turn
#: position (#539): their rules are step 11's, rewritten by the build.
_ADDED_AFTER = ('distance_count_after', 'tiny_endgame_active_after')


def _norm(text):
    return re.sub(r'\s+', '', text)


def targets(gdl_path=GDL):
    """[(line number, kind, text)] for every step-10 statement and every
    transition (an `after` rule) of the official description."""
    from ggp.infix import convert_text, parse_infix, forms_to_infix_lines

    def statements(path):
        return {_norm(line) for form in parse_infix(
            convert_text(open(path).read()))
            for line in forms_to_infix_lines([form])}

    # The step files are cumulative: step 10 repeats steps 1-9. A step-10
    # statement is one that FIRST appears in step 10.
    earlier = set()
    for name in sorted(os.listdir(os.path.dirname(STEP10))):
        if re.match(r'step[1-9]_', name):
            earlier |= statements(os.path.join(os.path.dirname(STEP10), name))
    step10 = statements(STEP10) - earlier
    # Step 11 repeats steps 1-10 too, but REWRITES some step-10 rules
    # (tiny_endgame_forbids joins every legal rule); only statements new
    # in step 11 count as step 11's.
    step11 = statements(STEP11) - earlier - step10
    out = []
    with open(gdl_path) as handle:
        for number, line in enumerate(handle, 1):
            text = line.strip()
            if not text or text.startswith('%'):
                continue
            head = text.split(':-')[0]
            if head.startswith('after('):
                out.append((number, 'transition', text))
            elif _norm(text) in step10:
                out.append((number, 'step10', text))
            elif (_norm(text) in step11
                  or head.split('(')[0] in _ADDED_AFTER):
                out.append((number, 'step11', text))
    return out


def mutants(gdl_path=GDL):
    """[(id, line number, operator, new line or None)]."""
    out = []
    # The guard every non-noop legal rule carries (steps 1-9 statements):
    # dropping it from one rule must be caught.
    with open(gdl_path) as handle:
        for number, line in enumerate(handle, 1):
            text = line.strip()
            if text.startswith('legal(') and '~repetition_forbids(' in text:
                head, body = text.split(':-', 1)
                kept = [x.strip() for x in body.split(' & ')
                        if not x.strip().startswith('~repetition_forbids(')]
                out.append(('%d:unguard' % number, number, 'unguard',
                            head.strip() + ' :- ' + ' & '.join(kept),
                            'guard'))
    for number, kind, text in targets(gdl_path):
        out.append(('%d:delete' % number, number, 'delete', None, kind))
        if ':-' in text:
            head, body = text.split(':-', 1)
            literals = [x.strip() for x in body.split(' & ')]
            last = literals[-1]
            literals[-1] = last[1:] if last.startswith('~') else '~' + last
            out.append(('%d:negate' % number, number, 'negate',
                        head.strip() + ' :- ' + ' & '.join(literals), kind))
    return out


def _worker(path, plan=None):
    """Play the PLAN on the description at `path`; print one verdict."""
    os.environ['SDL_VIDEODRIVER'] = 'dummy'
    os.environ['SDL_AUDIODRIVER'] = 'dummy'
    import pygame
    pygame.init()
    from ggp import lockstep
    from ggp.lockstep_scenarios import scenarios
    table = scenarios()
    if plan is None:
        plan = PLAN
    elif plan == 'tiny':
        plan = TINY_PLAN
    elif plan == 'full':
        if not static_guard_ok(path):
            print(json.dumps({'verdict': 'killed', 'at': ['static', 0],
                              'why': 'a legal rule lacks the guard'}))
            return
        plan = full_plan()
    for name, seed, cap in plan:
        try:
            engine, ggp, policy = table[name][0](path, seed)
        except Exception as error:                   # noqa: BLE001
            print(json.dumps({'verdict': 'invalid', 'at': [name, seed],
                              'why': '%s: %s' % (type(error).__name__,
                                                 error)[:300]}))
            return
        try:
            lockstep.play_tracked(engine, ggp, policy, max_plies=cap)
        except lockstep.Disagreement as error:
            print(json.dumps({'verdict': 'killed', 'at': [name, seed],
                              'why': str(error)[:300]}))
            return
        except Exception as error:                   # noqa: BLE001
            print(json.dumps({'verdict': 'invalid', 'at': [name, seed],
                              'why': '%s: %s' % (type(error).__name__,
                                                 error)[:300]}))
            return
    print(json.dumps({'verdict': 'survived'}))


def _exit_with_parent(poll=2.0):
    """End this process when the process that started it goes away.

    A worker is killed by its driver on a timeout, but only while the
    driver lives. When the driver itself was stopped, its workers were
    re-parented and kept running: two of them spent six days at 100% CPU
    on a mutant that makes the reasoner loop (#555). A daemon thread
    polls the parent PID and exits hard when it changes.
    """
    parent = os.getppid()

    def watch():
        while True:
            time.sleep(poll)
            if os.getppid() != parent:
                os._exit(3)

    threading.Thread(target=watch, daemon=True).start()


def _rss_mb(pid):
    try:
        out = subprocess.check_output(['ps', '-o', 'rss=', '-p', str(pid)],
                                      text=True)
        return int(out.strip() or 0) / 1024.0
    except (subprocess.CalledProcessError, ValueError):
        return 0.0


def run(out_path, workers=3, limit=None, gdl_path=GDL, only=None,
        stage='1', kind=None):
    done = set()
    if os.path.exists(out_path):
        with open(out_path) as handle:
            done = {json.loads(line)['id'] for line in handle}
    lines = open(gdl_path).read().split('\n')
    todo = [m for m in mutants(gdl_path) if m[0] not in done
            and (only is None or m[0] in only)
            and (kind is None or m[4] == kind)]
    if limit:
        todo = todo[:limit]
    print('%s %d mutants to run (%d already done)'
          % (time.strftime('%H:%M:%S'), len(todo), len(done)), flush=True)
    tmp = tempfile.mkdtemp(prefix='gdlmut_')
    running = []
    # A stopped driver must take its workers with it (#555): SIGTERM
    # becomes SystemExit so the finally below runs, and the workers also
    # watch their parent in case the driver is killed outright.
    signal.signal(signal.SIGTERM, lambda *_a: sys.exit(143))
    try:
        _drive(todo, running, workers, tmp, stage, kind, out_path, lines)
    finally:
        for entry in running:
            if entry[0].poll() is None:
                entry[0].kill()


def _drive(todo, running, workers, tmp, stage, kind, out_path, lines):
    while todo or running:
        while todo and len(running) < workers:
            mid, number, op, new, kind = todo.pop(0)
            copy = list(lines)
            if new is None:
                copy[number - 1] = ''
            else:
                copy[number - 1] = new
            path = os.path.join(tmp, mid.replace(':', '_') + '.gdl')
            with open(path, 'w') as handle:
                handle.write('\n'.join(copy))
            proc = subprocess.Popen(
                [sys.executable, os.path.abspath(__file__), '--worker', path]
                + (['--full'] if stage == '2' else [])
                + (['--tiny'] if stage == '1' and kind == 'step11' else []),
                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
            running.append((proc, time.time(), mid, op, kind, path))
        time.sleep(0.5)
        still = []
        for proc, started, mid, op, kind, path in running:
            elapsed = time.time() - started
            verdict = None
            if proc.poll() is not None:
                raw = (proc.stdout.read() or '').strip().splitlines()
                verdict = json.loads(raw[-1]) if raw else {
                    'verdict': 'invalid', 'why': 'worker printed nothing'}
            elif elapsed > TIMEOUT_S:
                proc.kill()
                verdict = {'verdict': 'timeout', 'why': '%ds' % TIMEOUT_S}
            elif _rss_mb(proc.pid) > RSS_CAP_MB:
                proc.kill()
                verdict = {'verdict': 'timeout', 'why': 'rss over %d MB'
                           % RSS_CAP_MB}
            if verdict is None:
                still.append((proc, started, mid, op, kind, path))
                continue
            verdict.update(id=mid, op=op, kind=kind,
                           seconds=round(elapsed, 1),
                           line=lines[int(mid.split(':')[0]) - 1][:200])
            with open(out_path, 'a') as handle:
                handle.write(json.dumps(verdict) + '\n')
            os.remove(path)
            print('%s %-14s %-9s %5.1fs %s' % (
                time.strftime('%H:%M:%S'), mid, verdict['verdict'], elapsed,
                verdict['line'][:70]), flush=True)
        running[:] = still


def summary(out_path):
    rows = [json.loads(line) for line in open(out_path)]
    table = {}
    for row in rows:
        key = (row['kind'], row['op'])
        table.setdefault(key, {}).setdefault(row['verdict'], 0)
        table[key][row['verdict']] += 1
    return table


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--worker')
    parser.add_argument('--out')
    parser.add_argument('--workers', type=int, default=3)
    parser.add_argument('--limit', type=int)
    parser.add_argument('--summary', action='store_true')
    parser.add_argument('--full', action='store_true')
    parser.add_argument('--tiny', action='store_true',
                        help='worker: play the Tiny Endgame scenarios')
    parser.add_argument('--kind', help='only mutants of this kind '
                        '(guard, step10, step11, transition)')
    parser.add_argument('--stage2-from', help='stage-1 results: re-run '
                        'only their survivors, against every lockstep '
                        'scenario and the static guard check')
    args = parser.parse_args(argv)
    if args.worker:
        _exit_with_parent()
        _worker(args.worker, 'full' if args.full else
                'tiny' if args.tiny else None)
    elif args.stage2_from:
        survivors = {json.loads(line)['id'] for line in open(args.stage2_from)
                     if json.loads(line)['verdict'] in ('survived', 'timeout')}
        run(args.out, args.workers, args.limit, only=survivors, stage='2',
            kind=args.kind)
    elif args.summary:
        for key, counts in sorted(summary(args.out).items()):
            print(key, counts)
    else:
        run(args.out, args.workers, args.limit, kind=args.kind)


if __name__ == '__main__':
    main()
