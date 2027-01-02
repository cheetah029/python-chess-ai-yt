# **Draft Rulebook — Version 2**

This is **Version 2** of the rulebook. It differs from Version 1 (`RULEBOOK_v0.md`) in:

- The **Queen Manipulation Action** restriction (1) is changed: instead of "may not return to its previous square," the manipulated piece **may not make any spatial move** on its immediate next turn (it is held in place — actions such as the queen's transformation are still allowed).
- The **Queen** section has been reworded to make explicit that promoted queens have all the same abilities as the royal queen, differing only in not being royal. The manipulation Restriction 3 has been corrected to forbid manipulation of any base-form queen (royal or promoted), not only the royal queen.
- A new **No Legal Moves** loss condition is documented in the Additional Clarifications. Because the manipulation freeze can deny the manipulated player all spatial moves, the player to move with no legal turn (move or action) available loses.
- The **Knight** has been redesigned. The previous always-on adjacent-capture rule (capture any enemy adjacent to the landing square after a jump) is replaced by two simpler mechanics:
  - **Jump-capture:** when an enemy piece moves to a square the knight can jump over, on the knight's next turn the knight may capture that piece by jumping over it. Only the jumped piece may be captured.
  - **Invulnerability after jumping ("leap between friend and foe", remade 2026-06):** when the knight makes a **non-capturing** spatial move that jumps over a piece AND lands adjacent (chebyshev distance 1) to a piece of the **opposite allegiance** to the one it jumped, the knight is invulnerable to capture for the immediately following opponent turn. Jump a friendly/boulder → land beside an enemy; jump an enemy → land beside a friendly/boulder. The boulder is friendly-side in both roles and never an enemy. Captures of any kind — standard or accepted jump-capture — do not grant invulnerability; a *declined* jump-capture is a non-capturing enemy-vault and can grant it. The opposite-allegiance pairing keeps both design constraints: an enemy must always be involved (no own-camp stalling) and an enemy-vault needs friendly support at the landing (no lone infiltration).
- The **Repetition Rule** board-state list now includes which pieces are currently invulnerable, since invulnerability gates which captures are legal on the resulting turn. The state hash deliberately does NOT include the most recent move or any move history — repetition is a positional rule, so identical positions with identical per-piece statuses count as the same state regardless of the move sequence that produced them.
- The **Tiny Endgame Rule** activation condition has been redesigned. The previous "≤4 total OR ≤6 with same multiset ignoring kings" rule is replaced by a single condition: ≤6 **non-king** pieces AND the cancel-queens + 1-to-3 valuation balances. The catch-all ≤4 total clause has been removed (analysis showed all ≤4 positions are forceable for the +material side under optimal play). The new condition adds coverage of stall-prone 7–8-piece positions with extra kings without over-covering.

The original RULEBOOK_v0.md is preserved as Version 1 for reference.

## **Terminology**

* **Turn:** one player’s choice of either a **move** or an **action**.

* **Move:** a spatial change; a piece changes squares (including captures).

* **Action:** non-spatial ability; the acting piece remains on the same square.

* **Capture:** removing an opponent piece by moving onto its square (unless a piece has special capture rules).

---

# **The Game (Working Title)**

## **Objective**

The goal is to capture **both** of the opponent’s royal pieces:

* the **King**

* the **Royal Queen**

A player loses immediately when both are captured, in any order.

Pawn-promoted queens are **not royal** and do not count toward the win condition.

---

# **Board and Setup**

The game is played on a standard **8×8 chessboard**.

The setup is **rotationally symmetric**, not mirror symmetric.

Each player’s back rank is arranged (from left to right):

Bishop – Queen – Rook – Knight – Knight – Rook – King – Bishop

White and Black have identical orientation relative to their own side.

Pawns are placed normally on the second rank.

---

# **The Boulder**

A neutral piece called the **Boulder** begins on the intersection of the four central squares.

It is represented by two stacked markers.

Either player may move the boulder on their turn, and moving the boulder counts as a turn.

### **First Move**

The first time the boulder moves, it must move to one of the four central squares.

White may not move the boulder on their first turn.

### **Later Movement**

Afterward it moves like a **king**.

### **Capture Rules**

* The boulder may capture **pawns only** — of **either colour**, including the moving player's own pawns.

* Only a **king** may capture the boulder.

#### **Why same-colour pawn capture is allowed**

The boulder is **neutral**: it is owned by neither player. Two things follow from that:

1. The standard "no same-colour capture" rule (only the king may capture friendly pieces) applies to **owned** pieces capturing pieces of their owner's colour. A neutral piece has no owner, so there is no "same colour" to violate. The boulder's restriction is purely "captures pawns only" — no colour qualifier.
2. The "boulder is treated as a friendly piece by both sides for most purposes" clause (below, in *Neutral Status*) governs how **other** pieces treat the boulder — e.g., a knight may earn invulnerability by jumping over the boulder, neither player may manipulate the boulder, the boulder counts as friendly for blocking-passage purposes, etc. It does **not** restrict the boulder's own capture rules.

Strategically, the player to move may use a boulder turn to capture a pawn of *either* colour. Capturing an enemy pawn is straightforwardly material gain. Capturing one of your own pawns is a sacrifice and is rarely useful, but the rule allows it — and there are occasional positional uses (clearing a key square that an opponent could otherwise block; removing a pawn that the opponent could otherwise manipulate to your detriment; eliminating a pawn that would soon promote in a position where the resulting queen would lose to a known refutation). The rule simply permits it; it does not encourage or compel it.

### **Neutral Status**

For most purposes the boulder is treated as a **friendly piece by both sides**.

When the boulder’s position is on the central intersection, it blocks diagonals only but not files or ranks.

While the boulder is still on the central intersection, where it starts, nothing can capture it or interact with it, except that it blocks diagonal lines. This lasts until it is moved off the intersection. That includes the king, which is the only piece that may capture the boulder once it stands on a square. (User-confirmed rule, #464. The intersection is not a square, so no capture, manipulation, bishop teleport, knight jump, jump-capture or knight-invulnerability support can involve it.)

### **Boulder Cooldown**

After the boulder moves, **both players must make one turn** before the boulder can move again.

### **Boulder Memory**

The boulder may not move to the immediate last square it occupied. It may potentially move there again on future turns.

**Exception — captures:** the no-return restriction applies only to non-capturing moves. If a pawn occupies the boulder's immediate last square, the boulder **may** return to that square to **capture** the pawn. The no-return rule exists to prevent pointless back-and-forth oscillation; a capture is irreversible progress (it removes a piece), not oscillation, so it is permitted even back onto the last square.

---

# **Turn Structure**

Players alternate turns.

On a turn a player may perform either:

* **one move** (a spatial movement), or

* **one action** (a non-spatial ability).

Players must make a legal turn whenever possible.

---

# **Piece Movement**

## **Pawn**

### **Movement**

A pawn may move **one square**:

* forward

* left

* right

A pawn may **not move backward**.

### **Capture**

A pawn captures one square:

* forward

* diagonally forward-left

* diagonally forward-right

### **Promotion**

When a pawn reaches the last rank, it must promote.

A pawn promotes into a **non-royal queen**. The promoting player chooses which **form** the queen begins in: base form, or any transformed form (rook, bishop, or knight). The piece's identity is always a queen — it retains queen abilities (manipulation, transformation) regardless of which form it starts in.

Form-specific constraints at promotion follow the standard queen-transformation rule: a transformed form (rook, bishop, or knight) is only available if a friendly piece of that type has been captured earlier. The base-form queen is always available.

Promoted queens have **all the same properties and abilities as the royal queen** (same movement, capture, manipulation, and transformation). The only difference is that they are **not royal** — they do not count toward the win condition.

Promoted queens are marked (for example with a checker) to distinguish them from the royal queen.

---

## **King**

### **Movement**

The king moves one square in any direction.

### **Special Capture Ability**

The king may capture:

* enemy pieces

* friendly pieces

* the boulder

The king is the only piece that may capture friendly pieces or the boulder.

The king's special capture ability does **not** override invulnerability. A piece marked invulnerable (e.g., a knight that just gained one-turn invulnerability after a non-capture jump) cannot be captured by any piece — including the king, whether friendly or enemy.

---

## **Queen**

A queen (royal or promoted) has two modes: **base form** and **transformed form**. The rules in this section apply equally to the royal queen and to any promoted queen — promoted queens differ from the royal queen only in that they are not royal and do not count toward the win condition.

### **Base Form**

Movement: one square in any direction (like a king).

Capture: any adjacent enemy piece (except the boulder).

Action: Manipulation (see below).

### **Manipulation Action**

Instead of moving, the queen may **move an enemy piece** within normal queen line-of-sight (rank, file, or diagonal).

The piece is moved exactly as if the opponent had moved it. Captures are allowed.

Restrictions:

1. The piece moved **may not make a spatial move** on its immediate next turn. (It is held in place for one turn. Non-spatial actions, such as a queen's transformation or another manipulation, remain available — the restriction only prohibits spatial movement.)

2. The queen may not move a piece that moved on the immediately preceding turn. "Moved" here means a spatial move (a change of square). Non-spatial actions on the immediately preceding turn — for example, the target piece's owner transforming the target piece on their frozen turn, or transforming any other piece — do not count, since no spatial relocation occurred. If the target's most recent spatial move was on an earlier turn (with one or more intervening action turns or moves by other pieces), the restriction does not apply.

3. The queen may not manipulate the enemy **king**, the **boulder**, or any enemy **base-form queen** (royal or promoted).

The manipulation action counts as a turn and a player may only perform the action on their turn.

The queen may only perform the manipulation action when in base form.

#### **Why R3 forbids king / boulder / enemy base-form queen manipulation**

Each exclusion in R3 plugs a distinct exploit. R3 is a one-clause rule rather than three separate qualified rules because the simpler form is easier to remember and just as airtight.

**Enemy king.** Three independent exploit classes are blocked:

1. *Forced immediate win.* The win condition is capturing both royals (king + royal queen). If the queen could manipulate the king, the manipulator picks the destination — and any destination on an enemy-attacked square is an instant-win pick. Even adding a "safe-square only" filter (parallel to bishop teleport-safety) doesn't plug the remaining two exploits below.
2. *Forced friendly capture.* The v2 king is the only piece that may capture friendlies and the boulder. This is meant to be a *voluntary* tool — the king's owner decides when to sacrifice their own material. If the queen could manipulate the king, the manipulator could pick a destination holding a friendly piece of the king's owner. The king "moves as its owner would" and captures that friendly piece — handing free material to the manipulator.
3. *Forced boulder capture.* Same shape: the manipulator picks the boulder's square; the king moves there and captures the boulder. The neutral piece is removed at no cost to the manipulator's side.

Plugging all three would require a multi-part rule: "queen may manipulate the king only if (a) destination is enemy-safe AND (b) not holding a friendly piece AND (c) not the boulder." The blanket form "queen may not manipulate the king" is one short clause that achieves the same coverage.

**Boulder.** The boulder is neutral — owned by neither side. Allowing the queen to manipulate it would let one side relocate a neutral piece purely for their own benefit, against the design intent that the boulder belongs to neither player. The neutral status also means "who owns it" is meaningless, so the standard manipulation rule's notion of "queen moves the enemy's piece" doesn't even apply cleanly.

**Enemy base-form queen.** The opposing base-form queen is itself a manipulator. Allowing queens to manipulate queens would create chainable mutual-manipulation hell: A manipulates B's queen onto a square useful for A; B's queen on its next turn manipulates A's queen in retaliation; etc. The restriction keeps each queen's actions firmly in its owner's control. Note that *transformed* enemy queens (queen-as-rook, queen-as-bishop, queen-as-knight) ARE manipulable — the exclusion applies only to *base-form* queens. A transformed queen moves and captures as the chosen piece, so the manipulator is manipulating a "rook" or "knight" for that turn, not a manipulator.

---

### **Transformation Action**

The queen may transform into any friendly non-royal piece type that has been captured earlier.

The queen may transform into:

* rook

* bishop

* knight

The queen may return to base form on a later turn.

Transformation does not change the queen’s square.

A marker under the piece indicates that it is the queen.

---

## **Rook**

The rook moves in a two-step pattern:

1. Move **one square orthogonally** (up, down, left, or right).

2. Then turn **90°** and move any number of squares in that direction (including zero).

The rook may stop or capture the first enemy piece encountered if blocked during any step.

---

## **Bishop**

The bishop moves by **teleportation**.

It may teleport to any square that:

* cannot currently be moved to by an enemy piece

* cannot currently be captured by an enemy piece

* not including the enemy bishops, queen transformed as a bishop, or the boulder

Capturable squares include squares that can be captured by the knight’s jump capture.

### **Why teleport-safety reads "move *or* capture" (design rationale)**

The two-clause restriction looks at first like a capture-safety check with an
incidental pawn exception (pawns are the only piece that can move to a square
they cannot capture to — sideways), but it is actually one clean principle:

> **The bishop hides on squares no enemy can directly reach this turn — by
> spatial movement OR by capture.**

This framing reflects the bishop's intended **stealth / sniper** identity. The
bishop does not travel across the board; it *redeploys* to an overwatch
position. Reactive capture means it does not initiate attacks — it watches its
diagonals and punishes enemies who *move* through its sightline. To stay
consistent with that "concealed sniper" theme, the bishop must hide on ground
the enemy cannot tread at all — not just ground the enemy cannot strike from.
The pawn-sideways case is the rule *working as intended*, not a wart:
sideways-adjacent to an enemy pawn is reachable, so it is not hidden ground,
so the bishop refuses it.

This deliberately contrasts the bishop with the knight. The knight is the
overt cavalry infiltrator: it charges into contested space and earns
temporary invulnerability for the commitment. The bishop refuses contested
space entirely and strikes from hiding. Two infiltration philosophies, two
distinct silhouettes — keeping the broad "move-or-capture" check is what gives
the bishop its rear-line-controller character.

The bishop only ever *exposes itself* in two cases:

* it makes a reactive capture (teleport-safety is ignored on the capturing
  teleport, so it can land exposed — the sniper reveals its position by
  firing), or
* it is itself pinned by an enemy bishop's line of sight and chooses to break
  cover anyway (enemy bishops are excluded from the safety check — see below
  — so a pinned bishop retains the choice to move, accepting the reactive
  shot).

### **Why enemy bishops (and queens-as-bishop) are excluded — destination vs. source**

Excluding enemy bishops from the safety check is not arbitrary special-casing.
It falls out of the same "can an enemy directly reach this destination this
turn?" test, applied honestly:

* **Knight jump-capture is destination-based.** A piece becomes
  jump-capturable by *landing* at chebyshev-1 of an enemy knight. Whether
  square X is jump-capturable is a property of X itself (plus the knight's
  position). The threat acts on the destination directly → correctly
  **included** in the safety check.
* **Bishop reactive capture is source-based.** An enemy bishop can only strike
  a piece that *began its move* on the enemy bishop's diagonal. The threat is
  conditional on where the bishop came *from*, not on the destination square.
  In the unreachability sense the enemy bishop cannot "reach" X this turn → 
  correctly **excluded**.

The **boulder** is excluded for a different reason — it is treated as a
**friendly piece for almost every rule purpose**, not as an enemy. (See the
Boulder section for the full set of friendly-treatment cases: invuln support,
manipulation rules, jump-capture targeting, etc.) The bishop's teleport-safety
check considers only *enemy* reach, so the boulder is disregarded as a matter
of consistency with that broader treatment, regardless of whether it could
theoretically reach the destination this turn.

For completeness: even if the boulder were treated as an enemy here, the
restriction would only trigger under the "move-but-not-capture" sub-case
(the bishop can never actually be captured by the boulder — the boulder
captures **pawns only**). With its cooldown over, the boulder could in
principle walk king-like onto a non-no-return-square the bishop wanted, so
it would behave like the pawn-sideways case: a reachability block, not a
capture block. But this hypothetical doesn't fire — the boulder's
friendly-piece treatment removes it from the safety check entirely. The
cooldown is incidental to this decision, not the driver.

Beyond consistency, the enemy-bishop exclusion is also what makes two
strategic mechanics possible:

1. **Mutual bishop pins / standoffs.** Two bishops can sit on each other's
   diagonals, each pinning the other (a key lockdown mechanic in the tiny
   endgame analysis). If enemy-bishop LoS were included in the safety check,
   any bishop whose square already sat on an enemy diagonal would have zero
   teleport-safe destinations — frozen solid, no agency.
2. **A pinned bishop keeps the choice to break cover.** Without the exclusion,
   a pinned bishop would be mechanically locked out of moving. With it, the
   pinned bishop *may* move (accepting the reactive shot) — a deliberate
   tactical decision rather than a forced freeze.

### **Bishop Capture Mechanic**

If a piece begins its move on a square within the bishop’s **diagonal line of sight**, then:

* after that piece moves to a new square,

* the bishop may capture it on its next turn

* by teleporting to the destination square. (Teleporting restrictions do not apply to this capture.)

This capture is only available on the bishop’s **immediate next turn**.

### **Reactive Capture and Manipulation (double-manipulation nuance)**

A manipulation-induced move counts as "the piece moved" for reactive-capture eligibility, exactly as it does for the knight's jump-capture. Because the bishop captures only on its **immediate next turn**, a *single* manipulation can never produce a valid reactive capture:

* If the bishop's own side manipulates an enemy piece off that side's bishop's line of sight, the manipulation happens on that side's turn, so the opponent's turn intervenes before the bishop could act and the window expires.
* If the opponent manipulates the bishop owner's own piece off the line of sight, the timing is valid but the bishop capturing its own piece would be a same-color capture, which is forbidden (only the king captures same-color pieces).

The valid case is a **double manipulation**: on turn N, player A manipulates B's piece off A's bishop's line of sight; on turn N+1, player B manipulates A's bishop to reactive-capture that B piece (which moved on the immediately preceding turn). The capturing bishop belongs to A (an enemy of the current player B), and the captured piece belongs to B — so this is **not** a same-color capture; it is a "self-capture" only in the sense that the player whose turn it is (B) removes their own piece. The capture is offered to B (who will almost always decline). This mirrors the knight's double-manipulation jump-capture nuance.

---

## **Knight**

### **Movement**

The knight may move to any square within a radius-2 pattern:

1. **Two squares orthogonally** (up, down, left, right)

2. **Two squares diagonally**

3. **Two squares in an orthogonal direction and one square perpendicular** (L-shape)

The knight may jump over other pieces.

### **Jumped Square**

Every knight move passes over **one specific square**, called the **jumped square**.

This square is determined as follows. If the knight moves:

* **Two squares orthogonally:** the jumped square is exactly one square in that direction.

* **Two squares diagonally:** the jumped square is exactly one square diagonally from the starting square.

* **L-shape (2 \+ 1):** the jumped square is one square along the two-square direction.

If any piece occupies the jumped square, the knight is considered to have **jumped over that piece**.

### **Standard Capture**

The knight may capture any enemy piece on a square it can move to.

### **Jump Capture**

When an enemy piece moves to a square the knight can jump over, the knight may, on its next turn, capture that piece by jumping over it. A jump-capture move:

* moves the knight from its current square to an **empty** landing square in its normal 2-square pattern,

* passes over the moved enemy piece (the jumped square), and

* removes that enemy piece from the board.

"Moved on the immediately preceding turn" is interpreted strictly: the turn directly before the knight's move. This includes captures and queen-manipulated movements (any spatial relocation of the piece in question), but does not include non-spatial actions (e.g., a queen's transformation) or turns on which the piece in question did not move.

A manipulation-induced move counts as "the piece moved" for jump-capture eligibility, parallel to the bishop's reactive-capture rule. However, a *single* manipulation can never produce a valid jump-capture, for the same two reasons that single manipulation cannot produce a valid bishop reactive capture:

* If the knight's own side manipulates an enemy piece adjacent to the knight, the manipulation happens on the knight's own side's turn, so the opponent's turn intervenes before the knight could act, and the "immediately preceding turn" window expires (the manipulated piece is frozen on that intervening turn by manipulation Restriction 1, so it does not move on the turn directly before the knight's move).
* If the opponent manipulates the knight owner's own piece adjacent to the knight, the timing is valid (the manipulation move is on the immediately preceding turn) but the knight capturing its own piece would be a same-color capture, which is forbidden (only the king captures same-color pieces).

The valid case is a **double manipulation**: on turn N, player A manipulates B's piece P next to A's knight K; on turn N+1, player B manipulates K to jump over P. K's manipulated move on turn N+1 is the knight's "move" for jump-capture purposes; P moved on the immediately preceding turn (N), so eligibility holds. The capturing knight K belongs to A (an enemy of the current player B), and the jumped piece P belongs to B — so this is **not** a same-color capture. The capture / decline decision is made by the player whose turn it currently is (B, the manipulator of the knight). Even though the jumped piece is the manipulator's own, the choice is presented and the manipulator may decline; in most situations declining is the rational outcome, but the rule does not prohibit the manipulator from clearing their own piece off the square (e.g. to free up a key square) by accepting the capture. This mirrors the bishop's double-manipulation reactive-capture nuance.

The player may always decline an offered jump-capture, in which case the jumped piece survives.

The knight may not capture more than one piece on a single turn. Only the jumped piece may be captured by jump-capture; other pieces adjacent to the landing square are not affected.

### **Invulnerability After Jumping ("leap between friend and foe")**

When the knight makes a **non-capturing** spatial move that jumps over a piece AND lands adjacent (chebyshev distance 1) to a piece of the **opposite allegiance** to the one it jumped, the knight is **invulnerable to capture during the immediately following opponent turn**:

* **Jump a friendly piece or the boulder → land adjacent to at least one enemy.** (This is the classic supported cavalry charge, unchanged from the previous version of the rule.)
* **Jump an enemy → land adjacent to at least one friendly piece or the boulder.** (New with the 2026-06 remake: the knight may crash *through* the enemy line, provided it lands where an ally backs it up.)

While invulnerable, no other piece may capture the knight via any move or action — this includes the king (friendly or enemy), whose special capture power does NOT override invulnerability. Invulnerability expires automatically when that opponent turn ends.

**The boulder counts as friendly-side in both roles** — as the jumped obstacle, and as the landing-adjacent support — and never counts as an enemy. This follows the general "the boulder is treated as a friendly piece by both sides" principle with no new exceptions.

**Why the opposite-allegiance form needs no exclusion clause.** The jumped square is always adjacent to the landing square (this is true for all three knight move families). Under formulations that measured both adjacencies at the landing, the jumped piece would trivially satisfy one of them, requiring careful "not counting the jumped piece" clauses. The opposite-allegiance form dissolves the problem: the piece you jumped and the piece you must land beside have opposite allegiances, so they can never be the same piece. There is nothing to exclude and nothing to remember.

**Both original design constraints remain enforced:**

1. *The enemy-involvement constraint* (anti-stall): invulnerability always requires an enemy in the pattern — either as the jumped piece or as the landing-adjacent piece. A knight bouncing over its own pieces in its own camp involves no enemy and earns nothing. This is what keeps the knight-versus-bishop endgame sound: a bishop pinning from chebyshev distance ≥ 3 on a clear diagonal can never be jumped (the only landing adjacent to it requires jumping a square *on* the pinning diagonal, which would have to be occupied — contradicting the pin) — so the knight cannot involve the bishop in any invulnerability pattern, and the reactive capture lands the moment the knight moves on the diagonal.

2. *The friendly-support constraint* (anti-infiltration): an enemy-vault grants protection only where a friendly piece or the boulder stands beside the landing. A lone knight deep in enemy territory has no such support — chaining leaps over enemy pieces earns nothing. The "catapult-over-the-attacker" abuse is likewise blocked: when an enemy steps adjacent to a supported knight and the knight vaults it, the knight's home-side supporter is left two squares behind — not adjacent to the landing — so no invulnerability is granted. Only a *forward* supporter (already adjacent to the landing square) enables the protected enemy-vault, which is precisely the "supported incremental advance" the rule intends to reward.

The adjacent piece may itself be **invulnerable**. The adjacency check is about *presence* — an opposing or supporting piece occupying the square — not about whether that piece can currently be captured.

Invulnerability does **not** trigger when the knight's move captures anything:

* not when the knight makes a standard capture at the landing square (even if the move also jumps over a surviving piece in transit),

* not when the knight makes a jump-capture of the jumped piece.

**Declined jump-captures and the enemy-vault.** A knight may leap over an enemy *without capturing it*: either the enemy is not jump-capture-eligible (it did not move on the immediately preceding turn), or the offered jump-capture is declined. Both are non-capturing leaps over an enemy, and both **can grant invulnerability** if a friendly piece or the boulder is adjacent to the landing. (Under the previous rule, declining a jump-capture never granted invulnerability; the remake makes the decline a genuine tactical option — leave the enemy standing, take the armor instead.)

**Knight movements caused by queen manipulation do not grant functional invulnerability.** When the queen manipulates an enemy knight and the knight jumps over a piece during the forced move, the knight's invulnerability is cleared at the start of the knight player's own next turn — before any opportunity to use it — because invulnerability expiration runs on the player whose turn is beginning. In effect, manipulated knights skip the protection: it isn't a reward the manipulator can hand to the opponent.

#### Thematic Note (non-normative)

The rule models the knight **leaping between friend and foe**. In the classic direction, a cavalry charge launches from friendly lines: the knight vaults one of its own troops (or the boulder) into close quarters with the enemy. In the remade mirror direction, the knight crashes *through* the enemy line into a position its own side already holds — bursting past a foe to rejoin its comrades. Both are committed, supported maneuvers, and both briefly make the rider hard to strike. What earns no protection is the unsupported move: leaping in empty space (no engagement) or weaving alone through enemy territory (no support). One side of the leap must be friend, the other foe — the knight is armored precisely when it rides the boundary between them.

#### Design history (non-normative)

The previous version required the jumped piece to be friendly/boulder and the landing to be adjacent to a non-jumped enemy — enemy-vaults never granted invulnerability. The 2026-06 remake generalized it to the opposite-allegiance form after exploring and rejecting: an origin-adjacency "catapult" variant (abusable — an attacker stepping adjacent to a supported knight handed it a protected escape vault), and a both-adjacencies-at-landing variant (required awkward jumped-piece exclusion clauses). The full ruleset as of immediately before the remake is preserved in `snapshots/rules_v2.0_pre_knight_invuln_remake/` and the git tag `rules-v2.0-pre-knight-invuln-remake`; the model `models/variant_freeze_v3/model_iter_0500.pt` was trained on the pre-remake rule.

---

# **Repetition Rule**

A player may not make a turn that causes a board state to appear **for the third time** during the game.

**Governing principle:** a board state captures all information that determines the set of legal moves at this position, EXCEPT for the restrictions enforced by the repetition rule itself (the state-history counts) and the tiny endgame rule (the distance-count history). Those two rules track game-state history that accumulates over time; they are not properties of the current position. Everything else that affects which moves are legal right now is part of the state.

Concretely, a board state includes:

* piece positions, types, colors

* per-piece status flags that gate this turn's legal moves:
  * **royal flag** (`is_royal`) and **transformed flag** (`is_transformed`) — together, the "queen markers" (form + identity)
  * **manipulation freeze** (`moved_by_queen`, Restriction 1) — a frozen piece cannot make a spatial move on its next turn
  * **invulnerability** — a piece marked invulnerable cannot be captured this turn; this filters opposing captures and so materially changes the legal-move set
  * **moved-last-turn flag** (derived) — True iff this piece moved on the immediately preceding turn AND that changes a legal turn of the player to move: their base-form queen sees it and could otherwise manipulate it (an enemy piece other than a king or a base-form queen; Restriction 2 blocks it now), OR a knight can jump-capture it (an empty landing square, the piece not invulnerable), OR a reactive-armed bishop can capture it (the piece not invulnerable). The capturing knight or bishop is the player's own and not frozen, or one their queen can manipulate (the double manipulation). False otherwise, since the legal-move set is then identical to that of a non-moved piece. *(Narrowed 2027-01-01, #664. Before, a queen seeing ANY piece that had moved, ANY enemy knight next to it, and ANY armed bishop were enough, which told apart positions with the same legal turns and let repetitions add up too slowly. One case is still counted although it changes nothing: a piece the queen could manipulate that has nowhere to go.)*
  * **reactive-armed flag** (derived, bishops/queen-as-bishop only) — True iff this bishop is enemy of the piece that moved on the immediately preceding turn, had unblocked diagonal LoS to that move's INITIAL square when the move began, AND can capture that piece in this turn (the piece is not invulnerable; the bishop is the player's own and not frozen, or one their queen can manipulate; #666, 2027-01-01). False for non-bishops, and for bishops not satisfying both conditions.

* boulder state: its position, **cooldown**, and **conditionally-included no-return memory**.

  The no-return memory (the last square the boulder occupied) is hashed only when it actually restricts the boulder's legal moves at this position. That requires ALL THREE of:
  - the boulder is not on cooldown (else it cannot move at all this turn, and last_square is irrelevant);
  - last_square is adjacent (chebyshev-1) to the boulder's current position (else last_square is not in the boulder's destination set regardless);
  - last_square is empty (else the no-return restriction is moot for one of two reasons below).

  Why "empty" specifically:
  - **A pawn at last_square** allows the boulder to capture-return to that square (the no-return rule applies only to non-capturing moves, and the rulebook explicitly carves out the pawn-capture exception). So the no-return restriction does not apply; the boulder may move there.
  - **A non-pawn at last_square** blocks the boulder for another reason: the boulder may capture pawns only, so it cannot move onto a non-pawn at all. The no-return restriction adds no further constraint.
  - **An empty last_square** is the only case where no-return actually subtracts a destination from the boulder's legal moves.

  In all other cases (cooldown blocking all moves; non-adjacent last_square; pawn or non-pawn at last_square), two states differing only in the no-return memory produce the same set of boulder legal moves and the same overall legal-move set, so they hash IDENTICALLY. Including the literal last_square in those cases would spuriously distinguish positions that are actually the same.

* whose turn it is, and whether it is White's first turn, on which White may not move the boulder (#666: if the starting position comes back later it is another state, because White may move the boulder then)

**Any difference in the legal turns is a different state** (the user, 2027-01-01). The reverse does not hold: piece properties such as invulnerability, the freeze and the queen form always count, also when the legal turns are the same.

What is NOT part of the board state for repetition purposes:

* **The literal coordinates of `last_move.final` or `last_move.initial`.** The relevance of last_move to legal moves is captured entirely by the derived per-piece "moved-last-turn" and per-bishop "reactive-armed" flags above. Two positions identical in all per-piece statuses but with different last_move squares hash to the SAME state when no rule actually consults the change. (Example: two states with the same bishop positions and the same set of armed bishops, but different `last_move.initial` squares that happen to lie on the same bishops' diagonal LoS — same legal moves, same hash.)
* The state-history counts of the repetition rule itself.
* The distance counts of the tiny endgame rule.

The last two are game-level rule-tracking accumulating across turns, not properties of the current position.

(Implementation note: the code's `get_state_hash` also includes two per-piece flags — `forbidden_square` and `forbidden_zone` — that belong to ALTERNATE manipulation-mode variants (not part of the active rule, which uses `moved_by_queen` freeze). They're hashed for variant correctness but are always `None` under the active rule and so have no effect here.)

If every legal turn would result in a player creating a third repetition, the player loses.

---

# **Tiny Endgame Rule**

## **Tiny Endgame Rule**

This rule applies only when ALL of the following hold:

* no pawns remain on the board, and

* there are **6 or fewer non-king non-neutral pieces** on the board, and

* the position **balances** under the cancel-queens + 1-to-2 valuation defined below.

The boulder is neutral and does not count toward the piece total. Kings are ignored from the count (so the count is of queens and non-queen non-king pieces only).

### **Queen counting**

For this rule:

* a **royal queen** counts as a **queen** regardless of transformation form (a royal queen transformed as a knight still counts as a queen)

* a **promoted queen** also counts as a **queen** regardless of form

### **Cancel-queens + 1-to-2 valuation**

For each side, count:

* **Q** = number of queens (royal + promoted, counted per above).

* **N** = number of non-king non-queen pieces (rooks, bishops, knights).

**Step 1 — Cancel queens.** Let `q = min(Q_W, Q_B)`. Subtract `q` from both `Q_W` and `Q_B`. After cancellation, one side (call it M) has `r = |Q_W − Q_B|` remaining queens; the other side (call it L) has zero queens.

**Step 2 — Valuation.** Each of M's `r` remaining queens is independently assigned a value from `{1, 2}`. Each non-king non-queen piece counts as `1`. The position **balances** iff there exists an assignment of queen values such that the two sides' totals are equal:

```
Σ (queen values) + N_M  =  N_L
```

If `r = 0` (both sides had the same number of queens before Step 1), the condition reduces to `N_M = N_L`.

### **Equivalent numerical condition**

Since each queen value lies in `{1, 2}` and there are `r` queens, the sum ranges over the integer interval `[r, 2r]`. The balance condition is:

```
r ≤ N_L − N_M ≤ 2r           (when r ≥ 1)
N_M = N_L                    (when r = 0)
```

### **Rationale**

The cancel-queens framing encodes that two opposing queens largely neutralize each other in tiny endgames via mutual bishop-form pinning. The 1-to-2 valuation reflects that a queen's effective material worth ranges from ~1 (when constrained) to ~2 (when its transformation/manipulation toolkit and bishop-form escape apply). The combined check activates the rule precisely on positions where neither side has enough material to force a win in practical turn counts.

**Why 1-to-2, not 1-to-3 (2026-05-26 update):** the previous 1-to-3 cap allowed positions like `K + Q vs K + 3 non-queen pieces` (e.g., K+Q vs K+2R+N) to count as balanced. Closer analysis showed all such positions are forceable for the +material side under optimal play. The two 0-bishop compositions in the 3-non-queen space are K+Q vs K+2R+N and K+Q vs K+2N+R; both are forceable.

The hardest of the two is K+2R+N: rook geometry leaves exactly 1 square uncovered (e.g., Kf2, Rb7, Rc2, Nf6 covers all squares except h2; when K moves to g2 to threaten h2, e2 becomes uncovered instead), forcing B's Q-as-B into a 4-state oscillation between h2 and e2, terminating via the repetition rule.

K+2N+R is the easier of the two. An example coverage layout is Nc3, Nf6, Rb7, Kg2. Knight coverage extends beyond the 16-square radius-2 movement range to include the 8 chebyshev-1 squares around the knight (its reactive jump-capture range), since bishop teleport-safety treats knight-jump-capturable squares as captureable per the rulebook's Bishop section. So each knight covers 24 squares (the chebyshev-≤2 box around it). Combined with R and K, this layout controls every non-W square. **In a position where a bishop (real or queen-in-bishop-form) has zero teleport-safe destinations, it has NO legal spatial moves at all** — bishop teleport is its only spatial mechanism, and the teleport-safety check rules out every destination. The bishop's only legal turns with that piece are queen actions (transformations) for a queen-in-bishop-form, or NONE at all for a real bishop (real bishops have no actions, only the teleport move). Q-as-B therefore must transform out of bishop form; once it does, the queen is now in a form (base / rook / knight) that occupies a square W's setup directly attacks, and W captures it on the next turn. The trap does not rely on the repetition rule (that mechanism is specific to the 2R+N case).

With 1 or 2 bishops in the 3-non-queen mix, the bishops continuously pin B's queen, making the trap easier still. The 1-to-2 cap removes over-coverage of these positions; they win on material rather than via rule-driven termination.

## **Royal Pieces**

A **royal piece** is a **king** or a **royal queen**.

## **Royal Distance**

The **royal distance** is the Manhattan distance between the closest pair of opposing royal pieces.

## **Distance Counts**

For each possible royal distance from **1 to 14**, keep a count of how many times that distance has occurred while this rule is active, measured in the **resulting position after each turn**.

* When this rule first becomes active, set the count for the current royal distance to **1**.

* After every **non-capture turn**, increase the count for the resulting royal distance by **1**.

* After every **capture**, reset all distance counts to **0**.  
   If this rule still applies after that capture, set the count for the resulting royal distance to **1**.

* A **king capturing the boulder** is a capture for this rule, like any other: it resets the counts and is exempt from the limit. It is irreversible and can happen at most once per game (there is one boulder), so it cannot make the game infinite. (Decided by the user, 2026-11-27.)

## **Limit**

A player may not make a **non-capture turn** if it would cause the count for the resulting royal distance to become greater than **3**.

If every legal turn would do so, that player loses.

## **Notes**

To help players understand the rule, an intuitive explanation is provided below. This provided explanation is not part of the game rules.

In these small pawnless endgames, the same few royal spacings cannot be used forever. Each spacing can only be used a limited number of times before someone must change the geometry or force the game forward.

---

# **Additional Clarifications**

* Players must make a turn if any legal turn exists.

* **No Legal Moves Loss.** If, at the start of a player's turn, that player has **no legal turn available** — meaning no piece they control can make a legal spatial move, no legal action is available, **and the player cannot make a legal boulder move** — that player **loses**. Because either player may move the boulder and moving the boulder counts as a turn, a player whose only available legal turn is a boulder move is **not** stuck — they must make it. The boulder counts toward "a legal turn exists" only when it is actually movable (it is not on cooldown, and a destination exists that satisfies the first-move and no-return restrictions). This loss can occur, for example, when the manipulated player's last manipulable piece is held in place by the queen's manipulation freeze (Restriction 1), they have no other piece able to move or act, and no legal boulder move is available. (The Repetition Rule and Tiny Endgame Rule use the same "is any legal turn available" test — boulder moves included — for their own no-legal-move loss conditions.)

* Players may not make a move or action on the opponent’s turn.

* Captures remove the piece immediately.

* If a royal piece is captured, the game continues unless the player has lost both royal pieces.

---

# **Victory**

A player wins immediately when they capture both:

* the opponent’s **king**, and

* the opponent’s **royal queen**.

The order of capture does not matter.

Promoted queens do not count toward victory.

