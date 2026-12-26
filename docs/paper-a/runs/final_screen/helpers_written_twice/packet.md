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

A chess variant with extra rules: a boulder either player may move, a queen that can take other forms and move enemy pieces, knights that capture by jumping and can become invulnerable, bishops that teleport and capture pieces that move into their reach, a rule against repeating positions, and a "tiny endgame" rule that ends games with few pieces left. The 54 groups A and B share are left out; 213 of the 776 statements are in groups that differ, and only those are listed.

## The statements

```
 35  opponent(black,white)
 36  opponent(white,black)
 53  same_file(X,X)
 54  same_rank(X,X)
 55  king_step(FF,FR,TF,TR) :- file_adj(FF,TF) & rank_adj(FR,TR)
 56  king_step(FF,FR,TF,TR) :- file_adj(FF,TF) & same_rank(FR,TR)
 57  king_step(FF,FR,TF,TR) :- same_file(FF,TF) & rank_adj(FR,TR)
 59  enemy_at(MOVER,F,R) :- true(cell(F,R,OTHER,P)) & opponent(MOVER,OTHER)
 60  friend_at(MOVER,F,R) :- true(cell(F,R,MOVER,P))
 61  friend_at(MOVER,F,R) :- true(cell(F,R,none,boulder))
176  after(queen_form(F,R,FORM),TURN_ROLE,TURN_MOVE) :- true(queen_form(F,R,FORM)) & true(cell(F,R,C,queen)) & ~queen_was_transformed_at(F,R,TURN_ROLE,TURN_MOVE) & ~square_touched(F,R,TURN_ROLE,TURN_MOVE)
177  after(queen_form(TF,TR,FORM),MOVER,move(queen,FF,FR,TF,TR)) :- true(queen_form(FF,FR,FORM))
178  after(queen_form(TF,TR,FORM),MOVER,manipulate(QF,QR,EF,ER,TF,TR)) :- true(queen_form(EF,ER,FORM))
179  after(queen_form(TF,TR,FORM),PLAYER,reactive_capture(BF,BR,TF,TR)) :- true(queen_form(BF,BR,FORM))
180  after(queen_form(TF,TR,FORM),MOVER,jump_capture(FF,FR,TF,TR,JF,JR)) :- true(queen_form(FF,FR,FORM))
183  after(queen_form(TF,TR,FORM),MOVER,manipulate_jump_capture(QF,QR,EF,ER,TF,TR,JF,JR)) :- true(queen_form(EF,ER,FORM))
220  sweep_path(FF,FR,TF,TR,DIR) :- rook_step(FF,FR,TF,TR,DIR)
221  sweep_path(FF,FR,TF,TR,DIR) :- rook_step(FF,FR,MF,MR,DIR) & ~occupied(MF,MR) & sweep_path(MF,MR,TF,TR,DIR)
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
298  sweep_path_except(FF,FR,TF,TR,DIR,XF,XR) :- rook_step(FF,FR,TF,TR,DIR)
299  sweep_path_except(FF,FR,TF,TR,DIR,XF,XR) :- rook_step(FF,FR,MF,MR,DIR) & ~occupied_except(MF,MR,XF,XR) & sweep_path_except(MF,MR,TF,TR,DIR,XF,XR)
310  jump_capturable_by_knight_except(ATK,TF,TR,XF,XR) :- true(cell(NF,NR,ATK,knight)) & knight_step(NF,NR,LF,LR) & empty_except(LF,LR,XF,XR) & knight_jumped_square(NF,NR,LF,LR,TF,TR)
311  jump_capturable_by_knight_except(ATK,TF,TR,XF,XR) :- true(cell(NF,NR,ATK,queen)) & true(queen_form(NF,NR,knight)) & knight_step(NF,NR,LF,LR) & empty_except(LF,LR,XF,XR) & knight_jumped_square(NF,NR,LF,LR,TF,TR)
312  enemy_can_reach(MOVER,XF,XR,TF,TR) :- opponent(MOVER,ATK) & true(cell(EF,ER,ATK,PIECE)) & ~bishop_like(EF,ER) & can_capture_to_except(ATK,PIECE,EF,ER,TF,TR,XF,XR)
313  enemy_can_reach(MOVER,XF,XR,TF,TR) :- opponent(MOVER,ATK) & true(cell(EF,ER,ATK,PIECE)) & ~bishop_like(EF,ER) & can_move_to_only(ATK,PIECE,EF,ER,TF,TR)
314  enemy_can_reach(MOVER,XF,XR,TF,TR) :- opponent(MOVER,ATK) & jump_capturable_by_knight_except(ATK,TF,TR,XF,XR)
366  los_orth_ray(QF,QR,TF,TR,DIR) :- rook_step(QF,QR,TF,TR,DIR)
367  los_orth_ray(QF,QR,TF,TR,DIR) :- rook_step(QF,QR,MF,MR,DIR) & ~occupied(MF,MR) & los_orth_ray(MF,MR,TF,TR,DIR)
398  manipulable_target(QMOVER,EF,ER) :- true(cell(EF,ER,OWNER,PIECE)) & opponent(QMOVER,OWNER) & distinct(PIECE,king) & distinct(PIECE,boulder) & ~target_is_base_queen(EF,ER) & ~true(spatial_move_last_turn(EF,ER))
399  target_is_base_queen(F,R) :- true(cell(F,R,C,queen)) & true(queen_form(F,R,base))
416  queen_was_transformed_at(F,R,MOVER,transform(F,R,NEW_FORM))
424  after(spatial_move_last_turn(TF,TR),MOVER,manipulate(QF,QR,EF,ER,TF,TR))
425  after(spatial_move_last_turn(TF,TR),MOVER,promote(FF,FR,TF,TR,FORM))
426  after(spatial_move_last_turn(TF,TR),MOVER,manipulate_promote(QF,QR,EF,ER,TF,TR,FORM))
427  after(spatial_move_last_turn(TF,TR),MOVER,jump_capture(FF,FR,TF,TR,JF,JR))
428  after(spatial_move_last_turn(TF,TR),PLAYER,reactive_capture(BF,BR,TF,TR))
429  after(spatial_move_last_turn(TF,TR),MOVER,manipulate_jump_capture(QF,QR,EF,ER,TF,TR,JF,JR))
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
472  between_rank(1,3,2)
473  between_rank(2,4,3)
474  between_rank(3,1,2)
475  between_rank(3,5,4)
476  between_rank(4,2,3)
477  between_rank(4,6,5)
478  between_rank(5,3,4)
479  between_rank(5,7,6)
480  between_rank(6,4,5)
481  between_rank(6,8,7)
482  between_rank(7,5,6)
483  between_rank(8,6,7)
490  jumped_is_friend_or_boulder(MOVER,JF,JR) :- true(cell(JF,JR,MOVER,PIECE))
491  jumped_is_friend_or_boulder(MOVER,JF,JR) :- true(cell(JF,JR,none,boulder))
492  jumped_is_enemy(MOVER,JF,JR) :- true(cell(JF,JR,OTHER,PIECE)) & opponent(MOVER,OTHER)
523  queen_as_bishop_at(F,R,OWNER) :- true(cell(F,R,OWNER,queen)) & true(queen_form(F,R,bishop))
528  occupied_in(S,F,R) :- holds(S,cell(F,R,C,P))
534  sees_in(S,QF,QR,TF,TR) :- orth_ray_in(S,QF,QR,TF,TR,DIR)
535  sees_in(S,QF,QR,TF,TR) :- diag_ray_in(S,QF,QR,TF,TR,DIR)
536  form_in(S,F,R,FORM) :- holds(S,queen_form(F,R,FORM))
537  form_in(S,F,R,none) :- ~has_form_in(S,F,R)
538  has_form_in(S,F,R) :- holds(S,queen_form(F,R,FORM))
539  royal_in(S,F,R,yes) :- holds(S,queen_royal(F,R))
540  royal_in(S,F,R,no) :- ~holds(S,queen_royal(F,R))
541  frozen_in(S,F,R,yes) :- holds(S,manipulation_freeze(F,R))
542  frozen_in(S,F,R,no) :- ~holds(S,manipulation_freeze(F,R))
543  invulnerable_in(S,F,R,yes) :- holds(S,invulnerable(F,R))
544  invulnerable_in(S,F,R,no) :- ~holds(S,invulnerable(F,R))
545  armed_in(S,F,R,yes) :- is_armed_in(S,F,R)
546  armed_in(S,F,R,no) :- ~is_armed_in(S,F,R)
547  is_armed_in(S,F,R) :- holds(S,reactive_armed(F,R,TF,TR))
548  moved_in(S,F,R,yes) :- holds(S,spatial_move_last_turn(F,R)) & moved_consulted_in(S,F,R)
549  moved_in(S,F,R,no) :- ~moved_counts_in(S,F,R)
550  moved_counts_in(S,F,R) :- holds(S,spatial_move_last_turn(F,R)) & moved_consulted_in(S,F,R)
551  moved_consulted_in(S,F,R) :- holds(S,reactive_armed(BF,BR,TF,TR))
552  moved_consulted_in(S,F,R) :- holds(S,cell(F,R,C,P)) & opponent(C,E) & holds(S,cell(QF,QR,E,queen)) & holds(S,queen_form(QF,QR,base)) & sees_in(S,QF,QR,F,R)
553  moved_consulted_in(S,F,R) :- holds(S,cell(F,R,C,P)) & opponent(C,E) & holds(S,cell(NF,NR,E,knight)) & king_step(F,R,NF,NR)
554  moved_consulted_in(S,F,R) :- holds(S,cell(F,R,C,P)) & opponent(C,E) & holds(S,cell(NF,NR,E,queen)) & holds(S,queen_form(NF,NR,knight)) & king_step(F,R,NF,NR)
555  memory_in(S,F,R,sq(LF,LR)) :- holds(S,boulder_last(LF,LR)) & holds(S,boulder_cooldown(0)) & king_step(F,R,LF,LR) & ~occupied_in(S,LF,LR)
556  memory_in(S,F,R,none) :- ~memory_counts_in(S,F,R)
557  memory_counts_in(S,F,R) :- holds(S,boulder_last(LF,LR)) & holds(S,boulder_cooldown(0)) & king_step(F,R,LF,LR) & ~occupied_in(S,LF,LR)
574  square_in(S,F,R,empty) :- id_file(F) & id_rank(R) & ~occupied_in(S,F,R)
575  square_in(S,F,R,pc(C,P,FORM,ROYAL,FROZEN,INV,ARMED,MOVED)) :- holds(S,cell(F,R,C,P)) & distinct(P,boulder) & form_in(S,F,R,FORM) & royal_in(S,F,R,ROYAL) & frozen_in(S,F,R,FROZEN) & invulnerable_in(S,F,R,INV) & armed_in(S,F,R,ARMED) & moved_in(S,F,R,MOVED)
576  square_in(S,F,R,bd(CD,MEM)) :- holds(S,cell(F,R,none,boulder)) & holds(S,boulder_cooldown(CD)) & memory_in(S,F,R,MEM)
577  rank_in(S,R,row(A,B,C,D,E,F,G,H)) :- square_in(S,a,R,A) & square_in(S,b,R,B) & square_in(S,c,R,C) & square_in(S,d,R,D) & square_in(S,e,R,E) & square_in(S,f,R,F) & square_in(S,g,R,G) & square_in(S,h,R,H)
595  pawn_in(S) :- holds(S,cell(F,R,C,pawn))
596  id_first_square(a,1)
660  tiny_num(0)
661  tiny_num(1)
662  tiny_num(2)
663  tiny_num(3)
664  tiny_num(4)
665  tiny_num(5)
666  tiny_num(6)
667  tiny_num(7)
668  tiny_succ(0,1)
669  tiny_succ(1,2)
670  tiny_succ(2,3)
671  tiny_succ(3,4)
672  tiny_succ(4,5)
673  tiny_succ(5,6)
674  tiny_succ(6,7)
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
704  tiny_endgame_active_after(TURN_ROLE,TURN_MOVE) :- tiny_endgame_position(TURN_ROLE,TURN_MOVE) & ~true(tiny_endgame_active)
705  tiny_endgame_active_after(TURN_ROLE,TURN_MOVE) :- true(tiny_endgame_active) & not_a_capture_turn(TURN_ROLE,TURN_MOVE)
706  tiny_endgame_active_after(TURN_ROLE,TURN_MOVE) :- true(tiny_endgame_active) & a_capture_turn(TURN_ROLE,TURN_MOVE) & tiny_endgame_position(TURN_ROLE,TURN_MOVE)
707  was_active_last_turn :- true(tiny_endgame_active)
708  royal_at(OWNER,F,R) :- true(cell(F,R,OWNER,king))
709  royal_at(OWNER,F,R) :- true(cell(F,R,OWNER,queen)) & true(queen_royal(F,R))
724  distance_less(A,B) :- distance_succ(A,B)
725  distance_less(A,C) :- distance_succ(A,B) & distance_less(B,C)
739  turn_squares(move(P,FF,FR,TF,TR),FF,FR,TF,TR,TF,TR)
740  turn_squares(manipulate(QF,QR,EF,ER,TF,TR),EF,ER,TF,TR,TF,TR)
741  turn_squares(jump_capture(FF,FR,TF,TR,JF,JR),FF,FR,TF,TR,JF,JR)
742  turn_squares(manipulate_jump_capture(QF,QR,EF,ER,TF,TR,JF,JR),EF,ER,TF,TR,JF,JR)
743  turn_squares(reactive_capture(BF,BR,TF,TR),BF,BR,TF,TR,TF,TR)
744  turn_squares(promote(FF,FR,TF,TR,FORM),FF,FR,TF,TR,TF,TR)
745  turn_squares(manipulate_promote(QF,QR,EF,ER,TF,TR,FORM),EF,ER,TF,TR,TF,TR)
746  vacated(MOVE,F,R) :- turn_squares(MOVE,F,R,TF,TR,GF,GR)
747  vacated(MOVE,F,R) :- turn_squares(MOVE,FF,FR,TF,TR,F,R)
748  royal_after(MOVE,OWNER,TF,TR) :- turn_squares(MOVE,FF,FR,TF,TR,GF,GR) & royal_at(OWNER,FF,FR)
749  royal_after(MOVE,OWNER,F,R) :- royal_at(OWNER,F,R) & ~vacated(MOVE,F,R)
750  royal_pair_after(MOVE,D) :- royal_after(MOVE,white,WF,WR) & royal_after(MOVE,black,BF,BR) & manhattan(WF,WR,BF,BR,D)
751  resulting_royal_distance(MOVE,D) :- royal_pair_after(MOVE,D) & ~closer_royal_pair_after(MOVE,D)
752  closer_royal_pair_after(MOVE,D) :- royal_pair_after(MOVE,E) & distance_less(E,D)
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

- A1: statements 35, 36, 59, 398, 399, 492
- A2: statements 53, 54, 55, 56, 57, 557
- A3: statements 60, 61
- A4: statements 176, 177, 178, 179, 180, 183, 416, 523
- A5: statements 220, 221, 366, 367
- A6: statements 236, 237, 238, 239, 240, 241, 242, 243, 244, 245, 246, 247, 460, 461, 462, 463, 464, 465, 466, 467, 468, 469, 470, 471
- A7: statements 262, 263, 264, 265, 266, 267, 268, 269, 270, 271, 272, 273, 472, 473, 474, 475, 476, 477, 478, 479, 480, 481, 482, 483
- A8: statements 274, 275, 276, 277, 278
- A9: statements 290, 291, 292, 293, 294, 310, 311, 312, 313, 314
- A10: statements 298, 299
- A11: statements 424, 425, 426, 427, 428, 429
- A12: statements 455, 456, 457, 458, 459
- A13: statements 490, 491
- A14: statements 528, 534, 535, 536, 537, 538, 539, 540, 541, 542, 543, 544, 545, 546, 547, 548, 549, 550, 551, 552, 553, 554, 555, 556, 574, 575, 576, 577
- A15: statements 595, 691, 701, 702, 704, 705, 706, 707, 724, 725, 751, 752, 760, 761, 762, 763, 764, 765, 766, 767, 768, 769, 770, 771, 773, 775
- A16: statements 596, 677, 678, 679, 680, 681, 682, 683, 684, 685, 686, 687, 688, 689, 690
- A17: statements 660, 661, 662, 663, 664, 665, 666, 667, 668, 669, 670, 671, 672, 673, 674, 675, 676, 692, 693, 694, 695, 696, 697, 698, 699, 700
- A18: statements 708, 709, 739, 740, 741, 742, 743, 744, 745, 746, 747, 748, 749, 750

## Only in B

- B1: statements 35, 36, 59, 492
- B2: statements 53, 54, 55, 56, 57
- B3: statements 60, 61, 490, 491
- B4: statements 176, 177, 178, 179, 180, 183, 293, 294, 399, 416, 523
- B5: statements 220, 221, 298, 299, 366, 367
- B6: statements 236, 237, 238, 239, 240, 241, 242, 243, 244, 245, 246, 247, 455, 456, 457, 458, 459, 460, 461, 462, 463, 464, 465, 466, 467, 468, 469, 470, 471
- B7: statements 262, 263, 264, 265, 266, 267, 268, 269, 270, 271, 272, 273, 274, 275, 276, 277, 278
- B8: statements 290, 291, 292, 310, 311, 312, 313, 314
- B9: statements 398, 424, 425, 426, 427, 428, 429
- B10: statements 472, 473, 474, 475, 476, 477, 478, 479, 480, 481, 482, 483
- B11: statements 528, 534, 535, 536, 537, 538, 539, 540, 541, 542, 543, 544, 545, 546, 547, 548, 549, 550, 551, 552, 553, 554, 555, 556, 557, 574, 575, 576, 577
- B12: statements 595, 596, 675, 676, 687, 688, 689, 690, 691, 692, 693, 694, 695, 696, 697, 698, 699, 700, 701, 702, 704, 705, 706, 707, 724, 725, 750, 751, 752, 760, 761, 762, 763, 764, 765, 766, 767, 768, 769, 770, 771, 773, 775
- B13: statements 660, 661, 662, 663, 664, 665, 666, 667, 668, 669, 670, 671, 672, 673, 674
- B14: statements 677, 678, 679
- B15: statements 680, 681, 682, 683, 684, 685, 686
- B16: statements 708, 709, 739, 740, 741, 742, 743, 744, 745, 746, 747, 748, 749
