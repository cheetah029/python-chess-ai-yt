You are comparing two ways of dividing the statements of a game
description into RULES -- the parts of a game a player would name when
explaining it (how a piece moves, how a capture works, when the game
ends, who wins). Each comparison below shows two groupings of the same
statements, A and B, produced automatically. Groups that A and B share
are listed once as COMMON; then the groups found only in A, and only in
B. A statement may sit in several groups; statements in no group are
listed as ungrouped.

For EVERY comparison, decide which grouping divides the game into its
rules better, and is easier to read: "A", "B" or "tie". Then give a
one-line reason (at most 20 words) for each group found only in A or only
in B, saying whether that difference helps or hurts. If a side has more
than 12 such groups, comment on the 12 that matter
most and say how many you skipped. Judge each comparison on its own; do
not guess how the groupings were made.

Answer from this text alone: do not read files, search, or run tools,
except to write your answer where the instructions you were given say.
Your answer is ONE JSON object and nothing else, of this shape:

{"comparisons": {"P1": {"verdict": "A", "reason": "<= 30 words",
                         "differences": [{"group": "A3", "reason": "..."},
                                         {"group": "B1", "reason": "..."}],
                         "skipped": 0},
                  "P2": {...}}}


# Comparison P1

## The game

A chess variant with extra rules: a boulder either player may move, a queen that can take other forms and move enemy pieces, knights that capture by jumping and can become invulnerable, bishops that teleport and capture pieces that move into their reach, a rule against repeating positions, and a "tiny endgame" rule that ends games with few pieces left. The 44 groups A and B share are left out; 158 of the 776 statements are in groups that differ, and only those are listed.

## The statements

```
 63  legal(PLAYER,move(queen,FF,FR,TF,TR)) :- true(control(PLAYER)) & true(cell(FF,FR,PLAYER,queen)) & true(queen_form(FF,FR,base)) & king_step(FF,FR,TF,TR) & ~friend_at(PLAYER,TF,TR) & ~true(invulnerable(TF,TR)) & ~true(manipulation_freeze(FF,FR)) & ~center_crossing_blocked(FF,FR,TF,TR) & ~tiny_endgame_forbids(move(queen,FF,FR,TF,TR)) & ~repetition_forbids(PLAYER,move(queen,FF,FR,TF,TR))
 73  legal(PLAYER,move(boulder,intersection,TF,TR)) :- true(control(PLAYER)) & true(boulder_at(intersection)) & true(boulder_first_move) & true(boulder_cooldown(0)) & boulder_first_dest(TF,TR) & empty(TF,TR) & ~and_white_and_turn_1(PLAYER) & ~tiny_endgame_forbids(move(boulder,intersection,TF,TR)) & ~repetition_forbids(PLAYER,move(boulder,intersection,TF,TR))
 74  legal(PLAYER,move(boulder,intersection,TF,TR)) :- true(control(PLAYER)) & true(boulder_at(intersection)) & true(boulder_first_move) & true(boulder_cooldown(0)) & boulder_first_dest(TF,TR) & pawn_at(TF,TR) & ~and_white_and_turn_1(PLAYER) & ~tiny_endgame_forbids(move(boulder,intersection,TF,TR)) & ~repetition_forbids(PLAYER,move(boulder,intersection,TF,TR))
 75  legal(PLAYER,move(boulder,FF,FR,TF,TR)) :- true(control(PLAYER)) & true(cell(FF,FR,none,boulder)) & true(boulder_cooldown(0)) & king_step(FF,FR,TF,TR) & empty(TF,TR) & ~true(boulder_last(TF,TR)) & ~tiny_endgame_forbids(move(boulder,FF,FR,TF,TR)) & ~repetition_forbids(PLAYER,move(boulder,FF,FR,TF,TR))
 76  legal(PLAYER,move(boulder,FF,FR,TF,TR)) :- true(control(PLAYER)) & true(cell(FF,FR,none,boulder)) & true(boulder_cooldown(0)) & king_step(FF,FR,TF,TR) & pawn_at(TF,TR) & ~true(invulnerable(TF,TR)) & ~tiny_endgame_forbids(move(boulder,FF,FR,TF,TR)) & ~repetition_forbids(PLAYER,move(boulder,FF,FR,TF,TR))
 77  legal(PLAYER,move(queen,FF,FR,MF,MR)) :- true(control(PLAYER)) & true(cell(FF,FR,PLAYER,queen)) & true(queen_form(FF,FR,rook)) & rook_step(FF,FR,MF,MR,DIR1) & ~friend_at(PLAYER,MF,MR) & ~true(invulnerable(MF,MR)) & ~true(manipulation_freeze(FF,FR)) & ~tiny_endgame_forbids(move(queen,FF,FR,MF,MR)) & ~repetition_forbids(PLAYER,move(queen,FF,FR,MF,MR))
 78  legal(PLAYER,move(queen,FF,FR,TF,TR)) :- true(control(PLAYER)) & true(cell(FF,FR,PLAYER,queen)) & true(queen_form(FF,FR,rook)) & rook_step(FF,FR,MF,MR,DIR1) & ~friend_at(PLAYER,MF,MR) & ~occupied(MF,MR) & perpendicular(DIR1,DIR2) & sweep_path(MF,MR,TF,TR,DIR2) & ~friend_at(PLAYER,TF,TR) & ~true(invulnerable(TF,TR)) & ~true(manipulation_freeze(FF,FR)) & ~tiny_endgame_forbids(move(queen,FF,FR,TF,TR)) & ~repetition_forbids(PLAYER,move(queen,FF,FR,TF,TR))
 79  legal(PLAYER,move(queen,FF,FR,TF,TR)) :- true(control(PLAYER)) & true(cell(FF,FR,PLAYER,queen)) & true(queen_form(FF,FR,knight)) & knight_step(FF,FR,TF,TR) & ~friend_at(PLAYER,TF,TR) & ~true(invulnerable(TF,TR)) & ~true(manipulation_freeze(FF,FR)) & ~tiny_endgame_forbids(move(queen,FF,FR,TF,TR)) & ~repetition_forbids(PLAYER,move(queen,FF,FR,TF,TR))
 80  legal(PLAYER,move(queen,FF,FR,TF,TR)) :- true(control(PLAYER)) & true(cell(FF,FR,PLAYER,queen)) & true(queen_form(FF,FR,bishop)) & file(TF) & rank(TR) & distinct(FF,TF) & empty(TF,TR) & ~enemy_can_reach(PLAYER,FF,FR,TF,TR) & ~true(manipulation_freeze(FF,FR)) & ~tiny_endgame_forbids(move(queen,FF,FR,TF,TR)) & ~repetition_forbids(PLAYER,move(queen,FF,FR,TF,TR))
 81  legal(PLAYER,move(queen,FF,FR,TF,TR)) :- true(control(PLAYER)) & true(cell(FF,FR,PLAYER,queen)) & true(queen_form(FF,FR,bishop)) & file(TF) & rank(TR) & distinct(FR,TR) & empty(TF,TR) & ~enemy_can_reach(PLAYER,FF,FR,TF,TR) & ~true(manipulation_freeze(FF,FR)) & ~tiny_endgame_forbids(move(queen,FF,FR,TF,TR)) & ~repetition_forbids(PLAYER,move(queen,FF,FR,TF,TR))
 82  legal(PLAYER,noop) :- true(control(OTHER)) & opponent(OTHER,PLAYER)
 83  after(cell(F,R,C,P),MOVER,move(PIECE,FF,FR,TF,TR)) :- true(cell(F,R,C,P)) & distinct(PIECE,boulder) & distinct(F,FF) & distinct(F,TF)
 84  after(cell(F,R,C,P),MOVER,move(PIECE,FF,FR,TF,TR)) :- true(cell(F,R,C,P)) & distinct(PIECE,boulder) & distinct(F,FF) & distinct(R,TR)
 85  after(cell(F,R,C,P),MOVER,move(PIECE,FF,FR,TF,TR)) :- true(cell(F,R,C,P)) & distinct(PIECE,boulder) & distinct(R,FR) & distinct(F,TF)
 86  after(cell(F,R,C,P),MOVER,move(PIECE,FF,FR,TF,TR)) :- true(cell(F,R,C,P)) & distinct(PIECE,boulder) & distinct(R,FR) & distinct(R,TR)
 87  after(cell(TF,TR,MOVER,PIECE),MOVER,move(PIECE,FF,FR,TF,TR)) :- distinct(PIECE,boulder) & distinct(PIECE,pawn)
 88  after(cell(TF,TR,MOVER,PIECE),MOVER,move(PIECE,FF,FR,TF,TR)) :- distinct(PIECE,boulder) & ~last_rank(MOVER,TR)
 89  after(cell(TF,TR,MOVER,queen),MOVER,promote(FF,FR,TF,TR,FORM))
 90  after(cell(F,R,C,P),MOVER,promote(FF,FR,TF,TR,FORM)) :- true(cell(F,R,C,P)) & distinct(F,FF) & distinct(F,TF)
 91  after(cell(F,R,C,P),MOVER,promote(FF,FR,TF,TR,FORM)) :- true(cell(F,R,C,P)) & distinct(F,FF) & distinct(R,TR)
 92  after(cell(F,R,C,P),MOVER,promote(FF,FR,TF,TR,FORM)) :- true(cell(F,R,C,P)) & distinct(R,FR) & distinct(F,TF)
 93  after(cell(F,R,C,P),MOVER,promote(FF,FR,TF,TR,FORM)) :- true(cell(F,R,C,P)) & distinct(R,FR) & distinct(R,TR)
 94  after(cell(F,R,none,boulder),MOVER,move(PIECE,FF,FR,TF,TR)) :- true(cell(F,R,none,boulder)) & distinct(PIECE,boulder) & distinct(F,TF)
 95  after(cell(F,R,none,boulder),MOVER,move(PIECE,FF,FR,TF,TR)) :- true(cell(F,R,none,boulder)) & distinct(PIECE,boulder) & distinct(R,TR)
 96  after(cell(TF,TR,none,boulder),MOVER,move(boulder,FF,FR,TF,TR))
 97  after(cell(TF,TR,none,boulder),MOVER,move(boulder,intersection,TF,TR))
 98  after(cell(F,R,C,P),MOVER,move(boulder,FF,FR,TF,TR)) :- true(cell(F,R,C,P)) & distinct(P,boulder) & distinct(F,TF)
 99  after(cell(F,R,C,P),MOVER,move(boulder,FF,FR,TF,TR)) :- true(cell(F,R,C,P)) & distinct(P,boulder) & distinct(R,TR)
100  after(cell(F,R,C,P),MOVER,move(boulder,intersection,TF,TR)) :- true(cell(F,R,C,P)) & distinct(F,TF)
101  after(cell(F,R,C,P),MOVER,move(boulder,intersection,TF,TR)) :- true(cell(F,R,C,P)) & distinct(R,TR)
102  after(cell(F,R,C,P),MOVER,transform(QF,QR,NEW_FORM)) :- true(cell(F,R,C,P))
103  after(cell(TF,TR,OWNER,PIECE),MOVER,manipulate(QF,QR,EF,ER,TF,TR)) :- true(cell(EF,ER,OWNER,PIECE))
104  after(cell(F,R,C,P),MOVER,manipulate(QF,QR,EF,ER,TF,TR)) :- true(cell(F,R,C,P)) & distinct(F,EF) & distinct(F,TF)
105  after(cell(F,R,C,P),MOVER,manipulate(QF,QR,EF,ER,TF,TR)) :- true(cell(F,R,C,P)) & distinct(F,EF) & distinct(R,TR)
106  after(cell(F,R,C,P),MOVER,manipulate(QF,QR,EF,ER,TF,TR)) :- true(cell(F,R,C,P)) & distinct(R,ER) & distinct(F,TF)
107  after(cell(F,R,C,P),MOVER,manipulate(QF,QR,EF,ER,TF,TR)) :- true(cell(F,R,C,P)) & distinct(R,ER) & distinct(R,TR)
108  after(cell(TF,TR,OWNER,queen),MOVER,manipulate_promote(QF,QR,EF,ER,TF,TR,FORM)) :- true(cell(EF,ER,OWNER,pawn))
109  after(cell(F,R,C,P),MOVER,manipulate_promote(QF,QR,EF,ER,TF,TR,FORM)) :- true(cell(F,R,C,P)) & distinct(F,EF) & distinct(F,TF)
110  after(cell(F,R,C,P),MOVER,manipulate_promote(QF,QR,EF,ER,TF,TR,FORM)) :- true(cell(F,R,C,P)) & distinct(F,EF) & distinct(R,TR)
111  after(cell(F,R,C,P),MOVER,manipulate_promote(QF,QR,EF,ER,TF,TR,FORM)) :- true(cell(F,R,C,P)) & distinct(R,ER) & distinct(F,TF)
112  after(cell(F,R,C,P),MOVER,manipulate_promote(QF,QR,EF,ER,TF,TR,FORM)) :- true(cell(F,R,C,P)) & distinct(R,ER) & distinct(R,TR)
113  after(cell(TF,TR,MOVER,knight),MOVER,jump_capture(FF,FR,TF,TR,JF,JR)) :- true(cell(FF,FR,MOVER,knight))
114  after(cell(TF,TR,MOVER,queen),MOVER,jump_capture(FF,FR,TF,TR,JF,JR)) :- true(cell(FF,FR,MOVER,queen))
115  after(cell(F,R,C,P),MOVER,jump_capture(FF,FR,TF,TR,JF,JR)) :- true(cell(F,R,C,P)) & distinct(F,FF) & distinct(F,TF) & distinct(F,JF)
116  after(cell(F,R,C,P),MOVER,jump_capture(FF,FR,TF,TR,JF,JR)) :- true(cell(F,R,C,P)) & distinct(F,FF) & distinct(F,TF) & distinct(R,JR)
117  after(cell(F,R,C,P),MOVER,jump_capture(FF,FR,TF,TR,JF,JR)) :- true(cell(F,R,C,P)) & distinct(F,FF) & distinct(R,TR) & distinct(F,JF)
118  after(cell(F,R,C,P),MOVER,jump_capture(FF,FR,TF,TR,JF,JR)) :- true(cell(F,R,C,P)) & distinct(F,FF) & distinct(R,TR) & distinct(R,JR)
119  after(cell(F,R,C,P),MOVER,jump_capture(FF,FR,TF,TR,JF,JR)) :- true(cell(F,R,C,P)) & distinct(R,FR) & distinct(F,TF) & distinct(F,JF)
120  after(cell(F,R,C,P),MOVER,jump_capture(FF,FR,TF,TR,JF,JR)) :- true(cell(F,R,C,P)) & distinct(R,FR) & distinct(F,TF) & distinct(R,JR)
121  after(cell(F,R,C,P),MOVER,jump_capture(FF,FR,TF,TR,JF,JR)) :- true(cell(F,R,C,P)) & distinct(R,FR) & distinct(R,TR) & distinct(F,JF)
122  after(cell(F,R,C,P),MOVER,jump_capture(FF,FR,TF,TR,JF,JR)) :- true(cell(F,R,C,P)) & distinct(R,FR) & distinct(R,TR) & distinct(R,JR)
123  after(cell(TF,TR,PLAYER,bishop),PLAYER,reactive_capture(BF,BR,TF,TR)) :- true(cell(BF,BR,PLAYER,bishop))
124  after(cell(TF,TR,PLAYER,queen),PLAYER,reactive_capture(BF,BR,TF,TR)) :- true(cell(BF,BR,PLAYER,queen))
125  after(cell(F,R,C,P),PLAYER,reactive_capture(BF,BR,TF,TR)) :- true(cell(F,R,C,P)) & distinct(F,BF) & distinct(F,TF)
126  after(cell(F,R,C,P),PLAYER,reactive_capture(BF,BR,TF,TR)) :- true(cell(F,R,C,P)) & distinct(F,BF) & distinct(R,TR)
127  after(cell(F,R,C,P),PLAYER,reactive_capture(BF,BR,TF,TR)) :- true(cell(F,R,C,P)) & distinct(R,BR) & distinct(F,TF)
128  after(cell(F,R,C,P),PLAYER,reactive_capture(BF,BR,TF,TR)) :- true(cell(F,R,C,P)) & distinct(R,BR) & distinct(R,TR)
129  after(cell(TF,TR,OWNER,P),MOVER,manipulate_jump_capture(QF,QR,EF,ER,TF,TR,JF,JR)) :- true(cell(EF,ER,OWNER,P))
130  after(cell(F,R,C,P),MOVER,manipulate_jump_capture(QF,QR,EF,ER,TF,TR,JF,JR)) :- true(cell(F,R,C,P)) & distinct(F,EF) & distinct(F,JF)
131  after(cell(F,R,C,P),MOVER,manipulate_jump_capture(QF,QR,EF,ER,TF,TR,JF,JR)) :- true(cell(F,R,C,P)) & distinct(F,EF) & distinct(R,JR)
132  after(cell(F,R,C,P),MOVER,manipulate_jump_capture(QF,QR,EF,ER,TF,TR,JF,JR)) :- true(cell(F,R,C,P)) & distinct(R,ER) & distinct(F,JF)
133  after(cell(F,R,C,P),MOVER,manipulate_jump_capture(QF,QR,EF,ER,TF,TR,JF,JR)) :- true(cell(F,R,C,P)) & distinct(R,ER) & distinct(R,JR)
166  promo_form_available(OWNER,queen) :- role(OWNER)
170  legal(PLAYER,promote(FF,FR,FF,TR,FORM)) :- true(control(PLAYER)) & true(cell(FF,FR,PLAYER,pawn)) & pawn_forward(PLAYER,FR,TR) & last_rank(PLAYER,TR) & ~occupied(FF,TR) & promo_form_available(PLAYER,FORM) & ~true(manipulation_freeze(FF,FR)) & ~repetition_forbids(PLAYER,promote(FF,FR,FF,TR,FORM))
171  legal(PLAYER,promote(FF,FR,FF,TR,FORM)) :- true(control(PLAYER)) & true(cell(FF,FR,PLAYER,pawn)) & pawn_forward(PLAYER,FR,TR) & last_rank(PLAYER,TR) & enemy_at(PLAYER,FF,TR) & ~true(invulnerable(FF,TR)) & promo_form_available(PLAYER,FORM) & ~true(manipulation_freeze(FF,FR)) & ~repetition_forbids(PLAYER,promote(FF,FR,FF,TR,FORM))
172  legal(PLAYER,promote(FF,FR,TF,TR,FORM)) :- true(control(PLAYER)) & true(cell(FF,FR,PLAYER,pawn)) & pawn_forward(PLAYER,FR,TR) & last_rank(PLAYER,TR) & file_adj(FF,TF) & enemy_at(PLAYER,TF,TR) & ~true(invulnerable(TF,TR)) & promo_form_available(PLAYER,FORM) & ~true(manipulation_freeze(FF,FR)) & ~center_crossing_blocked(FF,FR,TF,TR) & ~repetition_forbids(PLAYER,promote(FF,FR,TF,TR,FORM))
173  after(queen_form(TF,TR,base),MOVER,promote(FF,FR,TF,TR,queen))
174  after(queen_form(TF,TR,FORM),MOVER,promote(FF,FR,TF,TR,FORM)) :- distinct(FORM,queen)
175  after(queen_form(F,R,NEW_FORM),MOVER,transform(F,R,NEW_FORM))
177  after(queen_form(TF,TR,FORM),MOVER,move(queen,FF,FR,TF,TR)) :- true(queen_form(FF,FR,FORM))
178  after(queen_form(TF,TR,FORM),MOVER,manipulate(QF,QR,EF,ER,TF,TR)) :- true(queen_form(EF,ER,FORM))
179  after(queen_form(TF,TR,FORM),PLAYER,reactive_capture(BF,BR,TF,TR)) :- true(queen_form(BF,BR,FORM))
180  after(queen_form(TF,TR,FORM),MOVER,jump_capture(FF,FR,TF,TR,JF,JR)) :- true(queen_form(FF,FR,FORM))
181  after(queen_form(TF,TR,base),MOVER,manipulate_promote(QF,QR,EF,ER,TF,TR,queen))
182  after(queen_form(TF,TR,FORM),MOVER,manipulate_promote(QF,QR,EF,ER,TF,TR,FORM)) :- distinct(FORM,queen)
183  after(queen_form(TF,TR,FORM),MOVER,manipulate_jump_capture(QF,QR,EF,ER,TF,TR,JF,JR)) :- true(queen_form(EF,ER,FORM))
283  can_capture_to(ATK,queen,FF,FR,TF,TR) :- true(queen_form(FF,FR,base)) & king_step(FF,FR,TF,TR) & ~center_crossing_blocked(FF,FR,TF,TR)
287  can_capture_to(ATK,queen,FF,FR,MF,MR) :- true(queen_form(FF,FR,rook)) & rook_step(FF,FR,MF,MR,DIR1)
288  can_capture_to(ATK,queen,FF,FR,TF,TR) :- true(queen_form(FF,FR,rook)) & rook_step(FF,FR,MF,MR,DIR1) & ~occupied(MF,MR) & perpendicular(DIR1,DIR2) & sweep_path(MF,MR,TF,TR,DIR2)
289  can_capture_to(ATK,queen,FF,FR,TF,TR) :- true(queen_form(FF,FR,knight)) & knight_step(FF,FR,TF,TR)
303  can_capture_to_except(ATK,queen,FF,FR,TF,TR,XF,XR) :- true(queen_form(FF,FR,base)) & king_step(FF,FR,TF,TR) & ~center_crossing_blocked(FF,FR,TF,TR)
304  can_capture_to_except(ATK,queen,FF,FR,MF,MR,XF,XR) :- true(queen_form(FF,FR,rook)) & rook_step(FF,FR,MF,MR,DIR1)
305  can_capture_to_except(ATK,queen,FF,FR,TF,TR,XF,XR) :- true(queen_form(FF,FR,rook)) & rook_step(FF,FR,MF,MR,DIR1) & ~occupied_except(MF,MR,XF,XR) & perpendicular(DIR1,DIR2) & sweep_path_except(MF,MR,TF,TR,DIR2,XF,XR)
306  can_capture_to_except(ATK,queen,FF,FR,TF,TR,XF,XR) :- true(queen_form(FF,FR,knight)) & knight_step(FF,FR,TF,TR)
332  pawn_at(F,R) :- true(cell(F,R,C,pawn))
333  and_white_and_turn_1(white) :- true(turn_number(1))
334  after(captured_friendly(OWNER,pawn),MOVER,move(boulder,intersection,TF,TR)) :- true(cell(TF,TR,OWNER,pawn))
335  after(captured_friendly(OWNER,PIECE_TYPE),MOVER,move(MOVING_PIECE,FF,FR,TF,TR)) :- true(cell(TF,TR,OWNER,PIECE_TYPE)) & role(OWNER)
336  after(captured_friendly(OWNER,PIECE_TYPE),MOVER,manipulate(QF,QR,EF,ER,TF,TR)) :- true(cell(TF,TR,OWNER,PIECE_TYPE)) & opponent(EF_OWNER,OWNER) & true(cell(EF,ER,EF_OWNER,EF_PIECE))
337  after(captured_friendly(OWNER,PIECE_TYPE),TURN_ROLE,TURN_MOVE) :- true(captured_friendly(OWNER,PIECE_TYPE))
338  after(captured_friendly(OWNER,PIECE_TYPE),MOVER,promote(FF,FR,TF,TR,FORM)) :- true(cell(TF,TR,OWNER,PIECE_TYPE))
339  after(captured_friendly(OWNER,PIECE_TYPE),MOVER,manipulate_promote(QF,QR,EF,ER,TF,TR,FORM)) :- true(cell(TF,TR,OWNER,PIECE_TYPE))
340  after(captured_friendly(OWNER,PIECE_TYPE),MOVER,jump_capture(FF,FR,TF,TR,JF,JR)) :- true(cell(JF,JR,OWNER,PIECE_TYPE))
341  after(captured_friendly(OWNER,PIECE_TYPE),PLAYER,reactive_capture(BF,BR,TF,TR)) :- true(cell(TF,TR,OWNER,PIECE_TYPE))
342  after(captured_friendly(OWNER,PIECE_TYPE),MOVER,manipulate_jump_capture(QF,QR,EF,ER,TF,TR,JF,JR)) :- true(cell(JF,JR,OWNER,PIECE_TYPE))
348  after(boulder_last(FF,FR),MOVER,move(boulder,FF,FR,TF,TR)) :- distinct(FF,intersection)
392  allowed_form(OWNER,rook) :- true(captured_friendly(OWNER,rook))
393  allowed_form(OWNER,bishop) :- true(captured_friendly(OWNER,bishop))
394  allowed_form(OWNER,knight) :- true(captured_friendly(OWNER,knight))
395  allowed_form(OWNER,base)
396  legal(PLAYER,transform(F,R,NEW_FORM)) :- true(control(PLAYER)) & true(cell(F,R,PLAYER,queen)) & true(queen_form(F,R,CUR_FORM)) & allowed_form(PLAYER,NEW_FORM) & distinct(NEW_FORM,base) & distinct(NEW_FORM,CUR_FORM) & ~tiny_endgame_forbids(transform(F,R,NEW_FORM)) & ~repetition_forbids(PLAYER,transform(F,R,NEW_FORM))
397  legal(PLAYER,transform(F,R,base)) :- true(control(PLAYER)) & true(cell(F,R,PLAYER,queen)) & true(queen_form(F,R,CUR_FORM)) & distinct(CUR_FORM,base) & ~tiny_endgame_forbids(transform(F,R,base)) & ~repetition_forbids(PLAYER,transform(F,R,base))
400  legal(PLAYER,manipulate(QF,QR,EF,ER,TF,ER)) :- true(control(PLAYER)) & true(cell(QF,QR,PLAYER,queen)) & true(queen_form(QF,QR,base)) & queen_los(QF,QR,EF,ER) & manipulable_target(PLAYER,EF,ER) & true(cell(EF,ER,OWNER,pawn)) & file_adj(EF,TF) & ~occupied(TF,ER) & ~tiny_endgame_forbids(manipulate(QF,QR,EF,ER,TF,ER)) & ~repetition_forbids(PLAYER,manipulate(QF,QR,EF,ER,TF,ER))
401  legal(PLAYER,manipulate(QF,QR,EF,ER,EF,TR)) :- true(control(PLAYER)) & true(cell(QF,QR,PLAYER,queen)) & true(queen_form(QF,QR,base)) & queen_los(QF,QR,EF,ER) & manipulable_target(PLAYER,EF,ER) & true(cell(EF,ER,OWNER,pawn)) & pawn_forward(OWNER,ER,TR) & ~last_rank(OWNER,TR) & ~occupied(EF,TR) & ~tiny_endgame_forbids(manipulate(QF,QR,EF,ER,EF,TR)) & ~repetition_forbids(PLAYER,manipulate(QF,QR,EF,ER,EF,TR))
402  legal(PLAYER,manipulate(QF,QR,EF,ER,EF,TR)) :- true(control(PLAYER)) & true(cell(QF,QR,PLAYER,queen)) & true(queen_form(QF,QR,base)) & queen_los(QF,QR,EF,ER) & manipulable_target(PLAYER,EF,ER) & true(cell(EF,ER,OWNER,pawn)) & pawn_forward(OWNER,ER,TR) & ~last_rank(OWNER,TR) & enemy_at(OWNER,EF,TR) & ~true(invulnerable(EF,TR)) & ~tiny_endgame_forbids(manipulate(QF,QR,EF,ER,EF,TR)) & ~repetition_forbids(PLAYER,manipulate(QF,QR,EF,ER,EF,TR))
403  legal(PLAYER,manipulate(QF,QR,EF,ER,TF,TR)) :- true(control(PLAYER)) & true(cell(QF,QR,PLAYER,queen)) & true(queen_form(QF,QR,base)) & queen_los(QF,QR,EF,ER) & manipulable_target(PLAYER,EF,ER) & true(cell(EF,ER,OWNER,pawn)) & pawn_forward(OWNER,ER,TR) & ~last_rank(OWNER,TR) & file_adj(EF,TF) & enemy_at(OWNER,TF,TR) & ~true(invulnerable(TF,TR)) & ~center_crossing_blocked(EF,ER,TF,TR) & ~tiny_endgame_forbids(manipulate(QF,QR,EF,ER,TF,TR)) & ~repetition_forbids(PLAYER,manipulate(QF,QR,EF,ER,TF,TR))
404  legal(PLAYER,manipulate(QF,QR,EF,ER,MF,MR)) :- true(control(PLAYER)) & true(cell(QF,QR,PLAYER,queen)) & true(queen_form(QF,QR,base)) & queen_los(QF,QR,EF,ER) & manipulable_target(PLAYER,EF,ER) & true(cell(EF,ER,OWNER,rook)) & rook_step(EF,ER,MF,MR,DIR1) & ~friend_at(OWNER,MF,MR) & ~true(invulnerable(MF,MR)) & ~tiny_endgame_forbids(manipulate(QF,QR,EF,ER,MF,MR)) & ~repetition_forbids(PLAYER,manipulate(QF,QR,EF,ER,MF,MR))
405  legal(PLAYER,manipulate(QF,QR,EF,ER,TF,TR)) :- true(control(PLAYER)) & true(cell(QF,QR,PLAYER,queen)) & true(queen_form(QF,QR,base)) & queen_los(QF,QR,EF,ER) & manipulable_target(PLAYER,EF,ER) & true(cell(EF,ER,OWNER,rook)) & rook_step(EF,ER,MF,MR,DIR1) & ~friend_at(OWNER,MF,MR) & ~occupied(MF,MR) & perpendicular(DIR1,DIR2) & sweep_path(MF,MR,TF,TR,DIR2) & ~friend_at(OWNER,TF,TR) & ~true(invulnerable(TF,TR)) & ~tiny_endgame_forbids(manipulate(QF,QR,EF,ER,TF,TR)) & ~repetition_forbids(PLAYER,manipulate(QF,QR,EF,ER,TF,TR))
406  legal(PLAYER,manipulate(QF,QR,EF,ER,TF,TR)) :- true(control(PLAYER)) & true(cell(QF,QR,PLAYER,queen)) & true(queen_form(QF,QR,base)) & queen_los(QF,QR,EF,ER) & manipulable_target(PLAYER,EF,ER) & true(cell(EF,ER,OWNER,knight)) & knight_step(EF,ER,TF,TR) & ~friend_at(OWNER,TF,TR) & ~true(invulnerable(TF,TR)) & ~tiny_endgame_forbids(manipulate(QF,QR,EF,ER,TF,TR)) & ~repetition_forbids(PLAYER,manipulate(QF,QR,EF,ER,TF,TR))
407  legal(PLAYER,manipulate(QF,QR,EF,ER,TF,TR)) :- true(control(PLAYER)) & true(cell(QF,QR,PLAYER,queen)) & true(queen_form(QF,QR,base)) & queen_los(QF,QR,EF,ER) & manipulable_target(PLAYER,EF,ER) & true(cell(EF,ER,OWNER,bishop)) & file(TF) & rank(TR) & distinct(EF,TF) & empty(TF,TR) & ~enemy_can_reach(OWNER,EF,ER,TF,TR) & ~tiny_endgame_forbids(manipulate(QF,QR,EF,ER,TF,TR)) & ~repetition_forbids(PLAYER,manipulate(QF,QR,EF,ER,TF,TR))
408  legal(PLAYER,manipulate(QF,QR,EF,ER,TF,TR)) :- true(control(PLAYER)) & true(cell(QF,QR,PLAYER,queen)) & true(queen_form(QF,QR,base)) & queen_los(QF,QR,EF,ER) & manipulable_target(PLAYER,EF,ER) & true(cell(EF,ER,OWNER,bishop)) & file(TF) & rank(TR) & distinct(ER,TR) & empty(TF,TR) & ~enemy_can_reach(OWNER,EF,ER,TF,TR) & ~tiny_endgame_forbids(manipulate(QF,QR,EF,ER,TF,TR)) & ~repetition_forbids(PLAYER,manipulate(QF,QR,EF,ER,TF,TR))
409  legal(PLAYER,manipulate(QF,QR,EF,ER,MF,MR)) :- true(control(PLAYER)) & true(cell(QF,QR,PLAYER,queen)) & true(queen_form(QF,QR,base)) & queen_los(QF,QR,EF,ER) & manipulable_target(PLAYER,EF,ER) & true(cell(EF,ER,OWNER,queen)) & true(queen_form(EF,ER,rook)) & rook_step(EF,ER,MF,MR,DIR1) & ~friend_at(OWNER,MF,MR) & ~true(invulnerable(MF,MR)) & ~tiny_endgame_forbids(manipulate(QF,QR,EF,ER,MF,MR)) & ~repetition_forbids(PLAYER,manipulate(QF,QR,EF,ER,MF,MR))
410  legal(PLAYER,manipulate(QF,QR,EF,ER,TF,TR)) :- true(control(PLAYER)) & true(cell(QF,QR,PLAYER,queen)) & true(queen_form(QF,QR,base)) & queen_los(QF,QR,EF,ER) & manipulable_target(PLAYER,EF,ER) & true(cell(EF,ER,OWNER,queen)) & true(queen_form(EF,ER,rook)) & rook_step(EF,ER,MF,MR,DIR1) & ~friend_at(OWNER,MF,MR) & ~occupied(MF,MR) & perpendicular(DIR1,DIR2) & sweep_path(MF,MR,TF,TR,DIR2) & ~friend_at(OWNER,TF,TR) & ~true(invulnerable(TF,TR)) & ~tiny_endgame_forbids(manipulate(QF,QR,EF,ER,TF,TR)) & ~repetition_forbids(PLAYER,manipulate(QF,QR,EF,ER,TF,TR))
411  legal(PLAYER,manipulate(QF,QR,EF,ER,TF,TR)) :- true(control(PLAYER)) & true(cell(QF,QR,PLAYER,queen)) & true(queen_form(QF,QR,base)) & queen_los(QF,QR,EF,ER) & manipulable_target(PLAYER,EF,ER) & true(cell(EF,ER,OWNER,queen)) & true(queen_form(EF,ER,knight)) & knight_step(EF,ER,TF,TR) & ~friend_at(OWNER,TF,TR) & ~true(invulnerable(TF,TR)) & ~tiny_endgame_forbids(manipulate(QF,QR,EF,ER,TF,TR)) & ~repetition_forbids(PLAYER,manipulate(QF,QR,EF,ER,TF,TR))
412  legal(PLAYER,manipulate(QF,QR,EF,ER,TF,TR)) :- true(control(PLAYER)) & true(cell(QF,QR,PLAYER,queen)) & true(queen_form(QF,QR,base)) & queen_los(QF,QR,EF,ER) & manipulable_target(PLAYER,EF,ER) & true(cell(EF,ER,OWNER,queen)) & true(queen_form(EF,ER,bishop)) & file(TF) & rank(TR) & distinct(EF,TF) & empty(TF,TR) & ~enemy_can_reach(OWNER,EF,ER,TF,TR) & ~tiny_endgame_forbids(manipulate(QF,QR,EF,ER,TF,TR)) & ~repetition_forbids(PLAYER,manipulate(QF,QR,EF,ER,TF,TR))
413  legal(PLAYER,manipulate(QF,QR,EF,ER,TF,TR)) :- true(control(PLAYER)) & true(cell(QF,QR,PLAYER,queen)) & true(queen_form(QF,QR,base)) & queen_los(QF,QR,EF,ER) & manipulable_target(PLAYER,EF,ER) & true(cell(EF,ER,OWNER,queen)) & true(queen_form(EF,ER,bishop)) & file(TF) & rank(TR) & distinct(ER,TR) & empty(TF,TR) & ~enemy_can_reach(OWNER,EF,ER,TF,TR) & ~tiny_endgame_forbids(manipulate(QF,QR,EF,ER,TF,TR)) & ~repetition_forbids(PLAYER,manipulate(QF,QR,EF,ER,TF,TR))
414  legal(PLAYER,manipulate(QF,QR,EF,ER,TF,TR)) :- true(control(PLAYER)) & true(cell(QF,QR,PLAYER,queen)) & true(queen_form(QF,QR,base)) & queen_los(QF,QR,EF,ER) & manipulable_target(PLAYER,EF,ER) & true(cell(EF,ER,OWNER,bishop)) & true(reactive_armed(EF,ER,TF,TR)) & enemy_at(OWNER,TF,TR) & ~true(invulnerable(TF,TR)) & ~tiny_endgame_forbids(manipulate(QF,QR,EF,ER,TF,TR)) & ~repetition_forbids(PLAYER,manipulate(QF,QR,EF,ER,TF,TR))
415  legal(PLAYER,manipulate(QF,QR,EF,ER,TF,TR)) :- true(control(PLAYER)) & true(cell(QF,QR,PLAYER,queen)) & true(queen_form(QF,QR,base)) & queen_los(QF,QR,EF,ER) & manipulable_target(PLAYER,EF,ER) & true(cell(EF,ER,OWNER,queen)) & true(queen_form(EF,ER,bishop)) & true(reactive_armed(EF,ER,TF,TR)) & enemy_at(OWNER,TF,TR) & ~true(invulnerable(TF,TR)) & ~tiny_endgame_forbids(manipulate(QF,QR,EF,ER,TF,TR)) & ~repetition_forbids(PLAYER,manipulate(QF,QR,EF,ER,TF,TR))
418  after(queen_royal(TF,TR),MOVER,move(queen,FF,FR,TF,TR)) :- true(queen_royal(FF,FR))
419  after(queen_royal(TF,TR),MOVER,manipulate(QF,QR,EF,ER,TF,TR)) :- true(queen_royal(EF,ER))
420  after(queen_royal(TF,TR),PLAYER,reactive_capture(BF,BR,TF,TR)) :- true(queen_royal(BF,BR))
421  after(queen_royal(TF,TR),MOVER,jump_capture(FF,FR,TF,TR,JF,JR)) :- true(queen_royal(FF,FR))
422  after(queen_royal(TF,TR),MOVER,manipulate_jump_capture(QF,QR,EF,ER,TF,TR,JF,JR)) :- true(queen_royal(EF,ER))
423  after(spatial_move_last_turn(TF,TR),MOVER,move(PIECE,FF,FR,TF,TR)) :- distinct(PIECE,boulder)
424  after(spatial_move_last_turn(TF,TR),MOVER,manipulate(QF,QR,EF,ER,TF,TR))
425  after(spatial_move_last_turn(TF,TR),MOVER,promote(FF,FR,TF,TR,FORM))
426  after(spatial_move_last_turn(TF,TR),MOVER,manipulate_promote(QF,QR,EF,ER,TF,TR,FORM))
427  after(spatial_move_last_turn(TF,TR),MOVER,jump_capture(FF,FR,TF,TR,JF,JR))
428  after(spatial_move_last_turn(TF,TR),PLAYER,reactive_capture(BF,BR,TF,TR))
429  after(spatial_move_last_turn(TF,TR),MOVER,manipulate_jump_capture(QF,QR,EF,ER,TF,TR,JF,JR))
430  after(manipulation_freeze(TF,TR),MOVER,manipulate(QF,QR,EF,ER,TF,TR))
431  after(manipulation_freeze(TF,TR),MOVER,manipulate_promote(QF,QR,EF,ER,TF,TR,FORM))
432  after(manipulation_freeze(TF,TR),MOVER,manipulate_jump_capture(QF,QR,EF,ER,TF,TR,JF,JR))
451  legal(PLAYER,manipulate_promote(QF,QR,EF,ER,EF,TR,FORM)) :- true(control(PLAYER)) & true(cell(QF,QR,PLAYER,queen)) & true(queen_form(QF,QR,base)) & queen_los(QF,QR,EF,ER) & manipulable_target(PLAYER,EF,ER) & true(cell(EF,ER,OWNER,pawn)) & pawn_forward(OWNER,ER,TR) & last_rank(OWNER,TR) & ~occupied(EF,TR) & promo_form_available(OWNER,FORM) & ~repetition_forbids(PLAYER,manipulate_promote(QF,QR,EF,ER,EF,TR,FORM))
452  legal(PLAYER,manipulate_promote(QF,QR,EF,ER,EF,TR,FORM)) :- true(control(PLAYER)) & true(cell(QF,QR,PLAYER,queen)) & true(queen_form(QF,QR,base)) & queen_los(QF,QR,EF,ER) & manipulable_target(PLAYER,EF,ER) & true(cell(EF,ER,OWNER,pawn)) & pawn_forward(OWNER,ER,TR) & last_rank(OWNER,TR) & enemy_at(OWNER,EF,TR) & ~true(invulnerable(EF,TR)) & promo_form_available(OWNER,FORM) & ~repetition_forbids(PLAYER,manipulate_promote(QF,QR,EF,ER,EF,TR,FORM))
453  legal(PLAYER,manipulate_promote(QF,QR,EF,ER,TF,TR,FORM)) :- true(control(PLAYER)) & true(cell(QF,QR,PLAYER,queen)) & true(queen_form(QF,QR,base)) & queen_los(QF,QR,EF,ER) & manipulable_target(PLAYER,EF,ER) & true(cell(EF,ER,OWNER,pawn)) & pawn_forward(OWNER,ER,TR) & last_rank(OWNER,TR) & file_adj(EF,TF) & enemy_at(OWNER,TF,TR) & ~true(invulnerable(TF,TR)) & promo_form_available(OWNER,FORM) & ~center_crossing_blocked(EF,ER,TF,TR) & ~repetition_forbids(PLAYER,manipulate_promote(QF,QR,EF,ER,TF,TR,FORM))
484  legal(PLAYER,jump_capture(FF,FR,TF,TR,JF,JR)) :- true(control(PLAYER)) & true(cell(FF,FR,PLAYER,knight)) & knight_step(FF,FR,TF,TR) & empty(TF,TR) & knight_jumped_square(FF,FR,TF,TR,JF,JR) & enemy_at(PLAYER,JF,JR) & true(spatial_move_last_turn(JF,JR)) & ~true(invulnerable(JF,JR)) & ~true(manipulation_freeze(FF,FR)) & ~repetition_forbids(PLAYER,jump_capture(FF,FR,TF,TR,JF,JR))
485  legal(PLAYER,jump_capture(FF,FR,TF,TR,JF,JR)) :- true(control(PLAYER)) & true(cell(FF,FR,PLAYER,queen)) & true(queen_form(FF,FR,knight)) & knight_step(FF,FR,TF,TR) & empty(TF,TR) & knight_jumped_square(FF,FR,TF,TR,JF,JR) & enemy_at(PLAYER,JF,JR) & true(spatial_move_last_turn(JF,JR)) & ~true(invulnerable(JF,JR)) & ~true(manipulation_freeze(FF,FR)) & ~repetition_forbids(PLAYER,jump_capture(FF,FR,TF,TR,JF,JR))
488  after(invulnerable(TF,TR),MOVER,move(queen,FF,FR,TF,TR)) :- true(queen_form(FF,FR,knight)) & empty(TF,TR) & knight_jumped_square(FF,FR,TF,TR,JF,JR) & jumped_is_friend_or_boulder(MOVER,JF,JR) & adjacent_enemy_other_than_jumped(MOVER,TF,TR,JF,JR)
489  after(invulnerable(TF,TR),MOVER,move(queen,FF,FR,TF,TR)) :- true(queen_form(FF,FR,knight)) & empty(TF,TR) & knight_jumped_square(FF,FR,TF,TR,JF,JR) & jumped_is_enemy(MOVER,JF,JR) & adjacent_friendly_or_boulder_other_than_jumped(MOVER,TF,TR,JF,JR)
501  after(reactive_armed(BF,BR,TF,TR),MOVER,manipulate(QF,QR,EF,ER,TF,TR)) :- true(cell(BF,BR,MOVER,bishop)) & bishop_diag_los(BF,BR,EF,ER) & ~turn_captures_at(BF,BR,MOVER,manipulate(QF,QR,EF,ER,TF,TR))
502  after(reactive_armed(BF,BR,TF,TR),MOVER,jump_capture(FF,FR,TF,TR,JF,JR)) :- opponent(MOVER,ENEMY) & true(cell(BF,BR,ENEMY,bishop)) & bishop_diag_los(BF,BR,FF,FR) & ~turn_captures_at(BF,BR,MOVER,jump_capture(FF,FR,TF,TR,JF,JR))
503  after(reactive_armed(BF,BR,TF,TR),MOVER,reactive_capture(OF,OR,TF,TR)) :- opponent(MOVER,ENEMY) & true(cell(BF,BR,ENEMY,bishop)) & bishop_diag_los(BF,BR,OF,OR) & ~turn_captures_at(BF,BR,MOVER,reactive_capture(OF,OR,TF,TR))
504  after(reactive_armed(BF,BR,TF,TR),MOVER,move(PIECE,FF,FR,TF,TR)) :- distinct(PIECE,boulder) & opponent(MOVER,ENEMY) & queen_as_bishop_at(BF,BR,ENEMY) & bishop_diag_los(BF,BR,FF,FR) & ~turn_captures_at(BF,BR,MOVER,move(PIECE,FF,FR,TF,TR))
505  after(reactive_armed(BF,BR,TF,TR),MOVER,manipulate(QF,QR,EF,ER,TF,TR)) :- queen_as_bishop_at(BF,BR,MOVER) & bishop_diag_los(BF,BR,EF,ER) & ~turn_captures_at(BF,BR,MOVER,manipulate(QF,QR,EF,ER,TF,TR))
506  after(reactive_armed(BF,BR,TF,TR),MOVER,jump_capture(FF,FR,TF,TR,JF,JR)) :- opponent(MOVER,ENEMY) & queen_as_bishop_at(BF,BR,ENEMY) & bishop_diag_los(BF,BR,FF,FR) & ~turn_captures_at(BF,BR,MOVER,jump_capture(FF,FR,TF,TR,JF,JR))
507  after(reactive_armed(BF,BR,TF,TR),MOVER,reactive_capture(OF,OR,TF,TR)) :- opponent(MOVER,ENEMY) & queen_as_bishop_at(BF,BR,ENEMY) & bishop_diag_los(BF,BR,OF,OR) & ~turn_captures_at(BF,BR,MOVER,reactive_capture(OF,OR,TF,TR))
508  after(reactive_armed(BF,BR,TF,TR),MOVER,promote(FF,FR,TF,TR,FORM)) :- opponent(MOVER,ENEMY) & true(cell(BF,BR,ENEMY,bishop)) & bishop_diag_los(BF,BR,FF,FR) & ~turn_captures_at(BF,BR,MOVER,promote(FF,FR,TF,TR,FORM))
509  after(reactive_armed(BF,BR,TF,TR),MOVER,promote(FF,FR,TF,TR,FORM)) :- opponent(MOVER,ENEMY) & queen_as_bishop_at(BF,BR,ENEMY) & bishop_diag_los(BF,BR,FF,FR) & ~turn_captures_at(BF,BR,MOVER,promote(FF,FR,TF,TR,FORM))
510  after(reactive_armed(BF,BR,TF,TR),MOVER,manipulate_promote(QF,QR,EF,ER,TF,TR,FORM)) :- true(cell(BF,BR,MOVER,bishop)) & bishop_diag_los(BF,BR,EF,ER) & ~turn_captures_at(BF,BR,MOVER,manipulate_promote(QF,QR,EF,ER,TF,TR,FORM))
511  after(reactive_armed(BF,BR,TF,TR),MOVER,manipulate_promote(QF,QR,EF,ER,TF,TR,FORM)) :- queen_as_bishop_at(BF,BR,MOVER) & bishop_diag_los(BF,BR,EF,ER) & ~turn_captures_at(BF,BR,MOVER,manipulate_promote(QF,QR,EF,ER,TF,TR,FORM))
512  after(reactive_armed(BF,BR,TF,TR),MOVER,manipulate_jump_capture(QF,QR,EF,ER,TF,TR,JF,JR)) :- true(cell(BF,BR,MOVER,bishop)) & bishop_diag_los(BF,BR,EF,ER) & ~turn_captures_at(BF,BR,MOVER,manipulate_jump_capture(QF,QR,EF,ER,TF,TR,JF,JR))
513  after(reactive_armed(BF,BR,TF,TR),MOVER,manipulate_jump_capture(QF,QR,EF,ER,TF,TR,JF,JR)) :- queen_as_bishop_at(BF,BR,MOVER) & bishop_diag_los(BF,BR,EF,ER) & ~turn_captures_at(BF,BR,MOVER,manipulate_jump_capture(QF,QR,EF,ER,TF,TR,JF,JR))
521  legal(PLAYER,reactive_capture(BF,BR,TF,TR)) :- true(control(PLAYER)) & true(cell(BF,BR,PLAYER,bishop)) & true(reactive_armed(BF,BR,TF,TR)) & true(cell(TF,TR,ENEMY,PIECE)) & opponent(PLAYER,ENEMY) & ~true(invulnerable(TF,TR)) & ~true(manipulation_freeze(BF,BR)) & ~repetition_forbids(PLAYER,reactive_capture(BF,BR,TF,TR))
522  legal(PLAYER,reactive_capture(BF,BR,TF,TR)) :- true(control(PLAYER)) & queen_as_bishop_at(BF,BR,PLAYER) & true(reactive_armed(BF,BR,TF,TR)) & true(cell(TF,TR,ENEMY,PIECE)) & opponent(PLAYER,ENEMY) & ~true(invulnerable(TF,TR)) & ~true(manipulation_freeze(BF,BR)) & ~repetition_forbids(PLAYER,reactive_capture(BF,BR,TF,TR))
524  legal(PLAYER,manipulate_jump_capture(QF,QR,EF,ER,TF,TR,JF,JR)) :- true(control(PLAYER)) & true(cell(QF,QR,PLAYER,queen)) & true(queen_form(QF,QR,base)) & queen_los(QF,QR,EF,ER) & manipulable_target(PLAYER,EF,ER) & true(cell(EF,ER,OWNER,knight)) & knight_step(EF,ER,TF,TR) & empty(TF,TR) & knight_jumped_square(EF,ER,TF,TR,JF,JR) & enemy_at(OWNER,JF,JR) & true(spatial_move_last_turn(JF,JR)) & ~true(invulnerable(JF,JR)) & ~repetition_forbids(PLAYER,manipulate_jump_capture(QF,QR,EF,ER,TF,TR,JF,JR))
525  legal(PLAYER,manipulate_jump_capture(QF,QR,EF,ER,TF,TR,JF,JR)) :- true(control(PLAYER)) & true(cell(QF,QR,PLAYER,queen)) & true(queen_form(QF,QR,base)) & queen_los(QF,QR,EF,ER) & manipulable_target(PLAYER,EF,ER) & true(cell(EF,ER,OWNER,queen)) & true(queen_form(EF,ER,knight)) & knight_step(EF,ER,TF,TR) & empty(TF,TR) & knight_jumped_square(EF,ER,TF,TR,JF,JR) & enemy_at(OWNER,JF,JR) & true(spatial_move_last_turn(JF,JR)) & ~true(invulnerable(JF,JR)) & ~repetition_forbids(PLAYER,manipulate_jump_capture(QF,QR,EF,ER,TF,TR,JF,JR))
772  next(F) :- true(control(TURN_ROLE)) & does(TURN_ROLE,TURN_MOVE) & after(F,TURN_ROLE,TURN_MOVE)
```

## Only in A

- A1: statements 63, 166, 283, 287, 288, 289, 303, 304, 305, 306
- A2: statements 73, 74, 75, 76, 94, 95, 98, 99, 100, 101, 332, 333, 348
- A3: statements 77, 78, 79, 80, 81, 83, 84, 85, 86, 87, 88, 334, 335, 423, 488, 489, 504, 772
- A4: statements 82, 336, 400, 401, 402, 403, 404, 405, 406, 407, 408, 409, 410, 411, 412, 413, 414, 415, 501, 505
- A5: statements 89, 170, 171, 172, 508, 509
- A6: statements 90, 104, 109, 125, 130
- A7: statements 91, 92, 105, 106, 110, 111, 126, 127, 131, 132
- A8: statements 93, 107, 112, 128, 133
- A9: statements 96, 97
- A10: statements 102, 175, 392, 393, 394, 395, 396, 397
- A11: statements 103, 129
- A12: statements 108, 451, 452, 453, 510, 511
- A13: statements 113, 115, 116, 117, 118, 119, 120, 121, 122, 484, 485, 502, 506
- A14: statements 114, 124
- A15: statements 123, 503, 507, 521, 522
- A16: statements 173, 181
- A17: statements 174, 182
- A18: statements 177, 178, 179, 180, 183
- A19: statements 337, 338, 339, 340, 341, 342
- A20: statements 418, 419, 420, 421, 422
- A21: statements 424, 425, 426, 427, 428, 429
- A22: statements 430, 431, 432
- A23: statements 512, 513, 524, 525

## Only in B

- B1: statements 63, 166, 177, 283, 287, 288, 289, 303, 304, 305, 306, 418
- B2: statements 73, 74, 75, 76, 94, 95, 96, 97, 98, 99, 100, 101, 332, 333, 348
- B3: statements 77, 78, 79, 80, 81, 83, 84, 85, 86, 87, 88, 334, 335, 423, 488, 489, 504
- B4: statements 82, 103, 104, 105, 106, 107, 178, 336, 400, 401, 402, 403, 404, 405, 406, 407, 408, 409, 410, 411, 412, 413, 414, 415, 419, 424, 430, 501, 505
- B5: statements 89, 90, 91, 92, 93, 170, 171, 172, 173, 174, 338, 425, 508, 509
- B6: statements 102, 175, 337, 392, 393, 394, 395, 396, 397
- B7: statements 108, 109, 110, 111, 112, 181, 182, 339, 426, 431, 451, 452, 453, 510, 511
- B8: statements 113, 114, 115, 116, 117, 118, 119, 120, 121, 122, 180, 340, 421, 427, 484, 485, 502, 506, 772
- B9: statements 123, 124, 125, 126, 127, 128, 179, 341, 420, 428, 503, 507, 521, 522
- B10: statements 129, 130, 131, 132, 133, 183, 342, 422, 429, 432, 512, 513, 524, 525
