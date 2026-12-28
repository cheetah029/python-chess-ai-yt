"""Reference groupings on statement sheets, and the annotation packet.

A REFERENCE GROUPING says, for every statement of a game, which rules
it belongs to -- none, one, or several -- and whether the call was
ambiguous. It is stored as a SHEET: a CSV with one row per statement,
in the order `lgref.identify.clauses.load` numbers them, preceded by
`#` metadata lines that name the author.

    index,statement,rules,ambiguous,note
    32,"legal(P,move(X,Y,X2,Y2)) :- true(control(P)) & capture(...)",capture,,

`rules` is a `;`-separated list of rule names the AUTHOR chose. Names
are never compared across sheets: the agreement measures used on them
(extended BCubed) compare which statements are grouped TOGETHER, so two
annotators who call the same rule "capture" and "taking" agree fully.

WHO WROTE WHICH SHEET. `lgref/bench/references/` holds the sheets used
for scoring. Every one of them is currently written by Claude -- the
pilots' for #347, and the controls' converted from the head-predicate
labels in `lgref/identify/testgames/ground_truth.py`, which an earlier
Claude session wrote. They are PROVISIONAL. The packet this module
writes (`python -m lgref.bench.annotation`) is for human annotators to
label the same statements independently; agreement between annotators
is reported only when such sheets exist.
"""

import csv
import io
import os
import sys

from lgref.bench.catalog import game_path

HERE = os.path.dirname(os.path.abspath(__file__))
REFERENCE_DIR = os.path.join(HERE, 'references')
REPO = os.path.dirname(os.path.dirname(HERE))
PACKET_DIR = os.path.join(REPO, 'docs', 'paper-a', 'annotation')

COLUMNS = ('index', 'statement', 'rules', 'ambiguous', 'note')


class Sheet(object):
    """One annotator's grouping of one game."""

    __slots__ = ('game', 'meta', 'rows')

    def __init__(self, game, meta, rows):
        self.game = game
        self.meta = meta
        self.rows = rows

    @property
    def author(self):
        return self.meta.get('author', '')

    def membership(self):
        """{statement index: frozenset of rule names}; unassigned
        statements map to the empty set, so none is silently dropped."""
        return {row['index']: frozenset(row['rules']) for row in self.rows}

    def ambiguous(self):
        return sorted(r['index'] for r in self.rows if r['ambiguous'])

    def shared(self):
        return sorted(r['index'] for r in self.rows if len(r['rules']) > 1)

    def unassigned(self):
        return sorted(r['index'] for r in self.rows if not r['rules'])


def statements(game):
    """[(index, infix text)] for every statement, in `load` order."""
    from ggp.infix import forms_to_infix_lines
    from lgref.identify.clauses import load

    out = []
    for node in load(game_path(game)):
        lines = forms_to_infix_lines([node.raw])
        out.append((node.index, ' '.join(lines)))
    return out


def read_sheet(path, game=None):
    meta, body = {}, []
    with open(path) as handle:
        for line in handle:
            if line.startswith('#'):
                key, _, value = line[1:].partition(':')
                meta[key.strip()] = value.strip()
            else:
                body.append(line)
    rows = []
    for record in csv.DictReader(io.StringIO(''.join(body))):
        rules = [r.strip() for r in (record.get('rules') or '').split(';')
                 if r.strip()]
        rows.append({'index': int(record['index']),
                     'statement': record['statement'],
                     'rules': rules,
                     'ambiguous': bool((record.get('ambiguous') or '')
                                       .strip()),
                     'note': record.get('note') or ''})
    return Sheet(game or meta.get('game'), meta, rows)


def write_sheet(path, game, meta, rows):
    """`rows` is [(index, statement, [rules], ambiguous, note)]."""
    handle = io.StringIO()
    for key in sorted(meta):
        handle.write('# {}: {}\n'.format(key, meta[key]))
    writer = csv.writer(handle, lineterminator='\n')
    writer.writerow(COLUMNS)
    for index, statement, rules, ambiguous, note in rows:
        writer.writerow([index, statement, ';'.join(rules),
                         'y' if ambiguous else '', note])
    with open(path, 'w') as out:
        out.write(handle.getvalue())


def reference(game):
    """The scoring sheet for `game` (provisional; see module doc)."""
    from lgref.bench.catalog import resource_path
    path = resource_path('references', game, game + '.csv',
                         os.path.join(REFERENCE_DIR, game + '.csv'))
    return read_sheet(path, game)


def has_reference(game):
    return os.path.exists(os.path.join(REFERENCE_DIR, game + '.csv'))


def check_sheet(sheet):
    """Problems with a sheet: it must list exactly the game's statements,
    in order, with the statement text matching the description."""
    expected = statements(sheet.game)
    got = [(r['index'], r['statement']) for r in sheet.rows]
    problems = []
    if [i for i, _ in got] != [i for i, _ in expected]:
        problems.append('{}: indices {} do not match the description\'s '
                        '{} statements'.format(sheet.game, len(got),
                                               len(expected)))
        return problems
    for (index, text), (_i, want) in zip(got, expected):
        if text != want:
            problems.append('{}#{}: sheet says {!r}, description says {!r}'
                            .format(sheet.game, index, text, want))
    if not sheet.author:
        problems.append('{}: the sheet names no author'.format(sheet.game))
    return problems


# ---- the packet ---------------------------------------------------------

_SYNTH_RULES = (
    'Red and blue share a tally that starts at 0; red moves first. On a '
    'turn a player either adds 1 to the tally, or adds 2 (at most once '
    'per game), or lights their own lamp (once per game; the tally stays). '
    'The tally may not pass 6. The player who brings it to exactly 6 '
    'wins.')

#: The rules of play given to annotators, in plain words. Deliberately
#: NOT the description's header comment: those headers say which
#: statements the author meant to be shared ("WHAT IT ADDS"), and the
#: section comments in the files group statements outright. An annotator
#: shown either would be copying the author, not labelling independently.
RULES = {
    'tictactoe': (
        'Two players, x and o, take turns marking a blank cell of a 3x3 '
        'grid; x moves first. Three of one mark in a row, a column or a '
        'diagonal wins. If the grid fills with no such line, the game '
        'ends with no winner.'),
    'nim': (
        'One pile of five objects. Two players take turns removing one or '
        'two objects. When the pile is empty the game ends, and the '
        'player who would move next wins (so taking the last object '
        'loses).'),
    'corridor': (
        'Two tokens on a corridor of squares 0 to 7: white starts on 0, '
        'black on 2; white moves first. On a turn a player steps their '
        'token one or two squares forward, or holds. A token may not land '
        'on the other token, may not leave the corridor, and may not make '
        'a two-square step straight after its own two-square step. '
        'Reaching square 7 wins.'),
    'breakthrough5': (
        'A 5x5 board. White starts with ten pawns on rows 1 and 2, black '
        'with ten on rows 4 and 5; white moves first and moves up the '
        'board, black down. On a turn a player moves one pawn one row '
        'forward: straight ahead onto an empty square, diagonally ahead '
        'onto an empty square, or diagonally ahead onto an enemy pawn, '
        'which is captured. A pawn never captures straight ahead. A pawn '
        'reaching the far row wins. A player with no legal move loses.'),
    'dropthree': (
        'A grid four columns wide and three rows high, standing upright. '
        'Two players, red and yellow, take turns dropping a counter into a '
        'column that is not full; red moves first. A counter falls to the '
        'lowest empty cell of its column. Three of one colour in a row, '
        'in a column or on a diagonal wins. If the grid fills with no such '
        'line, the game ends with no winner.'),
    'montyhall': (
        'A game show with three doors. First, the host (a random player) '
        'hides a car behind one door while the candidate picks a door. '
        'Second, the host opens a door that is still closed, hides no '
        'car and was not picked; the candidate sees which. Third, the '
        'candidate may switch to the other closed door, or stay. The '
        'candidate wins if the door they end with hides the car.'),
    'othello4': (
        'A 4x4 board. The four centre squares start filled: white on '
        '(2,2) and (3,3), black on (2,3) and (3,2). Black moves first. A '
        'player places a disc on an empty square so that it outflanks at '
        'least one line of the opponent\'s discs: a straight or diagonal '
        'run of opponent discs closed at the far end by one of the '
        'player\'s own. Every outflanked disc, in every direction, flips '
        'to the player. A player who has no such placement passes. The '
        'game ends when neither player can place; the player with more '
        'discs wins, and equal counts are a draw.'),
    # ---- LARGE development games (#491, 2026-12-05). Written in plain
    # words from each game's rules, not copied from the header comments.
    'homestead': (
        'Two settlers, red and blue, each hold wood, stone, grain, coin, '
        'wool, fruit and cloth, never more than 4 of any good (any extra '
        'is lost). Each starts with 2 wood, 1 stone, 1 grain and 1 coin. '
        'There are eight rounds: two of spring, two of summer, two of '
        'autumn, two of winter. In a round red acts, then blue, then '
        'both settlers have a feeding step. ACTIONS (one per turn): rest '
        'for 1 coin; chop 2 trees of the shared forest (it starts with 4; '
        'only 1 tree in winter) into wood, with 1 extra wood if you hired '
        'a woodcutter, losing 1 fame if the chop empties the forest; '
        'quarry 1 stone (2 in summer); harvest, if you have a farm and it '
        'is not winter, 1 grain per farm, plus 1 with a well, plus 1 in '
        'autumn, minus 1 in round 3 (a drought); fish 1 grain with a boat, '
        'not in winter; sail a voyage once with a boat in summer, for 3 '
        'coins and 1 stone; hunt 1 grain with a dog in winter; weave 2 '
        'wool into 1 cloth; sell one good for coins (grain at the market '
        'price, 2 coins until someone sells grain that round and then 1, '
        'plus 1 with a mill; wood 1, fruit 1, wool 2, cloth 3); pay 2 '
        'coins for a stone, a sheep (at most 3), a woodcutter (once) or a '
        'dog (once); trade 2 wood, stone or grain for 1 of another of '
        'those three; build a farm (2 wood, at most 2 farms, 1 fame), a '
        'house (1 wood and 2 stone, at most 3, 2 fame), or once each a '
        'well (2 stone and 1 coin), a wall (3 wood), a mill (2 wood and 1 '
        'stone), an orchard (1 wood and 1 grain), each worth 1 fame, a '
        'boat (2 wood, no fame) or, with 2 houses, a chapel (2 wood, 2 '
        'stone and 1 coin, 3 fame); raid in summer or autumn, paying 1 '
        'coin to take 1 grain from the other settler unless they have a '
        'wall; hold a festival once, paying 2 grain and 2 coins for 2 '
        'fame; give the other settler 1 grain or 1 fruit once, for 1 '
        'fame; borrow 3 coins once; repay a loan with 3 coins. THE FEEDING '
        'STEP: a settler with a house must feed it 1 grain or 1 fruit, and '
        'with neither starves, losing 1 fame; in winter a settler with a '
        'house also burns 1 wood, and with none freezes, losing 1 fame; '
        'fame never drops below 0. Each sheep gives 1 wool. An orchard '
        'gives 1 fruit, except in winter. In spring a flock of exactly 2 '
        'sheep gains a lamb. In winter, wolves take a sheep from a settler '
        'with neither a wall nor a dog. A hired woodcutter is paid 1 coin '
        'and leaves when there is none. In autumn a settler with 3 or more '
        'coins pays 1 coin of tax unless they have a chapel. At the end of '
        'round 4, bandits take 1 coin from a settler without a wall. Coins '
        'never drop below 0. Except in winter the forest regrows 1 tree (at '
        'most 4). The grain price goes back to 2. THE END: after the eighth '
        'feeding step, or as soon as a settler has 8 fame. Standing is '
        'fame, plus 1 for holding 2 or more cloth, minus 2 (not below 0) '
        'for a loan not repaid. Higher standing wins; at equal standing, '
        'more coins wins; otherwise it is a draw.'),
    # ---- the TEST set (#373). Written in plain words from each game's
    # rules, not copied from the description's header comments.
    'skirmish': (
        'A 4x4 board. Each side has a guard and a lancer: white\'s on '
        '(1,1) and (2,1), black\'s on (4,4) and (3,4); white moves '
        'first. A guard steps one square in any direction. A lancer '
        'slides any distance along a row or a column through empty '
        'squares. A piece may move onto an empty square, or onto an enemy '
        'piece, which is captured. Taking the enemy guard wins.'),
    'muddychildren': (
        'Two children, ann and bob. First, nature makes at least one of '
        'them muddy. Each child sees the other\'s forehead but not their '
        'own. Then, for three rounds, both children say yes or no at the '
        'same time, and must say yes exactly when they know they are '
        'muddy; each hears what the other said. A child wins if, at the '
        'end, they know whether they are muddy.'),
    'kuhnpoker': (
        'Three cards, jack < queen < king. Both players put in one chip. '
        'Nature deals each player one card, which only that player sees. '
        'Player1 checks or bets one chip. After a check, player2 checks '
        '(showdown) or bets; after a bet, the other player folds (losing '
        'what they put in) or calls (showdown). Each player sees the '
        'other\'s actions. At a showdown both cards are shown and the '
        'higher card takes the pot.'),
    'leducholdem': (
        'Six cards, two each of jack < queen < king. Both players put in '
        'one chip. Nature deals each player one private card, of which '
        'the player learns the rank. A betting round follows, with bets '
        'of 2: check or bet, then fold, call or raise, with at most one '
        'bet and one raise per round; two checks or a call end the round, '
        'a fold ends the hand. Nature then turns one public card, and a '
        'second betting round follows with bets of 4. Player1 acts first '
        'in each round, and each player sees the other\'s actions. At the '
        'showdown a card pairing the public card wins, otherwise the '
        'higher card; equal ranks split the pot. Payoffs scale the chips '
        'won or lost.'),
    'russiancards': (
        'Seven cards, 0 to 6. Nature deals three to Alice, three to Bob '
        'and one to Cath; each sees only their own. Then two public '
        'announcements, which must be true: Alice announces the sum of '
        'her cards modulo 7, or her whole hand, or nothing; then Bob '
        'announces which card Cath holds, if he knows it, or nothing. '
        'Alice and Bob win if afterwards both know the whole deal and Cath '
        'does not learn who holds any card she does not hold; otherwise '
        'Cath wins.'),
    'cherylsbirthday': (
        'Nature picks Cheryl\'s birthday from ten given dates. Albert is '
        'told the month and Bernard the day. Then, in turn and in public, '
        'each says yes or no to a statement, and must say yes exactly '
        'when it is true: Albert, "I do not know the date, and I know '
        'Bernard does not know it"; Bernard, "now I know the date"; '
        'Albert, "now I know it too". A listener wins if at the end they '
        'know the date.'),
    'kalah_mini': (
        'South owns pits s1, s2, s3 and a store; north owns n1, n2, n3 and '
        'a store. Each pit starts with one seed; south moves first. A '
        'player empties one of their non-empty pits and sows its seeds '
        'one by one into the following positions, around the board, into '
        'their own store but skipping the opponent\'s store. If the last '
        'seed lands in their own store, they move again. If it lands in '
        'one of their own empty pits and the opposite pit holds seeds, '
        'they capture that seed and the opposite seeds into their store. '
        'The game ends when the player to move has no seeds in their '
        'pits; each player scores their store plus the seeds left in their '
        'pits, and more wins, equal draws.'),
    'dotsboxes_2x2': (
        'A 3x3 grid of dots enclosing four boxes, with twelve possible '
        'lines between neighbouring dots. Players a and b take turns '
        'drawing a line that is not yet drawn; a moves first. A line that '
        'completes one or two boxes scores a point per box, and the same '
        'player moves again. When every line is drawn, more points wins; '
        'equal points is a draw.'),
    'hex_3x3': (
        'A 3x3 board of hexagonal cells. Red and blue take turns placing '
        'a stone of their colour on an empty cell; red moves first. Red '
        'wins by joining the bottom row to the top row with a chain of '
        'touching red stones, blue by joining the left column to the right '
        'column with blue stones.'),
    'checkers_4x4': (
        'A 4x4 board, played on the dark squares. White starts with two '
        'men on its first row and moves up; black with two men on the '
        'last row, moving down; white moves first. A man steps one square '
        'diagonally forward onto an empty square; a king steps diagonally '
        'in any direction. A piece jumps diagonally over an adjacent enemy '
        'piece onto the empty square beyond, capturing it; one jump per '
        'turn. If a player can jump, they must. A man ending on the far '
        'row becomes a king. A player with no legal move loses. A position '
        'that occurs for the third time with the same player to move ends '
        'the game drawn.'),
    'foxgeese_mini': (
        'A 4x4 board. Four geese start on the bottom row and the fox near '
        'the top; the geese move first. The geese player moves one goose '
        'one square up or sideways onto an empty square. The fox steps '
        'one square up, down, left or right onto an empty square, or jumps '
        'over an adjacent goose onto the empty square beyond, capturing '
        'it. The fox wins by capturing two geese, or when the geese can '
        'no longer trap him: when every goose left stands on the top row. '
        'A side with no legal move on its turn loses.'),
    'chomp_3x3': (
        'A 3x3 bar of chocolate; the bottom-left square is poisoned. '
        'Players take turns choosing a remaining square and eating it '
        'together with every square above it and to its right. The player '
        'who eats the poisoned square loses.'),
    # ---- relatives of dev games, development since 2026-12-14 (#559) ----
    'breakthrough': (
        'A board three columns wide and four rows high. White starts with '
        'three pawns on row 1, black with three on row 4; white moves '
        'first and moves up the board, black down. On a turn a player '
        'moves one pawn one row forward: either straight ahead onto an '
        'empty square, or diagonally ahead onto a square holding an enemy '
        'pawn, which is captured. A pawn never moves diagonally onto an '
        'empty square and never captures straight ahead. A pawn reaching '
        'the far row wins. A player with no legal move on their turn '
        'loses.'),
    'kriegtictactoe': (
        'Tic-tac-toe in which neither player sees the other\'s marks. Two '
        'players, x and o, take turns on a 3x3 grid; x moves first. On a '
        'turn a player names a cell that is not their own. If it is blank '
        'it gets their mark and they are told "ok"; if the opponent '
        'already holds it nothing changes, they are told "taken", and the '
        'turn is used up all the same. A player may not name again a cell '
        'they were told is taken. Three of one mark in a row, a column or '
        'a diagonal wins. If the grid fills with no such line, the game '
        'ends in a draw.'),
    'kriegmnk_5_5_4': (
        'A larger tic-tac-toe in which neither player sees the other\'s '
        'marks. Two players, x and o, take turns on a 5x5 grid; x moves '
        'first. On a turn a player names a cell that is not their own. If '
        'it is blank it gets their mark and they are told "ok"; if the '
        'opponent already holds it nothing changes, they are told '
        '"taken", and the turn is used up all the same. A player may not '
        'name again a cell they were told is taken. Four of one mark in a '
        'row, a column or a diagonal wins. If the grid fills with no such '
        'line, the game ends in a draw.'),
    # ---- the held-out games (2026-12-08; never grouped before V2.3) ----
    'lightsout_3x3': (
        'One player, the solver, faces a 3x3 panel of lights; four start '
        'lit. Pressing a light toggles it and the lights directly above, '
        'below, left and right of it (on becomes off, off becomes on). The '
        'game ends when every light is off, and the solver wins.'),
    'goofspiel_3': (
        'Two players, east and west, each hold the cards 1, 2 and 3. There '
        'are three rounds with prizes worth 3, 1 and 2 points in that '
        'order. In every round both players choose one card from their '
        'hand at the same time, and the card is spent. The higher card '
        'wins the round\'s prize; on equal cards nobody scores. After the '
        'third round the player with more points wins; equal points is a '
        'draw.'),
    'pentago_lite': (
        'A 4x4 board made of four 2x2 quadrants. White moves first. A turn '
        'has two parts: the player places a stone of their colour on an '
        'empty cell, then turns any one quadrant a quarter turn clockwise, '
        'the stones moving with it. The game ends after a turn that leaves '
        'three stones of one colour in a line (a row, a column or a '
        'diagonal of adjacent cells), or when the board is full. A player '
        'with a line whose opponent has none wins; otherwise it is a '
        'draw.'),
    'battleship_mini': (
        'Two players, red and blue, each have a hidden 3x3 sea. First, both '
        'players at the same time place one ship two cells long in their '
        'own sea, lying across or upright; neither sees the other\'s ship. '
        'Then they take turns, red first, firing at a cell of the '
        'opponent\'s sea they have not fired at before. The shooter learns '
        '"hit" or "miss"; the target learns where the shot fell. A player '
        'whose ship has both cells hit loses, and the shooter wins.'),
    'snakesladders_mini': (
        'Two players, amber and green, race along squares 1 to 9, both '
        'starting on square 1, amber first. On a turn the mover says "go" '
        'and a die showing 1 or 2 is rolled by chance; both players see '
        'the roll. The mover advances that many squares, but a roll that '
        'would pass square 9 leaves them where they are. Landing on square '
        '3 climbs a ladder to square 6; landing on square 8 slides down a '
        'snake to square 4. The first to reach square 9 wins.'),
    'domineering_4x4': (
        'Two players, upright and across, share an empty 4x4 board; '
        'upright moves first. On a turn, upright covers two empty cells '
        'one above the other; across covers two empty cells side by side. '
        'A player who cannot cover two such cells on their turn loses.'),
    # ---- development, batch 3 (2026-12-14, #578) ----
    'connect_four': (
        'Two players, red and yellow, take turns dropping a counter of their '
        'colour into one of seven columns of a board six rows high; red '
        'moves first. The counter falls to the lowest empty cell of the '
        'column, and a full column cannot be chosen. Four counters of one '
        'colour in a line, along a row, a column or a diagonal, win. If the '
        'board fills with no such line, the game is drawn.'),
    'drop_shogi_mini': (
        'Two players, south and north, on a board of three columns and four '
        'rows; south moves first. Each starts with a chief, a runner, a '
        'leaper and a soldier: south has the runner, chief and leaper on its '
        'back row from left to right and the soldier in front of the '
        'leaper; north stands the same way, turned half round. A chief '
        'steps one square in any direction. A runner moves any distance '
        'along a row or a column over empty squares. A leaper jumps exactly '
        'two squares diagonally, over anything. A soldier steps one square '
        'straight forward; when it ends a move on the far row it becomes a '
        'captain, which steps one square in any direction. No piece may move '
        'onto a piece of its own side; moving onto an enemy piece captures '
        'it, and the captured piece goes into the captor\'s hand (a captain '
        'as a soldier). Instead of moving, a player may put a piece from '
        'their hand on any empty square, but never a soldier on their far '
        'row. Capturing the enemy chief wins. A player with no legal move '
        'on their turn loses. If the same position (the board, both hands '
        'and the player to move) occurs for the fourth time, the game is '
        'drawn.'),
    'dobutsu_shogi': (
        'Two players, south and north, on a board of three columns and '
        'four rows; south moves first. Each starts with a lion, a '
        'giraffe, an elephant and a chick: south has the elephant, lion '
        'and giraffe on its back row from left to right and the chick in '
        'front of the lion; north stands the same way, turned half round.'
        ' A lion steps one square in any direction; a giraffe one square '
        'along a row or a column; an elephant one square diagonally; a '
        'chick one square straight forward. A chick that moves onto the '
        'far row becomes a hen, which steps one square along a row or a '
        'column or diagonally forward. No piece may move onto a piece of '
        'its own side; moving onto an enemy piece captures it, and the '
        'captured piece goes into the captor\'s hand (a hen as a chick). '
        'Instead of moving, a player may put a piece from their hand on '
        'any empty square. Capturing the enemy lion wins. A lion that '
        'reaches the far row and is not captured on the reply wins. A '
        'player with no legal move on their turn loses. If the same '
        'position (the board, both hands and the player to move) occurs '
        'for the third time, the game is drawn.'),
    'race_dice': (
        'Two players, red and blue, each race three checkers along a track '
        'of twelve points, in opposite directions; all start off the track, '
        'and red plays first. On a turn chance rolls two dice, each 1, 2 or '
        '3, and both players see them. The player plays the dice one at a '
        'time, in either order, each moving one checker forward by its '
        'number (a checker off the track enters by counting from the start); '
        'both players see each move. '
        'A checker may not land on a point with two or more enemy checkers; '
        'landing on a point with exactly one enemy checker sends that '
        'checker back to its start. Once all of a player\'s checkers are on '
        'their last three points or borne off, the player may bear a '
        'checker off with the exact number, or with a larger number if no '
        'checker of theirs is further back. A player must play both dice if '
        'they can; if only one can be played, and either could be, they '
        'must play the larger. A die that cannot be played is lost. The '
        'first player to bear off all three checkers wins.'),
    'tricks_mini': (
        'Three players, north, east and west, sit in that order. The deck '
        'has nine cards: clubs, hearts and spades, each of rank 1, 2 and 3; '
        'hearts are trumps. Chance deals the cards one at a time to north, '
        'east, west, and round again, three each, and each player sees only '
        'their own cards. North leads the first trick. In a trick each '
        'player in turn, starting with the leader, plays a card, which '
        'everyone sees. A player must play a card of the suit led if they '
        'have one. The highest heart wins the trick; if no heart was played, '
        'the highest card of the suit led wins. The winner of a trick leads '
        'the next. After three tricks the game ends, and each player scores '
        'by the tricks they won: none 0, one 33, two 67, three 100.'),
    'light_cycles_3p': (
        'Three riders, red, green and blue, start on three cells of a 5x5 '
        'grid: two corners of one side and the middle of the opposite side. '
        'Each turn every rider still in the game moves at the same time one '
        'cell north, east, south or west. Every cell a rider has been on, '
        'its starting cell included, becomes a wall. A rider is out if it '
        'leaves the grid, moves into a wall (including the cell another '
        'rider is on), or moves into the same cell as another rider on the '
        'same turn; its walls stay. The game ends when at most one rider is '
        'left: that rider wins. If the last riders go out on the same turn, '
        'they share the result (half each), and the riders out earlier get '
        'nothing.'),
    'peg_solitaire': (
        'One player, on the classic cross-shaped board of 33 holes. At the '
        'start every hole has a peg except the centre. A move jumps a peg '
        'along a row or a column over a neighbouring peg into the empty '
        'hole just beyond, and the jumped peg is taken off. The game ends '
        'when no jump is possible. One peg left scores 100, and each further '
        'peg 10 less, down to 0.'),
    # ---- held-out, second batch (2026-12-14, #560; never grouped
    # before V2.3) ----
    'mastermind_mini': (
        'Two players, the coder and the breaker. First the coder secretly '
        'picks a code of two pegs, each red, green or blue (colours may '
        'repeat); the breaker does not see it. Then the breaker has up to '
        'three guesses of two coloured pegs. Each guess is answered on the '
        'board for both to see: a black peg for each peg of the right '
        'colour in the right place, and a white peg for each further peg '
        'whose colour is in the code but in the other place (each code peg '
        'counts once). The coder sees every guess. Two black pegs win for '
        'the breaker; if the third guess is not two black pegs, the coder '
        'wins.'),
    'pig_dice': (
        'Two players, red and blue, each start with a score of 0; red '
        'plays first. On a turn the player either rolls or holds. Chance '
        'rolls a die showing 1, 2 or 3, and both players see it. A 1 '
        'busts: this turn\'s points are lost and the turn passes. A 2 or 3 '
        'adds to this turn\'s points and the player chooses again. Holding '
        '(only once the turn has points) adds the turn\'s points to the '
        'player\'s score and passes the turn; the other player is told. As '
        'soon as a player\'s score plus this turn\'s points reaches 8 or '
        'more, that player wins.'),
    'liarsdice_mini': (
        'Two players, left and right, each have one die with faces 1, 2 '
        'and 3. Chance rolls both dice; each player sees only their own. '
        'Then they take turns, left first, bidding on the two dice '
        'together: "at least Q dice show F", with Q 1 or 2. Each bid must '
        'beat the last one: more dice, or as many dice and a higher face. '
        'The first move must be a bid; after that a player either raises '
        'or calls the last bid a lie. On a call both dice are shown: if '
        'the bid was true the bidder wins, otherwise the caller wins.'),
    'konane_mini': (
        'A 4x4 board starts full of black and white stones in a '
        'checkerboard pattern (black where the coordinates add up to an '
        'even number). Black moves first. To open, black takes one of '
        'its stones off a corner or the centre; then white takes off one '
        'of its stones next to the gap. After that, every move is a jump: '
        'a stone jumps over an adjacent enemy stone, along a row or a '
        'column, into the empty cell just beyond, and the jumped stone is '
        'removed. A player who cannot move on their turn loses.'),
    'atarigo_3x3': (
        'Two players, black and white, take turns placing a stone on an '
        'empty point of a 3x3 board; black moves first. Stones of one '
        'colour touching along rows and columns form a group, and a group '
        'is captured when none of its stones touches an empty point. The '
        'game ends as soon as a group is captured. A player who captures '
        'an enemy group with their move wins; a player whose move leaves '
        'only their own group without an empty neighbour loses.'),
    'property_mini': (
        'Two players, red and blue, move round a ring of fourteen squares: '
        'Start, Elm, Chance, Oak, North station, Tax, Jail, Pine, South '
        'station, Cedar, Go to jail, Birch, Toll, Maple. Both start on '
        'Start with 8 coins; red plays first. There is no salary: coins '
        'only change hands or go to the bank. On a turn, a player may '
        'first build a house (2 coins) on a street of a whole colour set '
        '(Elm and Oak brown, Pine and Cedar green, Birch and Maple blue), '
        'at most one per street, or sell one back for 1 coin; and may '
        'mortgage a property without a house for 1 coin, or redeem it for '
        '2. Then chance rolls a die of 1 to 3 and the player moves on. An '
        'unowned street (brown 2, green 3, blue 4) or station (2) may be '
        'bought or left. On the other player\'s street the player pays '
        'rent: 1 (blue 2); for a whole set brown 2, green 3, blue 4; with a '
        'house 4, 5 and 6. A station costs 1, or 3 if the owner has both. '
        'An owner in jail, or of a mortgaged property, collects nothing. '
        'Tax costs 2 and Toll 3. Chance draws a card: a fine of 2, go to '
        'jail, repairs (1 per house the player owns), or a birthday (the '
        'other player gives 1). Go to jail sends the player to Jail. A '
        'jailed player\'s next turn is lost, unless they pay 1 coin bail '
        'and play it. A player who cannot pay is bankrupt and loses, and '
        'that ends the game. Both players see every move, every throw and '
        'every card.'),
    # ---- test, added after the V1-V2.2 freezes (batch 3, #588) ----
    'checkers_8x8': (
        'English draughts on an 8x8 board, played on the dark squares. '
        'Black has twelve men on the first three rows and moves up the '
        'board; white has twelve on the last three and moves down; black '
        'moves first. A man steps one square diagonally forward onto an '
        'empty square; a king steps one square diagonally either way. A '
        'piece captures by jumping diagonally over an adjacent enemy piece, '
        'in a direction it may step, onto the empty square beyond. Capture '
        'is compulsory, and after a jump the same piece must keep jumping '
        'while it can, one jump at a time. A man that reaches the far row '
        'becomes a king, and its move ends there. A player who cannot move '
        'loses. If the same position (with the same player to move) occurs '
        'for the third time, the game is drawn.'),
    'holdem_mini': (
        'A small poker for two. The deck has eight cards, two of each rank 1 '
        'to 4. Both players put 1 chip in the pot. Each gets one private '
        'card. There are three betting rounds, with bets of 2, then 4, then '
        '4; before the second and third rounds a public card is turned. In '
        'each round player1 acts first: a player may check or bet; facing a '
        'bet, a player may fold, call or raise, with at most one bet and two '
        'raises in a round. Two checks or a call end a round. A fold loses '
        'what the folder has put in. After the third round the hands are '
        'shown: a private card matching a public card makes a pair, a pair '
        'beats no pair and a higher pair a lower one, otherwise the higher '
        'private card wins, and equal hands split. Each player sees their '
        'own card, the public cards and the other\'s actions.'),
    # ---- held-out, batch 3 (2026-12-15, #584; never grouped before
    # V2.3) ----
    'go_5x5': (
        'Go on a 5x5 board. Black and white take turns, black first; a '
        'move places a stone on an empty point or passes. Stones of one '
        'colour touching along rows and columns form a group; its '
        'liberties are the empty points next to it. After a stone is '
        'placed, every enemy group with no liberty is captured. A move that '
        'leaves its own group without a liberty after those captures is '
        'not allowed. Ko: a single stone that captures exactly one stone '
        'and is left with that point as its only liberty may not be taken '
        'back at once. Two passes in a row end the game: each player counts '
        'their stones and the empty points surrounded only by their stones; '
        'more wins, equal draws. If the same whole-board position (with the '
        'same player to move) occurs for the third time, the game is '
        'drawn.'),
    'gardner_minichess': (
        'Chess on a 5x5 board. Each side has, on its back row from left to '
        'right, a rook, knight, bishop, queen and king, and five pawns in '
        'front; white moves first. The pieces move and capture as in chess, '
        'except that there is no castling, a pawn never moves two squares, '
        'and there is no en passant. A pawn reaching the last row becomes a '
        'queen, rook, bishop or knight. No move may leave one\'s own king '
        'attacked. A player with no legal move loses if their king is '
        'attacked (checkmate) and otherwise draws (stalemate). A position '
        'occurring for the fifth time, or 75 moves by each side without a '
        'capture or a pawn move, ends the game drawn.'),
    'stratego_mini': (
        'Two players, south and north, on a 4x4 board, each with a flag and '
        'three soldiers of ranks 1, 2 and 3. First both secretly and at the '
        'same time arrange their four pieces on their own back row. Then '
        'they take turns, south first, each moving one soldier one square '
        'along a row or column (the flag never moves). The enemy\'s ranks '
        'are hidden. Moving onto an enemy piece is an attack: both ranks are '
        'shown, the higher rank removes the lower, and equal ranks are both '
        'removed. A soldier that attacks the flag takes it and wins. A '
        'player who cannot move loses. If the same position (pieces, ranks '
        'and the player to move) occurs for the third time, the game is '
        'drawn.'),
    'colonel_blotto_mini': (
        'Two players, red and blue, play three rounds. In each round both '
        'secretly and at the same time split five troops over three '
        'battlefields. A battlefield goes to whoever sent more troops there '
        '(equal: nobody). Whoever takes more battlefields wins the round '
        '(equal: nobody). After three rounds, whoever won more rounds wins; '
        'an equal count is a draw.'),
    'dominoes_double3': (
        'Dominoes with the ten tiles 0-0 to 3-3. Chance deals three tiles to '
        'each of north and south; the other four stay face down in the '
        'boneyard, and each player sees only their own tiles. North opens '
        'with any tile. After that a player lays a tile matching one of the '
        'two open ends of the line, on that end. A player who cannot lay a '
        'tile draws one from the boneyard and tries again, until able to '
        'lay one or until the boneyard is empty, and then passes. The first '
        'player to lay all their tiles wins. If neither can lay a tile and '
        'the boneyard is empty, the player with fewer spots in hand wins; '
        'equal spots draw.'),
    'yahtzee': (
        'Yahtzee for two players, red and blue, who take 13 turns each, red '
        'first. A turn begins with a roll of five dice; the player may '
        'reroll any of the dice up to twice, and must then score the dice '
        'in one empty box: ones to sixes (the sum of the dice showing that '
        'number), three of a kind and four of a kind (the sum of all dice, '
        'if at least three or four match, else 0), full house (25 for three '
        'of one number and two of another), small straight (30 for four in '
        'a row), large straight (40 for five in a row), yahtzee (50 for five '
        'of a kind) and chance (the sum of all dice). 63 or more in the six '
        'upper boxes earns a bonus of 35. Another five of a kind, when the '
        'yahtzee box holds 50, earns 100. When five of a kind is rolled and '
        'the yahtzee box is already filled, it must go in the upper box of '
        'that number if empty, else in any empty lower box (where full '
        'house and the straights then count in full), else in any empty '
        'upper box for 0. When both scorecards are full the higher total '
        'wins; equal totals draw.'),
    'sealed_bid_auction': (
        'Two bidders, red and blue, each start with 4 coins. Two items are '
        'sold one after the other. For each, chance gives each bidder a '
        'private value of 1, 2 or 3 for it, seen only by that bidder. Both '
        'then bid at the same time, from 0 up to their coins. The higher bid '
        'wins the item and pays its bid; equal bids are settled by a fair '
        'coin. Both see the bids and the winner. At the end, each bidder\'s '
        'value won plus coins left decides: the higher total wins, equal '
        'totals draw.'),
    'monopoly': (
        'Monopoly for two players, car and hat, on the real board (US '
        'edition), each starting on go with 1,500; a chance roll decides who '
        'moves first. A turn: roll two dice and move clockwise; passing or '
        'landing on go earns 200; doubles roll again, and a third double in '
        'a turn goes straight to jail. Landing on an unowned lot, railroad or '
        'utility, the player may buy it at its price (raising money first if '
        'needed); otherwise it is auctioned, the other player bidding first, '
        'each in turn raising by 1, 10 or 100 within their cash or dropping '
        'out, and the last one left pays their bid (nobody bidding: the bank '
        'keeps it). Landing on the other player\'s unmortgaged property pays '
        'rent: a lot\'s printed rent, doubled when unimproved and the owner '
        'holds the whole colour group, or its rent with 1-4 houses or a '
        'hotel; a railroad 25, 50, 100 or 200 by how many the owner holds; a '
        'utility 4 times the dice, or 10 times with both. Income tax costs '
        '200, luxury tax 100. Chance and community chest draw a card from '
        'their deck (the real 2008-2021 cards: advancing to named squares or '
        'the nearest railroad or utility, going back three, going to jail, '
        'Get Out of Jail Free, money from or to the bank or the other player, '
        'repairs by houses and hotels); decks are reshuffled when empty. In '
        'jail a player may pay 50 or use the card before rolling, or roll for '
        'doubles (freed, moving without rolling again); the third failure '
        'pays 50 and moves. The owner of a whole unmortgaged group may build '
        'houses evenly, the fifth being a hotel, from the bank\'s 32 houses '
        'and 12 hotels; buildings sell back at half price, evenly. A property '
        'with no building in its group may be mortgaged for half its price '
        'and unmortgaged for that plus 10%; it then charges no rent. Building '
        'and mortgaging happen on one\'s own turn. A player who owes more '
        'than their cash must sell and mortgage; one who still cannot pay is '
        'bankrupt and loses. No trading. After 400 turns the richer player '
        'wins, counting cash, properties at price (mortgaged at half) and '
        'buildings at cost; equal assets draw.'),
    'synth_independent': _SYNTH_RULES,
    'synth_shared': _SYNTH_RULES,
    'synth_redundant': _SYNTH_RULES + (
        ' A player whose lamp is lit may add 1.'),
}


INSTRUCTIONS = """\
# Labelling the statements of a game into rules

You are asked to group the statements of a game description into the
RULES of the game, as a reader who knows the rules would. Your sheet is
compared with other annotators' and with a computer method's, so please
label independently: do not discuss your labels with anyone until you
have finished, and do not open the `.gdl` files in the repository --
their comments group the statements for you.

For each game folder:

1. Read `statements.md`: the rules of play in plain words, then the
   statements of the description, numbered.
2. Fill in `sheet.csv` (any spreadsheet program opens it). Put your
   name, the date and roughly how long it took in the `#` lines at the
   top.
3. For each statement, write in the `rules` column the rule or rules it
   belongs to. Choose your own short names (`capture`, `scoring`, ...);
   only which statements you group together is compared, never the
   names. Use the SAME name for the same rule throughout one game.
   - A statement that serves several rules gets several names,
     separated by `;` -- for example `capture;ending`.
   - A statement that belongs to no rule (a role declaration, say)
     stays blank.
   - Put `y` in `ambiguous` when you hesitated, and a few words in
     `note` saying between what.
4. A RULE here is something a player would name when explaining the
   game: how a piece moves, how a capture works, when the game ends, who
   wins. Group statements by what they DO in the game, not by where they
   appear in the list or what they are called.

There are no trick questions and no single right answer: disagreement
between careful annotators is exactly what is being measured.
"""


def write_packet(game, out_dir=None):
    """statements.md and a blank sheet.csv for one game."""
    out_dir = os.path.join(out_dir or PACKET_DIR, game)
    os.makedirs(out_dir, exist_ok=True)
    rows = statements(game)
    with open(os.path.join(out_dir, 'statements.md'), 'w') as handle:
        handle.write('# {} -- statements to label\n\n'.format(game))
        handle.write('## The rules of play\n\n{}\n\n'.format(RULES[game]))
        handle.write('## The statements, numbered as on the sheet\n\n')
        handle.write('`~` is "not", `&` is "and", and `true(...)` reads '
                     'the current position, `does(...)` the move being '
                     'played, and `next(...)` what holds after it. '
                     'Capitalised words are variables.\n\n```\n')
        for index, text in rows:
            handle.write('{:>3}  {}\n'.format(index, text))
        handle.write('```\n')
    write_sheet(os.path.join(out_dir, 'sheet.csv'), game,
                {'game': game, 'author': '(your name)',
                 'date': '(date)', 'time_spent': '(minutes)'},
                [(index, text, [], False, '') for index, text in rows])
    return out_dir


def write_instructions(out_dir=None):
    out_dir = out_dir or PACKET_DIR
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, 'README.md')
    with open(path, 'w') as handle:
        handle.write(INSTRUCTIONS)
    return path


def main(argv=None):
    from lgref.bench.catalog import existing
    games = (argv if argv else sys.argv[1:]) or existing('dev')
    print(write_instructions())
    for game in games:
        print(write_packet(game))


if __name__ == '__main__':
    main()
