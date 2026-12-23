"""The bench's invariance run (lgref.bench.experiments), with the consensus counts cached (#648).

    python tools/plan/v23audit/final_invariance.py CACHE_DIR invariance --split dev --games ... --out OUT.json

Everything after CACHE_DIR goes to experiments.main unchanged. A cached count is reused only for an
identical input (older_methods.cached), so the record is the one the runner alone would write.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path[:0] = [REPO, os.path.join(REPO, 'src'), HERE]


def main(folder, argv):
    import older_methods
    from lgref.bench import experiments
    from lgref.identify import v2
    os.makedirs(folder, exist_ok=True)
    v2.co_assignment = older_methods.cached(v2.co_assignment, folder, {'hit': 0, 'miss': 0})
    experiments.main(argv)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
