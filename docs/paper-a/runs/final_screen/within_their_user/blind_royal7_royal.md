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

A chess variant with extra rules: a boulder either player may move, a queen that can take other forms and move enemy pieces, knights that capture by jumping and can become invulnerable, bishops that teleport and capture pieces that move into their reach, a rule against repeating positions, and a "tiny endgame" rule that ends games with few pieces left. The 50 groups A and B share are left out; 240 of the 776 statements are in groups that differ, and only those are listed.

## The statements

```
 35  opponent(black,white)
 36  opponent(white,black)
 37  file_adj(a,b)
 38  file_adj(b,c)
 39  file_adj(c,d)
 40  file_adj(d,e)
 41  file_adj(e,f)
 42  file_adj(f,g)
 43  file_adj(g,h)
 44  file_adj(X,Y) :- file_adj(Y,X)
 58  occupied(F,R) :- true(cell(F,R,C,P))
 59  enemy_at(MOVER,F,R) :- true(cell(F,R,OTHER,P)) & opponent(MOVER,OTHER)
 71  legal(PLAYER,move(bishop,FF,FR,TF,TR)) :- true(control(PLAYER)) & true(cell(FF,FR,PLAYER,bishop)) & file(TF) & rank(TR) & distinct(FF,TF) & empty(TF,TR) & ~enemy_can_reach(PLAYER,FF,FR,TF,TR) & ~true(manipulation_freeze(FF,FR)) & ~tiny_endgame_forbids(move(bishop,FF,FR,TF,TR)) & ~repetition_forbids(PLAYER,move(bishop,FF,FR,TF,TR))
 72  legal(PLAYER,move(bishop,FF,FR,TF,TR)) :- true(control(PLAYER)) & true(cell(FF,FR,PLAYER,bishop)) & file(TF) & rank(TR) & distinct(FR,TR) & empty(TF,TR) & ~enemy_can_reach(PLAYER,FF,FR,TF,TR) & ~true(manipulation_freeze(FF,FR)) & ~tiny_endgame_forbids(move(bishop,FF,FR,TF,TR)) & ~repetition_forbids(PLAYER,move(bishop,FF,FR,TF,TR))
 82  legal(PLAYER,noop) :- true(control(OTHER)) & opponent(OTHER,PLAYER)
134  after(control(NEXT),TURN_ROLE,TURN_MOVE) :- true(control(MOVER)) & opponent(MOVER,NEXT)
135  alive(PLAYER,PIECE) :- true(cell(F,R,PLAYER,PIECE))
136  alive(PLAYER,king) :- true(cell(F,R,PLAYER,king))
137  dead(PLAYER,PIECE) :- ~alive(PLAYER,PIECE)
138  dead(PLAYER,king) :- ~alive(PLAYER,king)
139  lost(PLAYER) :- dead(PLAYER,king) & dead(PLAYER,queen)
140  lost(PLAYER) :- dead(PLAYER,king) & royal_queen_dead(PLAYER)
141  lost(PLAYER) :- true(control(PLAYER)) & ~has_any_legal_turn(PLAYER)
142  terminal :- lost(black)
143  terminal :- lost(white)
144  goal(black,0) :- lost(black)
145  goal(black,100) :- lost(white)
146  goal(white,0) :- lost(white)
147  goal(white,100) :- lost(black)
176  after(queen_form(F,R,FORM),TURN_ROLE,TURN_MOVE) :- true(queen_form(F,R,FORM)) & true(cell(F,R,C,queen)) & ~queen_was_transformed_at(F,R,TURN_ROLE,TURN_MOVE) & ~square_touched(F,R,TURN_ROLE,TURN_MOVE)
177  after(queen_form(TF,TR,FORM),MOVER,move(queen,FF,FR,TF,TR)) :- true(queen_form(FF,FR,FORM))
178  after(queen_form(TF,TR,FORM),MOVER,manipulate(QF,QR,EF,ER,TF,TR)) :- true(queen_form(EF,ER,FORM))
179  after(queen_form(TF,TR,FORM),PLAYER,reactive_capture(BF,BR,TF,TR)) :- true(queen_form(BF,BR,FORM))
180  after(queen_form(TF,TR,FORM),MOVER,jump_capture(FF,FR,TF,TR,JF,JR)) :- true(queen_form(FF,FR,FORM))
183  after(queen_form(TF,TR,FORM),MOVER,manipulate_jump_capture(QF,QR,EF,ER,TF,TR,JF,JR)) :- true(queen_form(EF,ER,FORM))
236  file_delta_2(a,c)
237  file_delta_2(b,d)
238  file_delta_2(c,a)
239  file_delta_2(c,e)
240  file_delta_2(d,b)
241  file_delta_2(d,f)
242  file_delta_2(e,c)
243  file_delta_2(e,g)
244  file_delta_2(f,d)
245  file_delta_2(f,h)
246  file_delta_2(g,e)
247  file_delta_2(h,f)
262  rank_delta_2(1,3)
263  rank_delta_2(2,4)
264  rank_delta_2(3,1)
265  rank_delta_2(3,5)
266  rank_delta_2(4,2)
267  rank_delta_2(4,6)
268  rank_delta_2(5,3)
269  rank_delta_2(5,7)
270  rank_delta_2(6,4)
271  rank_delta_2(6,8)
272  rank_delta_2(7,5)
273  rank_delta_2(8,6)
274  knight_step(FF,FR,TF,FR) :- file_delta_2(FF,TF)
275  knight_step(FF,FR,FF,TR) :- rank_delta_2(FR,TR)
276  knight_step(FF,FR,TF,TR) :- file_delta_2(FF,TF) & rank_delta_2(FR,TR)
277  knight_step(FF,FR,TF,TR) :- file_delta_2(FF,TF) & rank_delta_1(FR,TR)
278  knight_step(FF,FR,TF,TR) :- file_delta_1(FF,TF) & rank_delta_2(FR,TR)
290  jump_capturable_by_knight(ATK,TF,TR) :- true(cell(NF,NR,ATK,knight)) & knight_step(NF,NR,LF,LR) & empty(LF,LR) & knight_jumped_square(NF,NR,LF,LR,TF,TR)
291  jump_capturable_by_knight(ATK,TF,TR) :- true(cell(NF,NR,ATK,queen)) & true(queen_form(NF,NR,knight)) & knight_step(NF,NR,LF,LR) & empty(LF,LR) & knight_jumped_square(NF,NR,LF,LR,TF,TR)
292  can_move_to_only(ATK,pawn,FF,FR,TF,FR) :- file_adj(FF,TF)
293  bishop_like(F,R) :- true(cell(F,R,C,bishop))
294  bishop_like(F,R) :- true(queen_form(F,R,bishop))
295  occupied_except(F,R,XF,XR) :- true(cell(F,R,C,P)) & distinct(F,XF)
296  occupied_except(F,R,XF,XR) :- true(cell(F,R,C,P)) & distinct(R,XR)
310  jump_capturable_by_knight_except(ATK,TF,TR,XF,XR) :- true(cell(NF,NR,ATK,knight)) & knight_step(NF,NR,LF,LR) & empty_except(LF,LR,XF,XR) & knight_jumped_square(NF,NR,LF,LR,TF,TR)
311  jump_capturable_by_knight_except(ATK,TF,TR,XF,XR) :- true(cell(NF,NR,ATK,queen)) & true(queen_form(NF,NR,knight)) & knight_step(NF,NR,LF,LR) & empty_except(LF,LR,XF,XR) & knight_jumped_square(NF,NR,LF,LR,TF,TR)
312  enemy_can_reach(MOVER,XF,XR,TF,TR) :- opponent(MOVER,ATK) & true(cell(EF,ER,ATK,PIECE)) & ~bishop_like(EF,ER) & can_capture_to_except(ATK,PIECE,EF,ER,TF,TR,XF,XR)
313  enemy_can_reach(MOVER,XF,XR,TF,TR) :- opponent(MOVER,ATK) & true(cell(EF,ER,ATK,PIECE)) & ~bishop_like(EF,ER) & can_move_to_only(ATK,PIECE,EF,ER,TF,TR)
314  enemy_can_reach(MOVER,XF,XR,TF,TR) :- opponent(MOVER,ATK) & jump_capturable_by_knight_except(ATK,TF,TR,XF,XR)
315  file(h)
316  file(F) :- file_adj(F,OTHER)
354  after(turn_number(NEXT),TURN_ROLE,TURN_MOVE) :- true(turn_number(N)) & succ(N,NEXT)
355  succ(1,2)
356  succ(2,3)
357  succ(3,4)
358  succ(4,5)
359  succ(5,6)
360  succ(6,7)
361  succ(7,8)
362  succ(8,9)
363  succ(9,10)
398  manipulable_target(QMOVER,EF,ER) :- true(cell(EF,ER,OWNER,PIECE)) & opponent(QMOVER,OWNER) & distinct(PIECE,king) & distinct(PIECE,boulder) & ~target_is_base_queen(EF,ER) & ~true(spatial_move_last_turn(EF,ER))
399  target_is_base_queen(F,R) :- true(cell(F,R,C,queen)) & true(queen_form(F,R,base))
416  queen_was_transformed_at(F,R,MOVER,transform(F,R,NEW_FORM))
417  after(queen_royal(F,R),TURN_ROLE,TURN_MOVE) :- true(queen_royal(F,R)) & true(cell(F,R,C,queen)) & ~square_touched(F,R,TURN_ROLE,TURN_MOVE)
418  after(queen_royal(TF,TR),MOVER,move(queen,FF,FR,TF,TR)) :- true(queen_royal(FF,FR))
419  after(queen_royal(TF,TR),MOVER,manipulate(QF,QR,EF,ER,TF,TR)) :- true(queen_royal(EF,ER))
420  after(queen_royal(TF,TR),PLAYER,reactive_capture(BF,BR,TF,TR)) :- true(queen_royal(BF,BR))
421  after(queen_royal(TF,TR),MOVER,jump_capture(FF,FR,TF,TR,JF,JR)) :- true(queen_royal(FF,FR))
422  after(queen_royal(TF,TR),MOVER,manipulate_jump_capture(QF,QR,EF,ER,TF,TR,JF,JR)) :- true(queen_royal(EF,ER))
424  after(spatial_move_last_turn(TF,TR),MOVER,manipulate(QF,QR,EF,ER,TF,TR))
425  after(spatial_move_last_turn(TF,TR),MOVER,promote(FF,FR,TF,TR,FORM))
426  after(spatial_move_last_turn(TF,TR),MOVER,manipulate_promote(QF,QR,EF,ER,TF,TR,FORM))
427  after(spatial_move_last_turn(TF,TR),MOVER,jump_capture(FF,FR,TF,TR,JF,JR))
428  after(spatial_move_last_turn(TF,TR),PLAYER,reactive_capture(BF,BR,TF,TR))
429  after(spatial_move_last_turn(TF,TR),MOVER,manipulate_jump_capture(QF,QR,EF,ER,TF,TR,JF,JR))
433  royal_queen_alive(PLAYER) :- true(cell(F,R,PLAYER,queen)) & true(queen_royal(F,R))
434  royal_queen_dead(PLAYER) :- ~royal_queen_alive(PLAYER)
435  square_touched(F,R,M,move(P,F,R,TF,TR))
436  square_touched(F,R,M,move(P,FF,FR,F,R))
437  square_touched(F,R,M,manipulate(QF,QR,F,R,TF,TR))
438  square_touched(F,R,M,manipulate(QF,QR,EF,ER,F,R))
439  square_touched(F,R,M,jump_capture(F,R,TF,TR,JF,JR))
440  square_touched(F,R,M,jump_capture(FF,FR,F,R,JF,JR))
441  square_touched(F,R,M,jump_capture(FF,FR,TF,TR,F,R))
442  square_touched(F,R,M,reactive_capture(F,R,TF,TR))
443  square_touched(F,R,M,reactive_capture(BF,BR,F,R))
444  square_touched(F,R,M,promote(F,R,TF,TR,FORM))
445  square_touched(F,R,M,promote(FF,FR,F,R,FORM))
446  square_touched(F,R,M,manipulate_promote(QF,QR,F,R,TF,TR,FORM))
447  square_touched(F,R,M,manipulate_promote(QF,QR,EF,ER,F,R,FORM))
448  square_touched(F,R,M,manipulate_jump_capture(QF,QR,F,R,TF,TR,JF,JR))
449  square_touched(F,R,M,manipulate_jump_capture(QF,QR,EF,ER,F,R,JF,JR))
450  square_touched(F,R,M,manipulate_jump_capture(QF,QR,EF,ER,TF,TR,F,R))
454  has_any_legal_turn(PLAYER) :- legal(PLAYER,MOVE) & distinct(MOVE,noop)
455  knight_jumped_square(FF,FR,TF,FR,JF,FR) :- file_delta_2(FF,TF) & between_file(FF,TF,JF)
456  knight_jumped_square(FF,FR,FF,TR,FF,JR) :- rank_delta_2(FR,TR) & between_rank(FR,TR,JR)
457  knight_jumped_square(FF,FR,TF,TR,JF,JR) :- file_delta_2(FF,TF) & rank_delta_2(FR,TR) & between_file(FF,TF,JF) & between_rank(FR,TR,JR)
458  knight_jumped_square(FF,FR,TF,TR,JF,FR) :- file_delta_2(FF,TF) & rank_delta_1(FR,TR) & between_file(FF,TF,JF)
459  knight_jumped_square(FF,FR,TF,TR,FF,JR) :- file_delta_1(FF,TF) & rank_delta_2(FR,TR) & between_rank(FR,TR,JR)
460  between_file(a,c,b)
461  between_file(b,d,c)
462  between_file(c,a,b)
463  between_file(c,e,d)
464  between_file(d,b,c)
465  between_file(d,f,e)
466  between_file(e,c,d)
467  between_file(e,g,f)
468  between_file(f,d,e)
469  between_file(f,h,g)
470  between_file(g,e,f)
471  between_file(h,f,g)
492  jumped_is_enemy(MOVER,JF,JR) :- true(cell(JF,JR,OTHER,PIECE)) & opponent(MOVER,OTHER)
514  turn_captures_at(F,R,M,move(P,FF,FR,F,R)) :- occupied(F,R)
515  turn_captures_at(F,R,M,manipulate(QF,QR,EF,ER,F,R)) :- occupied(F,R)
516  turn_captures_at(F,R,M,promote(FF,FR,F,R,FORM)) :- occupied(F,R)
517  turn_captures_at(F,R,M,manipulate_promote(QF,QR,EF,ER,F,R,FORM)) :- occupied(F,R)
518  turn_captures_at(F,R,M,reactive_capture(BF,BR,F,R))
519  turn_captures_at(F,R,M,jump_capture(FF,FR,TF,TR,F,R))
520  turn_captures_at(F,R,M,manipulate_jump_capture(QF,QR,EF,ER,TF,TR,F,R))
523  queen_as_bishop_at(F,R,OWNER) :- true(cell(F,R,OWNER,queen)) & true(queen_form(F,R,bishop))
558  id_file(a)
559  id_file(b)
560  id_file(c)
561  id_file(d)
562  id_file(e)
563  id_file(f)
564  id_file(g)
565  id_file(h)
566  id_rank(1)
567  id_rank(2)
568  id_rank(3)
569  id_rank(4)
570  id_rank(5)
571  id_rank(6)
572  id_rank(7)
573  id_rank(8)
580  state_id(S,id(R1,R2,R3,R4,R5,R6,R7,R8,MOVER,CENTRE)) :- rank_in(S,1,R1) & rank_in(S,2,R2) & rank_in(S,3,R3) & rank_in(S,4,R4) & rank_in(S,5,R5) & rank_in(S,6,R6) & rank_in(S,7,R7) & rank_in(S,8,R8) & holds(S,control(MOVER)) & intersection_in(S,CENTRE)
581  irreversible(MOVE) :- capture_turn(MOVE)
582  irreversible(move(pawn,FF,FR,TF,TR)) :- distinct(FR,TR)
583  irreversible(manipulate(QF,QR,EF,ER,TF,TR)) :- true(cell(EF,ER,OWNER,pawn)) & distinct(ER,TR)
584  irreversible(promote(FF,FR,TF,TR,FORM))
585  irreversible(manipulate_promote(QF,QR,EF,ER,TF,TR,FORM))
586  irreversible(move(boulder,intersection,TF,TR))
587  seen_before(ID) :- true(state_repetition_count(ID,N))
588  current_state_id(ID) :- state_id(now,ID)
589  next(state_repetition_count(ID,N2)) :- true(control(PLAYER)) & does(PLAYER,MOVE) & ~irreversible(MOVE) & current_state_id(ID) & true(state_repetition_count(ID,N)) & succ(N,N2)
590  next(state_repetition_count(ID,1)) :- true(control(PLAYER)) & does(PLAYER,MOVE) & ~irreversible(MOVE) & current_state_id(ID) & ~seen_before(ID)
591  next(state_repetition_count(ID,N)) :- true(control(PLAYER)) & does(PLAYER,MOVE) & ~irreversible(MOVE) & true(state_repetition_count(ID,N)) & ~current_state_id(ID)
592  repetition_limit_reached(ID) :- true(state_repetition_count(ID,2))
593  some_state_at_limit :- true(state_repetition_count(ID,2))
594  repetition_forbids(PLAYER,MOVE) :- some_state_at_limit & ~irreversible(MOVE) & state_id(after_turn(PLAYER,MOVE),ID) & repetition_limit_reached(ID)
595  pawn_in(S) :- holds(S,cell(F,R,C,pawn))
596  id_first_square(a,1)
675  tiny_inc(7,7)
676  tiny_inc(A,B) :- tiny_succ(A,B)
677  tiny_other_piece(bishop)
678  tiny_other_piece(knight)
679  tiny_other_piece(rook)
680  tiny_square(S,F,R,1,0,0,0) :- holds(S,cell(F,R,white,queen))
681  tiny_square(S,F,R,0,1,0,0) :- holds(S,cell(F,R,black,queen))
682  tiny_square(S,F,R,0,0,1,0) :- holds(S,cell(F,R,white,P)) & tiny_other_piece(P)
683  tiny_square(S,F,R,0,0,0,1) :- holds(S,cell(F,R,black,P)) & tiny_other_piece(P)
684  tiny_square(S,F,R,0,0,0,0) :- id_file(F) & id_rank(R) & ~tiny_counted(S,F,R)
685  tiny_counted(S,F,R) :- holds(S,cell(F,R,C,queen)) & distinct(C,none)
686  tiny_counted(S,F,R) :- holds(S,cell(F,R,C,P)) & tiny_other_piece(P)
687  tiny_add(N,0,N) :- tiny_num(N)
688  tiny_add(N,1,M) :- tiny_inc(N,M)
689  tiny_fold(S,F,R,QW,QB,NW,NB) :- id_first_square(F,R) & tiny_square(S,F,R,QW,QB,NW,NB)
690  tiny_fold(S,F2,R2,QW2,QB2,NW2,NB2) :- id_next_square(F,R,F2,R2) & tiny_fold(S,F,R,QW,QB,NW,NB) & tiny_square(S,F2,R2,A,B,C,D) & tiny_add(QW,A,QW2) & tiny_add(QB,B,QB2) & tiny_add(NW,C,NW2) & tiny_add(NB,D,NB2)
691  tiny_counts_in(S,QW,QB,NW,NB) :- tiny_fold(S,h,8,QW,QB,NW,NB)
692  tiny_plus(A,0,A) :- tiny_num(A)
693  tiny_plus(A,B,C) :- tiny_succ(B0,B) & tiny_plus(A,B0,C0) & tiny_inc(C0,C)
694  tiny_minus(A,0,A) :- tiny_num(A)
695  tiny_minus(A,B,D) :- tiny_succ(A0,A) & tiny_succ(B0,B) & tiny_minus(A0,B0,D)
696  tiny_leq(A,B) :- tiny_minus(B,A,D)
697  tiny_few(QW,QB,NW,NB) :- tiny_plus(QW,QB,Q) & tiny_plus(NW,NB,N) & tiny_plus(Q,N,T) & tiny_leq(T,6)
698  tiny_balanced(QW,QB,N,N) :- tiny_minus(QW,QB,0)
699  tiny_balanced(QW,QB,NW,NB) :- tiny_minus(QW,QB,RR) & tiny_succ(R0,RR) & tiny_minus(NB,NW,DIFF) & tiny_leq(RR,DIFF) & tiny_plus(RR,RR,R2) & tiny_leq(DIFF,R2)
700  tiny_balanced(QW,QB,NW,NB) :- tiny_minus(QB,QW,RR) & tiny_succ(R0,RR) & tiny_minus(NW,NB,DIFF) & tiny_leq(RR,DIFF) & tiny_plus(RR,RR,R2) & tiny_leq(DIFF,R2)
701  tiny_position_in(S) :- ~pawn_in(S) & tiny_counts_in(S,QW,QB,NW,NB) & tiny_few(QW,QB,NW,NB) & tiny_balanced(QW,QB,NW,NB)
702  tiny_endgame_position(PLAYER,MOVE) :- true(control(PLAYER)) & tiny_position_in(after_turn(PLAYER,MOVE))
703  turn_made(MOVE,PLAYER,MOVE) :- true(control(PLAYER))
704  tiny_endgame_active_after(TURN_ROLE,TURN_MOVE) :- tiny_endgame_position(TURN_ROLE,TURN_MOVE) & ~true(tiny_endgame_active)
705  tiny_endgame_active_after(TURN_ROLE,TURN_MOVE) :- true(tiny_endgame_active) & not_a_capture_turn(TURN_ROLE,TURN_MOVE)
706  tiny_endgame_active_after(TURN_ROLE,TURN_MOVE) :- true(tiny_endgame_active) & a_capture_turn(TURN_ROLE,TURN_MOVE) & tiny_endgame_position(TURN_ROLE,TURN_MOVE)
707  was_active_last_turn :- true(tiny_endgame_active)
724  distance_less(A,B) :- distance_succ(A,B)
725  distance_less(A,C) :- distance_succ(A,B) & distance_less(B,C)
750  royal_pair_after(MOVE,D) :- royal_after(MOVE,white,WF,WR) & royal_after(MOVE,black,BF,BR) & manhattan(WF,WR,BF,BR,D)
751  resulting_royal_distance(MOVE,D) :- royal_pair_after(MOVE,D) & ~closer_royal_pair_after(MOVE,D)
752  closer_royal_pair_after(MOVE,D) :- royal_pair_after(MOVE,E) & distance_less(E,D)
753  capture_turn(move(P,FF,FR,TF,TR)) :- occupied(TF,TR)
754  capture_turn(manipulate(QF,QR,EF,ER,TF,TR)) :- occupied(TF,TR)
755  capture_turn(jump_capture(FF,FR,TF,TR,JF,JR))
756  capture_turn(reactive_capture(BF,BR,TF,TR))
757  capture_turn(manipulate_jump_capture(QF,QR,EF,ER,TF,TR,JF,JR))
758  capture_turn(promote(FF,FR,TF,TR,FORM)) :- occupied(TF,TR)
759  capture_turn(manipulate_promote(QF,QR,EF,ER,TF,TR,FORM)) :- occupied(TF,TR)
760  a_capture_turn(TURN_ROLE,TURN_MOVE) :- turn_made(MOVE,TURN_ROLE,TURN_MOVE) & capture_turn(MOVE)
761  not_a_capture_turn(TURN_ROLE,TURN_MOVE) :- ~a_capture_turn(TURN_ROLE,TURN_MOVE)
762  tiny_endgame_forbids(MOVE) :- true(tiny_endgame_active) & resulting_royal_distance(MOVE,D) & tiny_endgame_limit_exceeded(D) & ~capture_turn(MOVE)
763  tiny_endgame_limit_exceeded(D) :- true(distance_count(D,3))
764  resulting_distance_of_turn(D,TURN_ROLE,TURN_MOVE) :- turn_made(MOVE,TURN_ROLE,TURN_MOVE) & resulting_royal_distance(MOVE,D)
765  distance_counted(D) :- true(distance_count(D,N))
766  distance_count_after(D,NEW,TURN_ROLE,TURN_MOVE) :- true(tiny_endgame_active) & not_a_capture_turn(TURN_ROLE,TURN_MOVE) & resulting_distance_of_turn(D,TURN_ROLE,TURN_MOVE) & true(distance_count(D,OLD)) & succ(OLD,NEW)
767  distance_count_after(D,1,TURN_ROLE,TURN_MOVE) :- true(tiny_endgame_active) & not_a_capture_turn(TURN_ROLE,TURN_MOVE) & resulting_distance_of_turn(D,TURN_ROLE,TURN_MOVE) & ~distance_counted(D)
768  distance_count_after(D,N,TURN_ROLE,TURN_MOVE) :- true(tiny_endgame_active) & not_a_capture_turn(TURN_ROLE,TURN_MOVE) & true(distance_count(D,N)) & ~resulting_distance_of_turn(D,TURN_ROLE,TURN_MOVE)
769  distance_count_after(D,1,TURN_ROLE,TURN_MOVE) :- true(tiny_endgame_active) & a_capture_turn(TURN_ROLE,TURN_MOVE) & tiny_endgame_position(TURN_ROLE,TURN_MOVE) & resulting_distance_of_turn(D,TURN_ROLE,TURN_MOVE)
770  distance_count_after(D,1,TURN_ROLE,TURN_MOVE) :- just_activated(TURN_ROLE,TURN_MOVE) & resulting_distance_of_turn(D,TURN_ROLE,TURN_MOVE)
771  just_activated(TURN_ROLE,TURN_MOVE) :- tiny_endgame_position(TURN_ROLE,TURN_MOVE) & ~was_active_last_turn
773  next(distance_count(A0,A1)) :- true(control(TURN_ROLE)) & does(TURN_ROLE,TURN_MOVE) & distance_count_after(A0,A1,TURN_ROLE,TURN_MOVE)
775  next(tiny_endgame_active) :- true(control(TURN_ROLE)) & does(TURN_ROLE,TURN_MOVE) & tiny_endgame_active_after(TURN_ROLE,TURN_MOVE)
```

## Only in A

- A1: statements 35, 36, 59, 492
- A2: statements 37, 38, 39, 40, 41, 42, 43, 44, 315, 316
- A3: statements 58, 295, 296, 514, 515, 516, 517, 518, 519, 520, 753, 754, 755, 756, 757, 758, 759
- A4: statements 71, 72
- A5: statements 82, 134, 703
- A6: statements 135, 136, 137, 138, 139, 140, 141, 142, 143, 144, 145, 146, 147, 434, 454
- A7: statements 176, 177, 178, 179, 180, 183, 293, 294, 399, 416, 523
- A8: statements 236, 237, 238, 239, 240, 241, 242, 243, 244, 245, 246, 247, 455, 456, 457, 458, 459, 460, 461, 462, 463, 464, 465, 466, 467, 468, 469, 470, 471
- A9: statements 262, 263, 264, 265, 266, 267, 268, 269, 270, 271, 272, 273, 274, 275, 276, 277, 278
- A10: statements 290, 291, 292, 310, 311, 312, 313, 314
- A11: statements 354, 355, 356, 357, 358, 359, 360, 361, 362, 363
- A12: statements 398, 424, 425, 426, 427, 428, 429
- A13: statements 417, 418, 419, 420, 421, 422, 433
- A14: statements 435, 436, 437, 438, 439, 440, 441, 442, 443, 444, 445, 446, 447, 448, 449, 450
- A15: statements 558, 559, 560, 561, 562, 563, 564, 565
- A16: statements 566, 567, 568, 569, 570, 571, 572, 573
- A17: statements 580, 581, 582, 583, 584, 585, 586, 587, 588, 589, 590, 591, 592, 593, 594
- A18: statements 595, 596, 675, 676, 687, 688, 689, 690, 691, 692, 693, 694, 695, 696, 697, 698, 699, 700, 701
- A19: statements 677, 678, 679
- A20: statements 680, 681, 682, 683, 684, 685, 686
- A21: statements 702, 704, 705, 706, 707, 724, 725, 750, 751, 752, 760, 761, 762, 763, 764, 765, 766, 767, 768, 769, 770, 771, 773, 775

## Only in B

- B1: statements 35, 36, 59, 82, 134, 398, 399, 492
- B2: statements 37, 38, 39, 40, 41, 42, 43, 44, 292, 315, 316
- B3: statements 58, 295, 296, 514, 515, 516, 517, 518, 519, 520
- B4: statements 71, 72, 312, 313, 314
- B5: statements 135, 136, 137, 138, 139, 140, 141, 142, 143, 144, 145, 146, 147, 433, 434, 454
- B6: statements 176, 177, 178, 179, 180, 183, 293, 294, 416, 523
- B7: statements 236, 237, 238, 239, 240, 241, 242, 243, 244, 245, 246, 247
- B8: statements 262, 263, 264, 265, 266, 267, 268, 269, 270, 271, 272, 273
- B9: statements 274, 275, 276, 277, 278
- B10: statements 290, 291, 310, 311
- B11: statements 354, 355, 356, 357, 358, 359, 360, 361, 362, 363, 580, 581, 582, 583, 584, 585, 586, 587, 588, 589, 590, 591, 592, 593, 594
- B12: statements 417, 418, 419, 420, 421, 422, 435, 436, 437, 438, 439, 440, 441, 442, 443, 444, 445, 446, 447, 448, 449, 450
- B13: statements 424, 425, 426, 427, 428, 429
- B14: statements 455, 456, 457, 458, 459
- B15: statements 460, 461, 462, 463, 464, 465, 466, 467, 468, 469, 470, 471
- B16: statements 558, 559, 560, 561, 562, 563, 564, 565, 566, 567, 568, 569, 570, 571, 572, 573, 596, 677, 678, 679
- B17: statements 595, 675, 676, 680, 681, 682, 683, 684, 685, 686, 687, 688, 689, 690, 691, 692, 693, 694, 695, 696, 697, 698, 699, 700, 701, 702
- B18: statements 703, 704, 705, 706, 707, 724, 725, 750, 751, 752, 760, 761, 762, 763, 764, 765, 766, 767, 768, 769, 770, 771, 773, 775
- B19: statements 753, 754, 755, 756, 757, 758, 759
