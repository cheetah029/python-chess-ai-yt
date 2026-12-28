"""The Paper A benchmark: which games exist, and which set each is in.

First recorded before any Paper A result existed (#347). Revised once,
on 2026-11-27 (#358), at the user's instruction: there are exactly TWO
sets, development and test, and every game is in one of them or is
excluded with a reason. A game's set never changes again; the tests pin
both lists so a quiet edit fails the build.

AMENDED ON 2026-12-14 (#559), at the user's instruction: the three
excluded games joined DEVELOPMENT. They had been excluded because each
is in the family of a dev game (breakthrough5, tic-tac-toe). That rule
keeps a family out of TEST, where it would leak the answer; it never
kept a relative out of development, which keeps each family in one set.
This is the only change of set since #358, and it moves no game into or
out of the test or held-out sets. The tests pin the new lists, citing
#559.

THE UNIT OF SPLITTING IS THE GAME FAMILY. Two encodings of one game, or a
game and its variants, share almost every statement, so one in dev and
the other in test would leak the answer.

  dev       the method may be developed, tuned and debugged here.
            The plan's five (tic-tac-toe, Nim, Corridor, the two pilots),
            plus the two games already used to MAKE A CHOICE before
            Paper A: drop-three (a #315 tuning game) and Monty Hall (the
            #315 adoption decision). A game a choice was made on cannot
            be a test game. On 2026-12-05 (#491), after the V2.1 freeze
            and at the user's decision, LARGE games (300 or more
            statements) were added, because none of the seven had more
            than 75 statements. The seven are kept as FROZEN_DEV: every
            V1, V2.0 and V2.1 result was measured on them.
            Batch 3 (#578, 2026-12-14) added seven more development
            games (BATCH3_DEV), written before any grouping method was
            run on them; the records made before it cover
            DEV_BEFORE_578.
  test      never used for any choice. Games seen before Paper A but
            only ever REPORTED (skirmish, muddy children; the card and
            puzzle games, which were never scored against a grouping),
            and the nine games written after the freeze, named now so the
            list cannot be chosen after the results are seen.
            On 2026-12-15 (#588), after the V1-V2.2 freezes, two
            relatives of test games joined the test set by the family
            rule (TEST_BATCH3); records made before cover TEST_BEFORE_588.
  heldout   added on 2026-12-08, after every V2.x result on the test
            set was known (so the test set had been seen): six new games
            never grouped by any method until V2.3 is frozen, scored once
            in the declared final run. Never pooled with test. A second
            batch of six (HELDOUT_BATCH_2) joined on 2026-12-14 (#560).
            A third batch (HELDOUT_BATCH_3, #584) joined on 2026-12-15:
            seven games, then Monopoly, its eighth, in its own PR.
  excluded  a relative of a dev game, kept out of test. Empty since
            2026-12-14 (#559): the 3x4 Breakthrough and the two
            Kriegspiel tic-tac-toe games, the three it held, are now
            development games (RELATIVES_DEV).

Every reference grouping in this benchmark is written by Claude, the
same author as the method, and is PROVISIONAL until human annotators
label the games independently (docs/paper-a/annotation/).
"""

import contextlib
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OLD_GAMES = os.path.join(ROOT, 'identify', 'testgames')
NEW_GAMES = os.path.join(HERE, 'games')


class Game(object):
    __slots__ = ('name', 'split', 'family', 'role', 'path', 'note')

    def __init__(self, name, split, family, role, path, note=''):
        self.name = name
        self.split = split
        self.family = family
        self.role = role
        self.path = path
        self.note = note

    def __repr__(self):
        return '<Game {} {}>'.format(self.name, self.split)


def _old(name):
    return os.path.join(OLD_GAMES, name + '.gdl')


def _new(name):
    return os.path.join(NEW_GAMES, name + '.gdl')


SPLITS = ('dev', 'test', 'heldout', 'excluded')

GAMES = [
    # ---- dev: fixed by the user's plan
    Game('tictactoe', 'dev', 'tictactoe', 'control', _old('tictactoe'),
         'placement vs line detection vs ending'),
    Game('nim', 'dev', 'nim', 'control', _old('nim'),
         'taking objects vs turn alternation vs ending'),
    Game('corridor', 'dev', 'corridor', 'failure analysis',
         _old('corridor'), 'blocking and tempo merge into movement'),
    Game('breakthrough5', 'dev', 'breakthrough', 'pilot',
         _new('breakthrough5'),
         'movement and capture share one action and one board update'),
    Game('othello4', 'dev', 'othello', 'pilot', _new('othello4'),
         'outflanking decides placement and flips; availability decides '
         'passing and the end'),
    # ---- dev: used for a choice before Paper A, so never test
    Game('dropthree', 'dev', 'dropthree', 'used before Paper A',
         _old('dropthree'), 'a #315 TUNING game: a choice was made on it'),
    Game('montyhall', 'dev', 'montyhall', 'used before Paper A',
         _old('montyhall'),
         '#315 validation game: the adoption decision was made on it'),
    # ---- dev: LARGE games added on 2026-12-05 (#491), after the V1,
    # V2.0 and V2.1 freezes, at the user's decision. The user saw an
    # oversized V2.1 group on a held-out game (not a Paper A game); every
    # earlier dev game has at most 75 statements, so none could show
    # whether a method lumps many rules into one group. Written before
    # any grouping method was run on them.
    Game('homestead', 'dev', 'homestead', 'large',
         _new('homestead'),
         'large: an economy of many distinct actions, buildings and '
         'seasonal events sharing resource counters'),
    # ---- dev: BATCH 3 (2026-12-14, #578), at the user's decision: seven
    # more development games of kinds the set lacked (chance, hidden
    # hands, three players, simultaneous moves, one player, drops and
    # repetition), written before any grouping method was run on them.
    # connect_four is in drop-three's family, which is in development.
    Game('connect_four', 'dev', 'dropthree', 'batch 3', _new('connect_four'),
         'drop-three\'s family: 7x6 gravity, four in a row'),
    Game('drop_shogi_mini', 'dev', 'shogi', 'batch 3',
         _new('drop_shogi_mini'),
         'our own 3x4 drop shogi: drops, promotion, a fourfold-repetition '
         'draw with history in the state'),
    Game('dobutsu_shogi', 'dev', 'shogi', 'batch 3', _new('dobutsu_shogi'),
         'the published 3x4 shogi with its real rules and pieces: drops, '
         'promotion, the try, a threefold-repetition draw'),
    Game('race_dice', 'dev', 'race', 'batch 3', _new('race_dice'),
         'chance: a backgammon-like race with hits, blocks and bearing '
         'off; both dice must be used if possible'),
    Game('tricks_mini', 'dev', 'tricks', 'batch 3', _new('tricks_mini'),
         'three players, dealt hidden hands, follow suit, trumps'),
    Game('light_cycles_3p', 'dev', 'lightcycles', 'batch 3',
         _new('light_cycles_3p'),
         'three players moving at once; trails become walls'),
    Game('peg_solitaire', 'dev', 'pegsolitaire', 'batch 3',
         _new('peg_solitaire'), 'one player: jumps on the 33-hole cross'),
    # ---- dev since 2026-12-14 (#559): relatives of dev games, excluded
    # until then. Their family is already in development, so they could
    # never be test games; at the user's instruction they join dev.
    Game('breakthrough', 'dev', 'breakthrough', 'relative',
         _old('breakthrough'), '3x4 Breakthrough, same family as a pilot; '
         'advancing and capturing are separate actions'),
    Game('kriegtictactoe', 'dev', 'tictactoe', 'relative',
         _old('kriegtictactoe'), 'tic-tac-toe with hidden marks'),
    Game('kriegmnk_5_5_4', 'dev', 'tictactoe', 'relative',
         _old('kriegmnk_5_5_4'), 'a larger tic-tac-toe with hidden marks'),
    # ---- test: seen before Paper A, but never used for any choice
    Game('skirmish', 'test', 'skirmish', 'test', _old('skirmish'),
         '#315 test game; score published'),
    Game('muddychildren', 'test', 'muddychildren', 'test',
         _old('muddychildren'), '#315 test game; score published'),
    Game('kuhnpoker', 'test', 'kuhnpoker', 'test', _old('kuhnpoker'),
         'no reference grouping yet'),
    Game('leducholdem', 'test', 'leducholdem', 'test',
         _old('leducholdem'), 'no reference grouping yet'),
    Game('russiancards', 'test', 'russiancards', 'test',
         _old('russiancards'), 'no reference grouping yet'),
    Game('cherylsbirthday', 'test', 'cherylsbirthday', 'test',
         _old('cherylsbirthday'), 'no reference grouping yet'),
    # ---- test: written after the freeze (stage 5); named now
    Game('kalah_mini', 'test', 'kalah', 'test', _new('kalah_mini'),
         'sowing shared by capture and the extra turn'),
    Game('dotsboxes_2x2', 'test', 'dotsboxes', 'test',
         _new('dotsboxes_2x2'),
         'completing a box both scores and grants another turn'),
    Game('hex_3x3', 'test', 'hex', 'test', _new('hex_3x3'),
         'a connection win found by recursive path detection'),
    Game('checkers_4x4', 'test', 'checkers', 'test',
         _new('checkers_4x4'),
         'forced capture: capture availability restricts ordinary moves'),
    Game('foxgeese_mini', 'test', 'foxgeese', 'test',
         _new('foxgeese_mini'), 'asymmetric roles with different moves'),
    Game('chomp_3x3', 'test', 'chomp', 'test', _new('chomp_3x3'),
         'one action removes a whole region'),
    Game('synth_independent', 'test', 'synthetic', 'synthetic',
         _new('synth_independent'), 'generated: independent rules'),
    Game('synth_shared', 'test', 'synthetic', 'synthetic',
         _new('synth_shared'), 'generated: rules sharing a helper'),
    Game('synth_redundant', 'test', 'synthetic', 'synthetic',
         _new('synth_redundant'), 'generated: a redundant rule'),
    # ---- test: ADDED AFTER THE V1-V2.2 FREEZES (batch 3, 2026-12-15,
    # #588), by the family rule: relatives of test games belong in the
    # test set. Written before any grouping method was run on them.
    Game('checkers_8x8', 'test', 'checkers', 'test (post-freeze)',
         _new('checkers_8x8'), 'English draughts: forced capture, multiple '
         'jumps, kings; a third repetition draws'),
    Game('holdem_mini', 'test', 'leducholdem', 'test (post-freeze)',
         _new('holdem_mini'), 'a small hold\'em: hidden cards, chance, '
         'three betting rounds, two public cards'),
    # ---- held-out (2026-12-08): written after every grouping method's
    # runs, never grouped by any method until V2.3 is frozen; the bench
    # refuses them (lgref.identify.heldout_guard)
    Game('lightsout_3x3', 'heldout', 'lightsout', 'heldout',
         _new('lightsout_3x3'), 'one player: a puzzle with a step limit'),
    Game('goofspiel_3', 'heldout', 'goofspiel', 'heldout',
         _new('goofspiel_3'), 'simultaneous moves: sealed bids for prizes'),
    Game('pentago_lite', 'heldout', 'pentago', 'heldout',
         _new('pentago_lite'), 'two-part turns: place, then turn a '
         'quadrant'),
    Game('battleship_mini', 'heldout', 'battleship', 'heldout',
         _new('battleship_mini'), 'hidden information: secret ships, '
         'hit/miss percepts'),
    Game('snakesladders_mini', 'heldout', 'snakesladders', 'heldout',
         _new('snakesladders_mini'), 'chance: a random role rolls a die'),
    Game('domineering_4x4', 'heldout', 'domineering', 'heldout',
         _new('domineering_4x4'), 'asymmetric moves: upright and across '
         'dominoes'),
    # ---- held-out, SECOND BATCH (2026-12-14, #560): six more games from
    # families in no set, written after every grouping method's runs and
    # never grouped by any method until V2.3 is frozen; same guard
    Game('mastermind_mini', 'heldout', 'mastermind', 'heldout',
         _new('mastermind_mini'), 'hidden information: a secret code, '
         'black and white answer pegs'),
    Game('pig_dice', 'heldout', 'pig', 'heldout', _new('pig_dice'),
         'chance: roll or hold, a 1 busts the turn'),
    Game('liarsdice_mini', 'heldout', 'liarsdice', 'heldout',
         _new('liarsdice_mini'), 'hidden dice and chance: rising bids, '
         'a called bid is counted'),
    Game('konane_mini', 'heldout', 'konane', 'heldout',
         _new('konane_mini'), 'an opening of removals, then every move '
         'is a jumping capture'),
    Game('atarigo_3x3', 'heldout', 'go', 'heldout', _new('atarigo_3x3'),
         'capture by liberties: groups found by recursive connection'),
    Game('property_mini', 'heldout', 'property', 'heldout',
         _new('property_mini'), 'large: buying, rent, sets, stations, houses, '
         'mortgages, chance cards, jail; ends by bankruptcy alone'),
    # ---- held-out, BATCH 3 (2026-12-15, #584): written after every
    # grouping method's runs and never grouped by any method until V2.3
    # is frozen; same guard. Real games keep their real names and rules;
    # mini versions are labelled.
    Game('go_5x5', 'heldout', 'go', 'heldout', _new('go_5x5'),
         'Go on 5x5: captures, no suicide, simple ko, two passes end, area '
         'scoring; a third repetition ends drawn'),
    Game('gardner_minichess', 'heldout', 'chess', 'heldout',
         _new('gardner_minichess'), 'large: chess on 5x5 with check, '
         'promotion, mate and stalemate, fivefold and 75-move draws'),
    Game('stratego_mini', 'heldout', 'stratego', 'heldout',
         _new('stratego_mini'), 'hidden ranks and a hidden simultaneous '
         'setup; a third repetition draws'),
    Game('colonel_blotto_mini', 'heldout', 'blotto', 'heldout',
         _new('colonel_blotto_mini'), 'simultaneous allocation of troops '
         'over battlefields, three rounds'),
    Game('dominoes_double3', 'heldout', 'dominoes', 'heldout',
         _new('dominoes_double3'), 'hidden hands and chance: matching ends, '
         'drawing from the boneyard, a blocked count'),
    Game('yahtzee', 'heldout', 'yahtzee', 'heldout', _new('yahtzee'),
         'chance: the real dice game, rerolls, thirteen boxes, bonuses and '
         'the joker rules; totals as decimal digits'),
    Game('sealed_bid_auction', 'heldout', 'auction', 'heldout',
         _new('sealed_bid_auction'), 'private values from chance, '
         'simultaneous first-price sealed bids, a coin for ties'),
    Game('monopoly', 'heldout', 'property', 'heldout', _new('monopoly'),
         'large, chance: the real board game for two (rents, houses and '
         'hotels, cards, jail, mortgages, auctions, debts, bankruptcy), no '
         'trading, the rulebook\'s time limit at 400 turns; money as '
         'decimal digits'),
]

#: The held-out games of the second batch (#560, 2026-12-14).
HELDOUT_BATCH_2 = ('mastermind_mini', 'pig_dice', 'liarsdice_mini',
                   'konane_mini', 'atarigo_3x3', 'property_mini')

BY_NAME = {g.name: g for g in GAMES}

#: The development set as it stood at the V1, V2.0 and V2.1 freezes.
#: Every recorded result of those versions was measured on exactly these
#: seven games; code and tests that reproduce or pin those results use
#: this tuple, not `in_split('dev')`, which has grown since (#491).
FROZEN_DEV = ('tictactoe', 'nim', 'corridor', 'breakthrough5', 'othello4',
              'dropthree', 'montyhall')


def frozen_split(split):
    """The games of `split` as at the V1, V2.0 and V2.1 freezes: the
    set every recorded result of those versions covers. The development
    set has grown (#491) and so has the test set (#588)."""
    if split == 'dev':
        return list(FROZEN_DEV)
    if split == 'test':
        return list(TEST_BEFORE_588)
    return in_split(split)


#: Test games added after the V1-V2.2 freezes (#588, 2026-12-15).
TEST_BATCH3 = ('checkers_8x8', 'holdem_mini')

#: The test set before #588: every recorded run on the test set covers
#: exactly these fifteen games.
TEST_BEFORE_588 = tuple(g.name for g in GAMES
                        if g.split == 'test' and g.name not in TEST_BATCH3)


#: The held-out games of batch 3 (#584, 2026-12-15).
HELDOUT_BATCH_3 = ('go_5x5', 'gardner_minichess', 'stratego_mini',
                   'colonel_blotto_mini', 'dominoes_double3', 'yahtzee',
                   'sealed_bid_auction', 'monopoly')

#: Development games added after the V2.1 freeze (#491, 2026-12-05).
LARGE_DEV = ('homestead',)

#: Relatives of dev games, excluded until 2026-12-14, then moved into
#: development at the user's instruction (#559).
RELATIVES_DEV = ('breakthrough', 'kriegtictactoe', 'kriegmnk_5_5_4')

#: The development set before #559 (2026-12-14): every recorded run on
#: the development set up to then covers exactly these games.
DEV_BEFORE_559 = FROZEN_DEV + LARGE_DEV

#: Development games of batch 3 (#578, 2026-12-14).
BATCH3_DEV = ('connect_four', 'drop_shogi_mini', 'dobutsu_shogi', 'race_dice',
              'tricks_mini', 'light_cycles_3p', 'peg_solitaire')

#: The development set before batch 3 (#578): every recorded run on the
#: development set up to then covers exactly these games.
DEV_BEFORE_578 = DEV_BEFORE_559 + RELATIVES_DEV


def game(name):
    return BY_NAME[name]


# ---- frozen copies: games as they were when a record was made -------------
#
# A change to a game after records were made on it (#575: limits added
# only to force an end were removed; #579: missing goal values added)
# must not change those records. The
# description, sheet, variants and kinds of each changed game are kept,
# as they were, under frozen/<stage>/, and code that reproduces a record
# made before the change reads them under `as_of(stage)`. Everything
# else, and every new run, reads the current files.

FROZEN_DIR = os.path.join(HERE, 'frozen')

#: {stage: games whose files changed at that stage}, in the order the
#: stages happened. 'before575': the records of V1 to V2.2 and every
#: recorded test-set or held-out number made before #575 (2026-12-14).
#: 'before579': the same records on the four development games whose
#: missing goal values #579 added (2026-12-15).
FROZEN_COPIES = {
    'before575': ('checkers_4x4', 'foxgeese_mini', 'skirmish',
                  'lightsout_3x3', 'snakesladders_mini'),
    'before579': ('tictactoe', 'nim', 'corridor', 'dropthree'),
    # #627 (2026-12-20) changed no game file: it changed how the removal
    # check samples its states (`v22_display.full_state_set`). Records
    # made before then read the old sampler, every random game stopped
    # at 200 plies, under this stage.
    'before627': (),
    # #630 (2026-12-20) changed no game file either: the targeted
    # experiments' state set (`behaviour.state_set`) and `validity`'s
    # own-play games stopped at 200 plies before it. 'before627' implies
    # this stage too (`behaviour.old_sampler`).
    'before630': (),
    # #663 (2026-12-27): 13 statements of these games were no valid GDL (a
    # variable that no positive condition gives a value). The repaired files
    # play the same game; their text, and so their groups, differ.
    'before663': ('corridor', 'othello4', 'drop_shogi_mini', 'dobutsu_shogi',
                  'skirmish', 'dotsboxes_2x2', 'liarsdice_mini',
                  'property_mini', 'monopoly',
                  # valid, but a hold (pig_dice) or a checker move (race_dice)
                  # was not announced: a player could not know their own
                  # moves. One message added to each.
                  'pig_dice', 'race_dice'),
}

#: Every stage, oldest first: what a record made before every change
#: reads (V1 to V2.2, the V2.0/V2.1 reviews, the human-check items).
ALL_STAGES = tuple(FROZEN_COPIES)

_AS_OF = []


@contextlib.contextmanager
def as_of(*stages):
    """Within the block, the games changed at each of `stages` are read
    as they were before that change: their description (`game_path`),
    reference sheet, targeted and full-coverage variants and kinds. A
    game frozen at several stages in force reads its EARLIEST copy (the
    oldest stage, in `FROZEN_COPIES` order): a record made before the
    first change saw that copy."""
    if not stages:
        raise ValueError('as_of needs at least one stage')
    for stage in stages:
        if stage not in FROZEN_COPIES:
            raise KeyError('no frozen copies for {!r}'.format(stage))
    _AS_OF.extend(stages)
    try:
        yield
    finally:
        del _AS_OF[len(_AS_OF) - len(stages):]


def frozen_stage(name):
    """The stage whose frozen copy of `name` is in force, or None: the
    earliest stage in force that froze `name`."""
    for stage in FROZEN_COPIES:
        if stage in _AS_OF and name in FROZEN_COPIES[stage]:
            return stage
    return None


def stage_in_force(stage):
    """Is `stage` in force (inside `as_of(..., stage, ...)`)?"""
    if stage not in FROZEN_COPIES:
        raise KeyError('no stage {!r}'.format(stage))
    return stage in _AS_OF


def frozen_file(stage, *parts):
    return os.path.join(FROZEN_DIR, stage, *parts)


def frozen_game_path(name, stage):
    """The frozen copy of `name`'s description at `stage`."""
    if name not in FROZEN_COPIES[stage]:
        raise KeyError('{} has no frozen copy at {}'.format(name, stage))
    return frozen_file(stage, 'games', name + '.gdl')


def resource_path(kind, name, filename, current):
    """`current`, or the frozen copy of `filename` (in `kind`) when a
    frozen stage is in force for game `name`."""
    stage = frozen_stage(name)
    return frozen_file(stage, kind, filename) if stage else current


def game_path(name):
    stage = frozen_stage(name)
    if stage:
        return frozen_game_path(name, stage)
    return BY_NAME[name].path


def in_split(split):
    return [g.name for g in GAMES if g.split == split]


def existing(split=None):
    """Names of games whose description file exists, optionally in one
    set. A fresh test game is listed before it is written. With no set
    named, the held-out games are left out: they are listed only when
    asked for by name (`existing('heldout')`), so no default run reaches
    them (lgref.identify.heldout_guard refuses them anyway)."""
    return [g.name for g in GAMES
            if (g.split == split if split is not None
                else g.split != 'heldout')
            and os.path.exists(g.path)]
