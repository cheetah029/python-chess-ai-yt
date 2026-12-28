"""Monopoly, the eighth held-out game of batch 3 (#584, 2026-12-15).

The GDL agrees with its plain-Python simulator (lgref.bench.simulators
.Monopoly) on random games played to their natural end and on
hand-built states for every card of both decks, every jail case, the
auction's paths, the debt phase and every bankruptcy path, building and
selling evenly, mortgages, the rents and the time limit. Each
hand-built test also checks the answer the rules in plain words give,
so a misreading shared by both implementations shows up here.

The full comparison of 50 random games (every state, every joint move)
takes about 12 minutes and is recorded in docs/paper-a/protocol.md;
the default run here plays 2 games (about 30 s). No ply limit is used:
every game ends by bankruptcy or by the rulebook's time limit at 400
turns. Money is six decimal digits: the header proves no player's cash
passes 725,845, and the test below checks that 999,999 is never
reached. Both implementations were written by Claude, so agreement
rules out encoding slips, not a shared misreading. No grouping method
is run here, and none may be (the guard refuses).
"""

import random

import pytest

import lgref  # noqa: F401  (puts src/ on the path)
from lgref.bench import catalog, probes, wellformed
from lgref.bench.simulators import SIMULATORS
from lgref.identify.clauses import load

GAME = 'monopoly'
STATEMENTS = 799      # 796 until #663
SIM = SIMULATORS[GAME]()
#: The cash bound proved in the header.
BOUND = 725845
NOOPS = {'car': 'noop', 'hat': 'noop', 'random': 'noop'}


def _text():
    with open(catalog.game_path(GAME)) as handle:
        return handle.read()


_GAME = []


def _game():
    if not _GAME:
        _GAME.append(wellformed.open_game(_text()))
    return _GAME[0]


def _digits(n, k=6):
    return ','.join(str(n).rjust(k, '0'))


def state(turn='car', flags='mayroll', pos=None, cash=None, owner=None,
          houses=None, hotels='', mortgaged='', jailed=None, holds='',
          unused=None, played=10, extra=''):
    """A full state as infix facts: by default car's turn at its start,
    both on go with 1,500, nothing owned, both decks full."""
    pos = dict({'car': 'go', 'hat': 'go'}, **(pos or {}))
    cash = dict({'car': 1500, 'hat': 1500}, **(cash or {}))
    facts = ['turn({})'.format(turn)] if turn else []
    facts += flags.split()
    facts += ['pos({},{})'.format(p, s) for p, s in pos.items()]
    facts += ['cash({},{})'.format(p, _digits(n)) for p, n in cash.items()]
    facts += ['owner({},{})'.format(s, p) for s, p in (owner or {}).items()]
    houses = houses or {}
    facts += ['houses({},{})'.format(s, n) for s, n in houses.items()]
    facts += ['hotel({})'.format(s) for s in hotels.split()]
    facts += ['mortgaged({})'.format(s) for s in mortgaged.split()]
    facts += ['jailed({},{})'.format(p, n) for p, n in (jailed or {}).items()]
    facts += ['holds({})'.format(h) for h in holds.split()]
    facts += ['bankhouses({})'.format(32 - sum(houses.values())),
              'bankhotels({})'.format(12 - len(hotels.split())),
              'played({})'.format(_digits(played, 3))]
    if unused is None:
        unused = {d: [c for c in SIM.DECKS[d]
                      if not ('get_out_of_jail_free' == c and d in holds)]
                  for d in SIM.DECKS}
    for d, cards in unused.items():
        facts += ['unused({},{})'.format(d, c) for c in cards]
    return ' '.join(facts + extra.split())


def _at(facts):
    """Point the game at a state given as infix text or as facts."""
    if not isinstance(facts, str):
        return wellformed.at(_game(), frozenset(facts))
    return wellformed.at(_game(), frozenset(probes._state(facts)))


def _legal(facts, role):
    return set(_at(facts).legal_moves(role))


def step(facts, **moves):
    """The GDL successor, checked equal to the simulator's, of `facts`
    under the given moves (noop for the others); the legal moves of
    every role are checked equal too."""
    game = _at(facts)
    start = frozenset(game.state)
    for role in game.roles:
        assert sorted(game.legal_moves(role), key=repr) == sorted(
            SIM.legal(start, role), key=repr), role
    joint = dict(NOOPS)
    joint.update({r: probes._term(m) for r, m in moves.items()})
    after = wellformed.successor(game, start, joint)
    assert after == SIM.next(start, joint), (
        sorted(after - SIM.next(start, joint)),
        sorted(SIM.next(start, joint) - after))
    return after


def has(after, fact):
    return probes._fact(probes._term(fact)) in after


def cash_of(after, player):
    return [int(''.join(f[2:])) for f in after
            if f[0] == 'cash' and f[1] == player][0]


# ---- the description ---------------------------------------------------

def test_infix_loads_and_starts_with_the_opening_roll():
    text = _text()
    assert '(<=' not in text and 'HELD-OUT' in text and '#584' in text
    assert 'no trading' in text and "time-limit game" in text
    assert '725,845' in text
    assert len(load(catalog.game_path(GAME))) == STATEMENTS
    start = wellformed.open_game(text)
    assert start.state == set(SIM.initial())
    assert sorted(start.legal_moves('random')) == [('first', 'car'),
                                                   ('first', 'hat')]
    assert start.legal_moves('car') == ['noop']
    after = wellformed.successor(start, start.state, dict(
        NOOPS, random=('first', 'hat')))
    assert ('turn', 'hat') in after and ('mayroll',) in after


def test_the_real_board():
    sq = SIM.SQUARES
    assert len(sq) == 40 and sq[0] == 'go' and sq[10] == 'jail'
    assert sq[20] == 'free_parking' and sq[30] == 'go_to_jail'
    assert sq[39] == 'boardwalk' and sq[5] == 'reading_railroad'
    assert sum(SIM.price(s) for s in sq if SIM.kind(s)) == 5690
    assert sum(SIM.mortgage_value(s) for s in sq if SIM.kind(s)) == 2845
    assert 3000 + 1800 * 400 + 2845 == BOUND
    assert SIM.unmortgage_price('park_place') == 193
    assert SIM.unmortgage_price('water_works') == 83
    assert len(SIM.DECKS['chance']) == 16 == len(SIM.DECKS['community_chest'])


# ---- random games to their end --------------------------------------------

def _compare(games, seed):
    text = _text()
    states, _mode = wellformed.walk(text, games=games, seed=seed,
                                    max_plies=10 ** 6)
    return states, wellformed.check(text, states, SIM)


def test_agrees_with_simulator_on_two_random_games():
    states, problems = _compare(2, 1)
    assert len(states) > 3000
    assert problems == []


def _sim_games(n, seed=9000):
    out = []
    for i in range(n):
        rng = random.Random(seed + i)  # nosec B311: play
        s, plies, top = SIM.initial(), 0, 0
        while not SIM.terminal(s):
            s = SIM.next(s, {r: rng.choice(SIM.legal(s, r))
                             for r in SIM.roles})
            plies += 1
            top = max([top] + [int(''.join(f[2:])) for f in s
                               if f[0] == 'cash'])
        out.append((plies, s, top))
    return out


def test_games_end_and_cash_never_reaches_the_top():
    """Every game ends by bankruptcy or at the 400th turn, and no cash
    comes near the six-digit top (the bound proved is 725,845)."""
    for plies, s, top in _sim_games(20):
        r = SIM._read(s)
        assert r['bankrupt'] or r['played'] == 400
        assert top <= BOUND


def test_a_large_cash_still_adds_up():
    big = state(pos={'car': 'boardwalk'}, flags='rolling',
                cash={'car': BOUND})
    after = step(big, random='dice(1,2)')
    assert cash_of(after, 'car') == BOUND + 200


# ---- every card of both decks ---------------------------------------------

def _drawing(square, **kw):
    return state(flags='mayroll arrived', pos={'car': square}, **kw)


#: card -> (square drawn on, facts that must hold after, car's cash after)
CHANCE = {
    'advance_to_boardwalk': ('chance_1', 'pos(car,boardwalk) arrived', 1500),
    'advance_to_go': ('chance_1', 'pos(car,go) arrived', 1700),
    'advance_to_illinois_avenue': ('chance_3', 'pos(car,illinois_avenue)',
                                   1700),
    'advance_to_st_charles_place': ('chance_2', 'pos(car,st_charles_place)',
                                    1700),
    # Reading Railroad lies behind every chance square: always via go
    'trip_to_reading_railroad': ('chance_1', 'pos(car,reading_railroad)',
                                 1700),
    'nearest_railroad_a': ('chance_1', 'pos(car,pennsylvania_railroad) '
                           'bonus(railroad)', 1500),
    'nearest_railroad_b': ('chance_3', 'pos(car,reading_railroad) '
                           'bonus(railroad)', 1700),
    'nearest_utility': ('chance_2', 'pos(car,water_works) bonus(utility)',
                        1500),
    'bank_dividend': ('chance_1', 'pos(car,chance_1)', 1550),
    'building_loan': ('chance_1', 'pos(car,chance_1)', 1650),
    'get_out_of_jail_free': ('chance_1', 'holds(car,chance)', 1500),
    'go_back_three': ('chance_3', 'pos(car,community_chest_3) arrived',
                      1500),
    'go_to_jail': ('chance_2', 'pos(car,jail) jailed(car,0)', 1500),
    'general_repairs': ('chance_1', 'pos(car,chance_1)', 1500),
    'speeding_fine': ('chance_1', 'owe(car,bank,0,0,0,0,1,5)', 1500),
    'chairman_of_the_board': ('chance_1', 'owe(car,hat,0,0,0,0,5,0)', 1500),
}
CHEST = {
    'advance_to_go': ('community_chest_2', 'pos(car,go)', 1700),
    'bank_error': ('community_chest_1', '', 1700),
    'doctors_fee': ('community_chest_1', 'owe(car,bank,0,0,0,0,5,0)', 1500),
    'sale_of_stock': ('community_chest_1', '', 1550),
    'get_out_of_jail_free': ('community_chest_1', 'holds(car,community_chest)',
                             1500),
    'go_to_jail': ('community_chest_3', 'pos(car,jail) jailed(car,0)', 1500),
    'holiday_fund': ('community_chest_1', '', 1600),
    'income_tax_refund': ('community_chest_1', '', 1520),
    'birthday': ('community_chest_1', 'owe(hat,car,0,0,0,0,1,0)', 1500),
    'life_insurance': ('community_chest_1', '', 1600),
    'hospital_fees': ('community_chest_1', 'owe(car,bank,0,0,0,1,0,0)', 1500),
    'school_fees': ('community_chest_1', 'owe(car,bank,0,0,0,0,5,0)', 1500),
    'consultancy_fee': ('community_chest_1', '', 1525),
    'street_repairs': ('community_chest_1', '', 1500),
    'beauty_contest': ('community_chest_1', '', 1510),
    'inheritance': ('community_chest_1', '', 1600),
}


@pytest.mark.parametrize('deck,card', [('chance', c) for c in CHANCE] +
                         [('community_chest', c) for c in CHEST])
def test_every_card(deck, card):
    square, holds, money = (CHANCE if deck == 'chance' else CHEST)[card]
    before = _drawing(square)
    assert ('draw', card) in _legal(before, 'random')
    after = step(before, random='draw({})'.format(card))
    for fact in holds.split():
        assert has(after, fact), fact
    assert cash_of(after, 'car') == money
    assert not has(after, 'unused({},{})'.format(deck, card))
    if card == 'go_to_jail':
        assert not has(after, 'mayroll') and not has(after, 'arrived')
    if card in ('bank_dividend', 'bank_error'):
        assert not has(after, 'arrived')


def test_repairs_count_houses_and_hotels():
    own = {s: 'car' for s in ('mediterranean_avenue', 'baltic_avenue',
                              'oriental_avenue', 'vermont_avenue',
                              'connecticut_avenue')}
    built = dict(houses={'mediterranean_avenue': 2, 'baltic_avenue': 3},
                 hotels='oriental_avenue vermont_avenue connecticut_avenue')
    after = step(_drawing('chance_1', owner=own, **built),
                 random='draw(general_repairs)')
    assert has(after, 'owe(car,bank,0,0,0,4,2,5)')      # 5x25 + 3x100
    after = step(_drawing('community_chest_1', owner=own, **built),
                 random='draw(street_repairs)')
    assert has(after, 'owe(car,bank,0,0,0,5,4,5)')      # 5x40 + 3x115
    # the other player's buildings cost nothing
    other = {s: 'hat' for s in own}
    after = step(_drawing('chance_1', owner=other, **built),
                 random='draw(general_repairs)')
    assert not any(f[0] == 'owe' for f in after)


def test_an_empty_deck_is_reshuffled_without_a_kept_card():
    empty = {'chance': [], 'community_chest': list(SIM.DECKS[
        'community_chest'])}
    before = _drawing('chance_1', unused=empty, holds='hat,chance')
    draws = {m[1] for m in _legal(before, 'random')}
    assert draws == set(SIM.DECKS['chance']) - {'get_out_of_jail_free'}
    after = step(before, random='draw(bank_dividend)')
    left = {f[2] for f in after if f[0] == 'unused' and f[1] == 'chance'}
    assert left == draws - {'bank_dividend'}
    # one card left: only it can be drawn
    before = _drawing('chance_1', unused={'chance': ['go_back_three'],
                                          'community_chest': []})
    assert _legal(before, 'random') == {('draw', 'go_back_three')}


def test_nearest_railroad_pays_double_and_utility_throws():
    rail = state(flags='mayroll arrived bonus(railroad)',
                 pos={'car': 'pennsylvania_railroad'},
                 owner={'pennsylvania_railroad': 'hat',
                        'reading_railroad': 'hat'})
    after = step(rail, car='pay')                  # 2 x 50
    assert cash_of(after, 'car') == 1400 and cash_of(after, 'hat') == 1600
    util = state(flags='mayroll arrived bonus(utility)',
                 pos={'car': 'water_works'}, owner={'water_works': 'hat'},
                 extra='rolled(1,1)')
    assert len(_legal(util, 'random')) == 36
    assert _legal(util, 'car') == {'noop'}
    thrown = step(util, random='dice(6,5)')
    assert has(thrown, 'thrown(6,5)') and has(thrown, 'arrived')
    after = step(thrown, car='pay')                # 10 x 11
    assert cash_of(after, 'car') == 1390
    assert not has(after, 'thrown(6,5)') and not has(after, 'bonus(utility)')


# ---- moving, doubles and jail ----------------------------------------------

def test_passing_go_and_doubles_roll_again():
    after = step(state(flags='rolling', pos={'car': 'park_place'}),
                 random='dice(1,3)')
    assert has(after, 'pos(car,mediterranean_avenue)')
    assert cash_of(after, 'car') == 1700 and not has(after, 'mayroll')
    after = step(state(flags='rolling'), random='dice(2,2)')
    assert has(after, 'pos(car,income_tax)') and has(after, 'mayroll')
    assert has(after, 'doubles(1)')
    after = step(state(flags='rolling doubles(1)'), random='dice(3,3)')
    assert has(after, 'doubles(2)') and has(after, 'mayroll')


def test_third_double_goes_to_jail():
    after = step(state(flags='rolling doubles(2)'), random='dice(4,4)')
    assert has(after, 'pos(car,jail)') and has(after, 'jailed(car,0)')
    assert not has(after, 'mayroll') and not has(after, 'doubles(2)')
    assert cash_of(after, 'car') == 1500


def test_go_to_jail_square():
    after = step(state(flags='rolling', pos={'car': 'water_works'}),
                 random='dice(1,1)')
    assert has(after, 'pos(car,jail)') and has(after, 'jailed(car,0)')
    assert not has(after, 'mayroll') and not has(after, 'arrived')


def _jail(n=0, **kw):
    return state(pos={'car': 'jail'}, jailed={'car': n}, **kw)


def test_jail_choices_before_rolling():
    moves = _legal(_jail(holds='car,chance'), 'car')
    assert {'roll', 'pay_fine', ('use_card', 'chance')} <= moves
    assert 'pay_fine' not in _legal(_jail(cash={'car': 49}), 'car')
    after = step(_jail(), car='pay_fine')
    assert cash_of(after, 'car') == 1450 and has(after, 'mayroll')
    assert not any(f[0] == 'jailed' and f[1] == 'car' for f in after)
    after = step(_jail(holds='car,chance'), car='use_card(chance)')
    assert not has(after, 'holds(car,chance)')
    assert not has(after, 'unused(chance,get_out_of_jail_free)')


def test_jail_rolls():
    rolling = _jail(1, flags='rolling')
    after = step(rolling, random='dice(1,2)')
    assert has(after, 'jailed(car,2)') and has(after, 'pos(car,jail)')
    assert not has(after, 'mayroll')
    after = step(rolling, random='dice(3,3)')      # doubles free, no reroll
    assert has(after, 'pos(car,st_james_place)')
    assert not has(after, 'mayroll') and not has(after, 'doubles(1)')
    after = step(_jail(2, flags='rolling'), random='dice(1,2)')
    assert has(after, 'owe(car,bank,0,0,0,0,5,0)')     # pays, then moves
    assert has(after, 'pos(car,states_avenue)') and has(after, 'arrived')
    # the fine is settled before the square
    assert _legal(after, 'car') >= {'pay'}
    paid = step(after, car='pay')
    assert cash_of(paid, 'car') == 1450 and has(paid, 'arrived')
    assert {'buy', 'decline'} <= _legal(paid, 'car')


def test_the_other_players_jail_is_kept():
    after = step(state(flags='rolling', jailed={'hat': 1},
                       pos={'hat': 'jail'}), random='dice(1,2)')
    assert has(after, 'jailed(hat,1)')


# ---- buying and the auction ------------------------------------------------

def _landed(square, **kw):
    return state(flags='mayroll arrived', pos={'car': square}, **kw)


def test_buying_and_raising_money_to_buy():
    after = step(_landed('boardwalk'), car='buy')
    assert has(after, 'owner(boardwalk,car)') and cash_of(after, 'car') == 1100
    poor = _landed('boardwalk', cash={'car': 300},
                   owner={'reading_railroad': 'car'})
    moves = _legal(poor, 'car')
    assert 'buy' not in moves and ('mortgage', 'reading_railroad') in moves
    after = step(poor, car='mortgage(reading_railroad)')
    assert 'buy' in _legal(after, 'car')


def test_auction_paths():
    after = step(_landed('boardwalk'), car='decline')
    assert has(after, 'auction(boardwalk)') and has(after, 'bidder(hat)')
    assert has(after, 'bid(0,0,0,0,0,0)') and not has(after, 'arrived')
    raised = step(after, hat='raise(100)')
    assert has(raised, 'leader(hat)') and has(raised, 'bidder(car)')
    won = step(raised, car='drop')
    assert has(won, 'owner(boardwalk,hat)') and cash_of(won, 'hat') == 1400
    assert not any(f[0] in ('auction', 'bid', 'bidder', 'leader')
                   for f in won)
    # the first bidder drops: the other may bid once, or the bank keeps it
    last = step(after, hat='drop')
    assert has(last, 'lastcall') and has(last, 'bidder(car)')
    won = step(last, car='raise(1)')
    assert has(won, 'owner(boardwalk,car)') and cash_of(won, 'car') == 1499
    kept = step(last, car='drop')
    assert not any(f[0] == 'owner' for f in kept)
    assert not any(f[0] in ('auction', 'lastcall', 'bidder') for f in kept)


def test_a_raise_is_bounded_by_cash():
    bidding = state(flags='mayroll', cash={'hat': 60},
                    extra='auction(boardwalk) bid(0,0,0,0,5,5) bidder(hat) '
                          'leader(car)')
    assert _legal(bidding, 'hat') == {'drop', ('raise', '1')}


# ---- rents -----------------------------------------------------------------

def _rent(square, owner, **kw):
    s = _landed(square, owner=owner, **kw)
    return 1500 - cash_of(step(s, car='pay'), 'car')


def test_rents():
    assert _rent('baltic_avenue', {'baltic_avenue': 'hat'}) == 4
    browns = {'baltic_avenue': 'hat', 'mediterranean_avenue': 'hat'}
    assert _rent('baltic_avenue', browns) == 8           # whole group
    assert _rent('baltic_avenue', browns,
                 mortgaged='mediterranean_avenue') == 8  # still doubled
    assert _rent('baltic_avenue', browns,
                 houses={'baltic_avenue': 3,
                         'mediterranean_avenue': 3}) == 180
    assert _rent('baltic_avenue', browns, hotels='baltic_avenue',
                 houses={'mediterranean_avenue': 4}) == 450
    rails = {r: 'hat' for r in SIM.RAILROADS[:3]}
    assert _rent('short_line', dict(rails, short_line='hat'),
                 mortgaged='reading_railroad') == 200   # mortgaged counts
    assert _rent('reading_railroad', rails) == 100
    assert _rent('water_works', {'water_works': 'hat'},
                 extra='rolled(3,4)') == 28
    assert _rent('water_works', {'water_works': 'hat',
                                 'electric_company': 'hat'},
                 extra='rolled(3,4)') == 70
    assert _rent('income_tax', {}) == 200
    assert _rent('luxury_tax', {}) == 100
    # mortgaged and own properties charge nothing
    s = _landed('baltic_avenue', owner={'baltic_avenue': 'hat'},
                mortgaged='baltic_avenue')
    assert 'pay' not in _legal(s, 'car') and 'roll' in _legal(s, 'car')


# ---- building, selling, mortgages ------------------------------------------

BROWNS = {'baltic_avenue': 'car', 'mediterranean_avenue': 'car'}


def test_even_building_and_the_hotel():
    moves = _legal(state(owner=BROWNS), 'car')
    assert {('build', 'baltic_avenue'),
            ('build', 'mediterranean_avenue')} <= moves
    uneven = state(owner=BROWNS, houses={'baltic_avenue': 1})
    moves = _legal(uneven, 'car')
    assert ('build', 'baltic_avenue') not in moves
    assert ('sell_house', 'baltic_avenue') in moves
    full = state(owner=BROWNS, houses={'baltic_avenue': 4,
                                       'mediterranean_avenue': 4})
    after = step(full, car='build(baltic_avenue)')
    assert has(after, 'hotel(baltic_avenue)') and has(after, 'bankhouses(28)')
    assert has(after, 'bankhotels(11)') and cash_of(after, 'car') == 1450
    assert ('build', 'baltic_avenue') not in _legal(
        state(owner=BROWNS, mortgaged='mediterranean_avenue'), 'car')
    assert ('build', 'baltic_avenue') not in _legal(
        state(owner=BROWNS, extra='')
        .replace('bankhouses(32)', 'bankhouses(0)'), 'car')


def test_selling_and_the_housing_shortage():
    hotel = state(owner=BROWNS, hotels='baltic_avenue',
                  houses={'mediterranean_avenue': 4})
    after = step(hotel, car='sell_hotel(baltic_avenue)')
    assert has(after, 'houses(baltic_avenue,4)')
    assert cash_of(after, 'car') == 1525
    short = hotel.replace('bankhouses(28)', 'bankhouses(3)')
    assert ('sell_hotel', 'baltic_avenue') not in _legal(short, 'car')
    assert ('sell_house', 'mediterranean_avenue') not in _legal(hotel, 'car')


def test_mortgages():
    owned = state(owner={'park_place': 'car'})
    after = step(owned, car='mortgage(park_place)')
    assert has(after, 'mortgaged(park_place)')
    assert cash_of(after, 'car') == 1675
    after = step(state(owner={'park_place': 'car'}, mortgaged='park_place'),
                 car='unmortgage(park_place)')
    assert cash_of(after, 'car') == 1307                # 175 + 10%, up
    built = state(owner=BROWNS, houses={'baltic_avenue': 1})
    assert ('mortgage', 'mediterranean_avenue') not in _legal(built, 'car')


# ---- debts and bankruptcy --------------------------------------------------

def test_debts_and_every_bankruptcy_path():
    # rent with nothing to raise: only bankruptcy
    broke = _landed('boardwalk', cash={'car': 10},
                    owner={'boardwalk': 'hat'})
    assert _legal(broke, 'car') == {'bankrupt'}
    after = step(broke, car='bankrupt')
    game = wellformed.at(_game(), after)
    assert game.is_terminal() and SIM.terminal(after)
    assert wellformed.goal_values(game, 'hat') == {100}
    assert wellformed.goal_values(game, 'car') == {0}
    assert SIM.goals(after)['hat'] == {100}
    # something to mortgage: raise money first, no bankruptcy yet
    owing = _landed('boardwalk', cash={'car': 10},
                    owner={'boardwalk': 'hat', 'short_line': 'car'})
    assert _legal(owing, 'car') == {('mortgage', 'short_line')}
    after = step(owing, car='mortgage(short_line)')
    assert has(after, 'arrived') and _legal(after, 'car') == {'pay'}
    paid = step(after, car='pay')
    assert cash_of(paid, 'car') == 60 and cash_of(paid, 'hat') == 1550
    # the opponent's birthday gift, owed during car's turn
    gift = state(flags='mayroll', cash={'hat': 5},
                 extra='owe(hat,car,0,0,0,0,1,0)')
    assert _legal(gift, 'hat') == {'bankrupt'}
    assert _legal(gift, 'car') == {'noop'}
    after = step(state(flags='mayroll', extra='owe(hat,car,0,0,0,0,1,0)'),
                 hat='pay')
    assert cash_of(after, 'hat') == 1490 and cash_of(after, 'car') == 1510
    # a card's fee and the jail fine to the bank
    fee = state(flags='mayroll', cash={'car': 0},
                extra='owe(car,bank,0,0,0,0,1,5)')
    assert _legal(fee, 'car') == {'bankrupt'}
    # selling buildings raises money, evenly
    built = _landed('boardwalk', cash={'car': 10},
                    owner=dict(BROWNS, boardwalk='hat'),
                    houses={'baltic_avenue': 2, 'mediterranean_avenue': 1})
    assert _legal(built, 'car') == {('sell_house', 'baltic_avenue')}


# ---- the time limit --------------------------------------------------------

def _ended(**kw):
    s = state(flags='', played=399, **kw)
    return step(s, car='end')


def _goals(after):
    game = wellformed.at(_game(), after)
    assert game.is_terminal()
    return {r: wellformed.goal_values(game, r) for r in ('car', 'hat')}


def test_the_time_limit_counts_assets_as_the_rulebook_says():
    after = _ended()
    assert has(after, 'played(4,0,0)') and SIM.terminal(after)
    assert _goals(after) == {'car': {50}, 'hat': {50}}
    # car: 1,000 cash + Boardwalk 400 and Park Place 350, a house on
    # each at 200 = 2,150; hat: 1,500 cash + Short Line 200 = 1,700
    after = _ended(cash={'car': 1000}, owner={
        'boardwalk': 'car', 'park_place': 'car', 'short_line': 'hat'},
        houses={'boardwalk': 1, 'park_place': 1})
    assert SIM.assets(SIM._read(after), 'car') == 1000 + 400 + 350 + 400
    assert _goals(after) == {'car': {100}, 'hat': {0}}
    after = _ended(cash={'car': 1000}, owner={
        'boardwalk': 'car', 'park_place': 'hat', 'short_line': 'hat'},
        mortgaged='park_place')
    assert SIM.assets(SIM._read(after), 'hat') == 1500 + 175 + 200
    assert _goals(after) == {'car': {0}, 'hat': {100}}
    # a hotel counts as five houses
    after = _ended(cash={'car': 500}, owner={
        'baltic_avenue': 'car', 'mediterranean_avenue': 'car'},
        hotels='baltic_avenue mediterranean_avenue')
    assert SIM.assets(SIM._read(after), 'car') == 500 + 120 + 500
    assert _goals(after)['hat'] == {100}
