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

A chess variant with extra rules: a boulder either player may move, a queen that can take other forms and move enemy pieces, knights that capture by jumping and can become invulnerable, bishops that teleport and capture pieces that move into their reach, a rule against repeating positions, and a "tiny endgame" rule that ends games with few pieces left. The 69 groups A and B share are left out; 43 of the 776 statements are in groups that differ, and only those are listed.

## The statements

```
595  pawn_in(S) :- holds(S,cell(F,R,C,pawn))
596  id_first_square(a,1)
675  tiny_inc(7,7)
676  tiny_inc(A,B) :- tiny_succ(A,B)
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
724  distance_less(A,B) :- distance_succ(A,B)
725  distance_less(A,C) :- distance_succ(A,B) & distance_less(B,C)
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

- A1: statements 595, 596, 675, 676, 687, 688, 689, 690, 691, 692, 693, 694, 695, 696, 697, 698, 699, 700, 701, 702, 704, 705, 706, 707, 724, 725, 750, 751, 752, 760, 761, 762, 763, 764, 765, 766, 767, 768, 769, 770, 771, 773, 775

## Only in B

- B1: statements 595, 596, 675, 676, 687, 688, 689, 690, 691, 692, 693, 694, 695, 696, 697, 698, 699, 700, 701
- B2: statements 702, 704, 705, 706, 707, 724, 725, 750, 751, 752, 760, 761, 762, 763, 764, 765, 766, 767, 768, 769, 770, 771, 773, 775
