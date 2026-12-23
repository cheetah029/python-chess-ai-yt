"""Which move order the sampler uses for a game (#654), so that every version of one game is measured
on ONE state sample.

- A game whose sample is already cached keeps that sample and its order: an entry written before
  #654 has no recorded order and was made with the name order ('name').
- A game sampled for the first time uses the name-free order (`CURRENT`, 'structural').
- The order is remembered per (game, cache key) in `<cache>/sampler_orders.json`, written in the
  record's setup (`sampler_order`), and scoring refuses a game whose versions disagree.
- Without a cache directory, `LGREF_SAMPLER_CACHE` names the run's cache (Experiment 1 reads it), and
  with neither, `CURRENT` is used.
"""
import json
import os

import ggp.game as _game

CURRENT = 'structural'
LEGACY = 'name'
REGISTRY = 'sampler_orders.json'
ENV = 'LGREF_SAMPLER_CACHE'


def _registry(cache):
    path = os.path.join(cache, REGISTRY)
    if os.path.exists(path):
        with open(path) as handle:
            return json.load(handle)
    return {}


def _cached(cache, game, key):
    return (os.path.isdir(os.path.join(cache, 'stream_{}_{}'.format(game, key)))
            or os.path.exists(os.path.join(cache, 'refs_{}_{}.pkl.gz'.format(game, key))))


def order_for(game, key, cache=None):
    """The order for `game` whose reference cache key is `key`."""
    cache = cache or os.environ.get(ENV)
    if not cache:
        return CURRENT
    known = _registry(cache).get('{}|{}'.format(game, key))
    if known:
        return known
    return LEGACY if _cached(cache, game, key) else CURRENT


def remember(cache, game, key, order):
    cache = cache or os.environ.get(ENV)
    if not cache:
        return
    os.makedirs(cache, exist_ok=True)
    reg = _registry(cache)
    name = '{}|{}'.format(game, key)
    if reg.get(name) not in (None, order):
        raise ValueError('{} already sampled with order {}, not {}'.format(game, reg[name], order))
    reg[name] = order
    tmp = os.path.join(cache, REGISTRY + '.tmp')
    with open(tmp, 'w') as handle:
        json.dump(reg, handle, indent=1, sort_keys=True)
    os.replace(tmp, os.path.join(cache, REGISTRY))


def use(order):
    """Every game built from now on draws in `order`."""
    if order not in _game.SAMPLING_ORDERS:
        raise ValueError(order)
    _game.SAMPLING_ORDER = order


def check_same(orders, game):
    """Scoring guard: the versions of one game must share one sample, hence one order. A record made
    before #654 has no order, which means 'name'."""
    got = {o or LEGACY for o in orders}
    if len(got) > 1:
        raise ValueError('versions of {} were measured with different sampler orders: {}'.format(
            game, sorted(got)))
    return got.pop() if got else LEGACY


def neutral(data):
    """Source bytes without their `# cache-neutral:begin` ... `# cache-neutral:end` blocks: code that by
    declaration never changes an existing cache entry's reference side, kept out of the cache key."""
    out, skip = [], False
    for line in data.split(b'\n'):
        s = line.strip()
        if s == b'# cache-neutral:begin':
            skip = True
            continue
        if s == b'# cache-neutral:end':
            skip = False
            continue
        if not skip:
            out.append(line)
    return b'\n'.join(out)
