## python-chess-ai-yt — project memory

> **AFTER A COMPACTION: read `.agents/handoff_live.md` (the 12-03 section: /tmp cleanup moved everything into .agents/), then `.agents/resume-2026-11-27/HANDOFF-2026-11-28.md` in the repo FIRST** (priority order: V2 > V2 grouping tables > GDL race > player tables; HELD tasks that MUST be resumed: version-table slots=0, GDL race queue). Then the scratchpad `handoff_live.md`.


> **UPDATE 2026-11-27: edit directly in the user's checkout again (live view) — see feedback_direct_checkout_editing.md.**
>
> **WORKFLOW RULE (user directive, 2026-05-21): DO NOT create or work on git worktrees.**
> Work directly on the user's MAIN repo at `/Users/ag/Code/python-chess-ai-yt/`, using
> FEATURE BRANCHES for development (then PR → main). The harness may reset the shell cwd
> back to a `.claude/worktrees/...` folder after each Bash command — IGNORE that worktree;
> target the main repo explicitly: `git -C /Users/ag/Code/python-chess-ai-yt/ <cmd>` and
> edit files via absolute paths under `/Users/ag/Code/python-chess-ai-yt/`. The main repo
> stays on a real branch (`main` between features, a feature branch during work) — never
> leave it in detached HEAD. The leftover `tender-haibt-45bbac` worktree (branch
> claude/v2-knight-rule-refinement-45, already merged via PR #46) is harmless and can be
> pruned with `git worktree remove`.

> **AGENT REMINDER (keep the in-repo mirror in sync):** A point-in-time copy of
> these memory files is mirrored into the repo at `docs/design-notes/` so the
> user can see them in VS Code. **Whenever you change ANY memory file in this
> directory, you MUST re-copy it (and this MEMORY.md) into `docs/design-notes/`
> and commit, so the snapshot doesn't go stale.** Mirror command:
> `cp ~/.claude/projects/-Users-ag-Code-python-chess-ai-yt/memory/*.md <repo>/docs/design-notes/`
> (preserve the existing `docs/design-notes/README.md`).

**FIRST, for the AGENT-STRENGTH arc (issue #278), read:**
**`docs/strictly-better-method.md`** — the design procedure. A change
ships on a PROOF declared before the code, never on a gate that came
back quiet. `docs/candidate-designs.md` applies it to every planned
change; `docs/session_handoff_2026-11-27.md` is the current handoff.
`docs/spec/phase-map.md` says where the three tracks sit in Phases 0–7 / A–G.

Then:
**`docs/session_handoff_2026-10-19.md`** — leads with the three ways a
number in this arc has been wrong: a weight NAME read as a price (the
columns are collinear, so price a piece with `validate.removal_price`
by taking it off the board), a rate quoted without its FLOOR
(`rescuable_losses` counts pieces while a turn moves one), and a big
weight resting on almost no data (`record.unsupported`). Also records
which feature names are discovered and which are hand-written, and
that `strong.material` is COUNTS ONLY and must never judge a material
claim again.

**FIRST, for LGREF research state, read these two in the repo:**
1. **`docs/spec/phase-map.md`** — where the work actually is. Brief Phases 0–7
   (build order) mapped onto overview Phases A–G (research programme), with
   honest status and the measured search envelope.
2. **`docs/session_handoff_2026-09-27b.md`** — the current handoff. Supersedes
   the 2026-09-23 one.

`docs/spec/` holds the specs. **`project-overview.md` (supplied 2026-10-09) is
authoritative for TERMINOLOGY and the research programme**; the execution brief
is authoritative for PROCESS; `project-outline.md` is SUPERSEDED on terminology
and kept only because the code's ontology was built from it. Current vocabulary:
computer-readable statements → identified game rules → gameplay roles → measured
gameplay effects. Not mechanics, not clauses, not a contribution score.

For the older game-development arc, read `session_handoff_2026-06-01.md`** for the active state at end of the most recent arc (training PID 33597 alive at iter 139/500, GGP fully built incl. MCTS + cross-validation harness, 12 PRs from #100-#112 documented). For older context, fall back to `session_handoff_2026-05-27.md`.

For any rule-related work, read these files in order:

1. **`RULEBOOK.md`** (in repo) — authoritative rules. Read top to bottom.
2. **`docs/key-rule-differences.md`** (in repo) — fast cheat sheet of differences from standard chess + common misconceptions.
3. **`CLAUDE.md`** (in repo) — mandatory procedure for rule-related tasks.

Then `git log --oneline -20` for recent design context (commit bodies contain rationale).

### Quick orientation

- [Project roadmap & goals](project_roadmap.md) — the 4 goals: (1) finish >6 stall analysis, (2) human-vs-AI game mode, (3) train AI on new rules (finalize rules first!), (4) ambitious GDL/GGP research (aimed at ISEF, ROBO category). Read for "what are we building toward."
- [Chess variant overview](project_chess_variant_overview.md) — one-page summary of the variant. Read this if you've forgotten what kind of project this is.

### How to work (feedback)

- [PLAN AND VALIDATE EVERYTHING](feedback_plan_and_validate_everything.md) — **READ FIRST (user, 2026-12-08).** Comprehensive plan before any decision/implementation; vary+test every hand-chosen value and alternative algorithm; grouping must be invariant to equivalent GDL; check >20-min jobs; explain methodology proactively.
- [Correct at writing time](feedback_correct_at_writing_time.md) — **READ (user, 2026-12-27): check every line against the external standard WHILE writing; builders refuse invalid output; 245 unsafe GDL rules were missed.**
- [Pre-freeze checklist + Dec 23 deadline](feedback_prefreeze_checklist_deadline.md) — **user 2026-12-22: address all 5 questions (improvements, weaknesses w/o trade-free fix, trade-offs best, every parameter varied, ETA); finish by 12-23; breadth over depth, no redundancy.**
- [Adopt if considerably better](feedback_adopt_considerably_better.md) — **user 2026-12-22: may adopt a not-strictly-better sweep variant if considerably better, without asking; back with my + blind reviewers' judgement (v2_review packets).**
- [Before asking to freeze](feedback_before_asking_to_freeze.md) — **checklist: all issues and every loss addressed, final review pass, five answers right before the ask (user, 2026-12-25).**
- [Own evaluation with blind reviews](feedback_own_evaluation_with_blind_reviews.md) — **give my own verdict per item beside every blind review, marked as not blind (user, 2026-12-25).**
- [Nothing left unexamined](feedback_nothing_left_unexamined.md) — **READ: no flaw is closed without a checked cause and tried fixes; frozen/done means nothing unexamined; three readers per item (user, 2026-12-26).**
- [Handoff in real time, read after compaction](feedback_handoff_realtime_and_read_after_compaction.md) — **`.agents/handoff_live.md` always current with the OPEN LIST; read its end FIRST after every compaction (user, 2026-12-26).**
- [Semantic rewordings](feedback_semantic_rewordings.md) — **the rewording test must cover as many equivalent ways of writing a game as possible, both directions (user, 2026-12-28).**
- [Loss ledger](feedback_loss_ledger.md) — **every loss is logged in `.agents/LOSS-LEDGER.md` the moment it is seen, gets a fix attempt, and is rescanned in every review (user, 2026-12-25).**
- [Always minimize trade-offs](feedback_always_minimize_tradeoffs.md) — **every trade-off: try a trade-off-free fix first, then the smallest possible one, without being asked (user, 2026-12-25).**
- [Work while waiting](feedback_work_while_waiting.md) — **while a question to the user is pending, keep doing everything that does not depend on the answer (user, 2026-12-19).**
- [Agents are me](feedback_agents_are_me.md) — **agents' decisions are mine (user, 2026-12-14):** brief them with every decision, review their output as my own, resolve inconsistencies before reporting; never treat them as separate.
- [NEVER cap games](feedback_never_cap_games.md) — **no move/turn caps anywhere (training too) unless the user says so; only memory overload may stop work without asking.**
- [Measurement discipline](feedback_measurement_discipline.md) — **READ before any multi-minute run or guard test.** Never extrapolate a stopping decision from one timing sample; always run unbuffered with progress; mutate the fix back to prove a regression test actually fails.
- [Freeze only when final](feedback_freeze_only_when_final.md) — no freeze or test-set run until all user decisions are built in and I give the agent an explicit go.
- [Plain-language questions](feedback_plain_language_questions.md) — **decision questions must use plain words, never agent labels (DC1, criterion D, R1′…) unless defined in place.**
- [Develop until approved](feedback_develop_until_approved.md) — a dev refusal means keep developing, never fall back to a version the user rejected (V2.1's 169 catch-all); same version number until the freeze.
- [Design strictly better FIRST](feedback_design_strictly_better.md) — **READ BEFORE building any change.** Design it to be strictly better before implementing; gates refuse, they never licence.
- [Ship gate](feedback_ship_gate.md) — **READ before shipping any agent change.** A race win is not strictly better; gate per phase, race at the played depth, keep the approval record.
- [m,n,k approved version](feedback_mnk_approved_version.md) — the 2026-10-22 player the user is proud of; later versions must be strictly better and must never trade the midgame for the opening.
- [Save every player version](feedback_save_player_versions.md) — keep each distinct player version (even uncommitted) via `src/player_versions.py`; save before every race/measurement from a scratch tree.
- [Direct checkout editing](feedback_direct_checkout_editing.md) — since 2026-11-27 I edit in the user's checkout again (live view); keep LIVE-STATUS.md current; never rename it; suites still run in scratch clones.
- [Save game records](feedback_save_game_records.md) — every measured game's full record saved gzipped as played; never replay just to study; pair measure for paired races.
- [Git pull always](feedback_git_pull_always.md) — after every merge, pull the user's checkout without asking; merge finished PRs without asking.
- [Offline accuracy over speed](feedback_offline_accuracy_over_speed.md) — one-time data collection: accuracy first (no Royal Chess turn caps); LGREF runtime: speed first.
- [Merge when finished](feedback_merge_when_finished.md) — one issue, one branch from main, one PR merged when done; never pile issues onto an open PR (#270 went 153 commits unmerged).
- [Test in a history clone](feedback_test_in_history_clone.md) — run full suites in a `git clone --shared` scratch clone, never a `git archive` export; git-history tests are not "environmental".
- [No long-lived scratchpad](feedback_no_long_lived_scratchpad.md) — macOS wipes /private/tmp files after 3 days unmodified; keep checkouts, scripts and results in .agents/.
- [Job priority: efficiency](feedback_job_priority_efficiency.md) — no taskpolicy -b; speed first; >3 heavy jobs OK while memory is safe (memguard --max-jobs 6, keep the 6 GB free gate).
- [Generality before features](feedback_generality_before_features.md) — rule-derived features only add visibility; any payoff/sign must be learned, never hand-set (#461 pins).
- [Never a blind evaluation](feedback_never_blind_evaluation.md) — never fix learning by dropping features (ranks/files); the eval must see everything and learn when material matters; blindness test enforces it.
- [Kill by PID only](feedback_kill_by_pid_only.md) — never pkill by pattern; a stray -x on 2026-12-26 matched every command line.
- [Never touch the user's clipboard/speakers/screen](feedback_never_touch_user_clipboard.md) — verify isolation read-only; run everything through isolated.sh.
- [Priority and held tasks](project_priority_and_holds.md) — REMAINING-TASKS.md at checkout root lists everything (keep current); V2 > V2 tables > GDL race > player tables; held tasks must be resumed.
- [General evaluation](feedback_general_evaluation.md) — evaluation/tie-break changes must come from the GDL's rule shapes, never Royal-Chess-specific; check on a second game and a modified rule.
- [Analysis rigor](feedback_analysis_rigor.md) — **READ before any rule-strategy / tiny-endgame analysis.** Do NOT jump to under-coverage/stall-prone conclusions; verify reversals with the user BEFORE recording; self-check assumptions against the rulebook + optimal-play definition many times.

### Topic-specific notes

- [V7 depth 4](project_v7_depth4.md) — V7 = V4 player at depth 4; window switches to depth 4 after the speed-ups (user-approved 2026-11-27), with a per-phase check.

- [Reviewer plays from the checkout](project_reviewer_plays_from_checkout.md) — uncommitted edits in the main checkout become "a different player" to the user; also other sessions share it.

- [Helper semantics: `has_enemy_piece` vs `has_capturable_enemy_piece`](project_helper_semantics.md) — broad-vs-narrow Square helpers; using the wrong one has caused several bugs.
- [V2 knight redesign](project_v2_knight_redesign.md) — radius-2 movement, jump-capture, invulnerability with adjacent-enemy condition.
- [State hash design](project_state_hash_design.md) — hash = full legal-move-determining state (2026-05-26 redesign, PRs #77–#79): positions + queen markers + manipulation freeze + invulnerability + derived `moved_last_turn`/`reactive_armed` flags; literal last-move coords excluded. NOT "positional only" — do not re-revert.
- [Piece strategic dynamics](project_piece_strategic_dynamics.md) — **READ FIRST for any tiny-endgame analysis.** Bishop is an ACTIVE piece (global teleport + pin power). Queens lock down via mutual bishop pin. Queens escape via bishop-form teleport when opponent's coverage < 64. Action stalling avoids reactive capture.
- [Tiny endgame analysis methodology](project_tiny_endgame_analysis_methodology.md) — **READ FIRST for any tiny-endgame analysis.** Operational stall definition (assume repetition rule absent). Required analysis steps. Anti-pattern checklist of mistakes to avoid.
- [Tiny endgame status](project_tiny_endgame_status.md) — current rulebook version + proposed variants (cancel-queens, Pattern A/B/C) under active discussion. Includes corrected strategic facts (K+Q vs K+R+R+N is drift-prone).
- [Tiny endgame fix (older proposal)](project_tiny_endgame_fix.md) — earliest proposal to activate when no knights/rooks remain. Superseded by later discussions but kept for history.

### Active branch

`claude/v2-knight-rule-refinement-45` (or similar). Do not commit to main.

### Snapshot mainloops (frozen)

- `main.py` — active v2 game.
- `main_v1.py` — v2 freeze + LEGACY knight (no invulnerability).
- `main_v0.py` — v1 manipulation + LEGACY knight.

Snapshots receive only cross-cutting UI/mechanical bug fixes, never rule changes.
- [Sampler structural order after Paper A](project_sampler_structural_order_after_paper_a.md) — merge #654 (branch claude/sampler-name-free) after Paper A; Paper A stays alphabetical
