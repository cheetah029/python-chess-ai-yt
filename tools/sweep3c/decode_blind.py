import json, os, sys
S = '/private/tmp/claude-502/-Users-ag-Code-python-chess-ai-yt/252cea8a-14f9-463b-9e1e-3eb11c31618d/scratchpad/blind'
K = '/Users/ag/Code/python-chess-ai-yt/.agents/sweep3c/docs/paper-a/runs/sweep_3c/review_keys'
files = {'2289c2ab': 'sweep_hub_0.06', 'f9ea86e7': 'sweep_w_shared_state_x0.5'}
pmap = {}
for line in open(os.path.join(S, 'map.txt')):
    path, p = line.split()
    study, game = path.split('/')[:2]
    pmap[(study, p)] = game
for r in sys.argv[1:]:
    for f, study in files.items():
        a = os.path.join(S, 'answer_%s_%s.json' % (f, r))
        if not os.path.exists(a):
            print(r, study, 'missing'); continue
        ans = json.load(open(a))['comparisons']
        tally = {'variant': 0, '12k': 0, 'tie': 0}; rows = []
        for p, v in sorted(ans.items()):
            game = pmap[(study, p)]
            key = json.load(open(os.path.join(K, study, game, 'key.json')))
            pick = v['verdict']
            who = 'tie' if pick == 'tie' else ('variant' if key[pick] == study else '12k')
            tally[who] += 1; rows.append('%s:%s' % (game, who))
        print(r, study, tally, ' '.join(rows))
