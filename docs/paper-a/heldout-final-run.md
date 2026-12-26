# V2.3 held-out final run and test-set run: declaration

Frozen commit: ad43cf86bbabf4790df8c75dceea849b8e6772e3

This file permits the held-out final run and the test-set run of V2.3 (`lgref_v23`, the method `lgref_v23_c3f12l`) at the
frozen commit above, as `lgref.identify.heldout_guard` requires. It was written on 2026-12-26 and takes effect when the pull request
that contains it is merged. The user's message of that night asks for the freeze once all final checks have been run, unless there is a good reason not to. Nothing in `lgref/` changes after that commit for V2.3; the
method code is 4706df0.

It replaces the first freeze, 12k at e3e9d35465b1af439fb69f4a6a87a876726dd19a (2026-12-22). The runs started at that commit are kept: V1 to V2.2,
C3F and 12k are reported from them where they give identical groupings and identical experiments at both commits; an experiment that
`cluster.sound_guards` changes is played again. That check on the test and held-out games is
the first step after this freeze; a record is kept only where it passes. 12k is reported beside V2.3. No result of those runs had been read
when V2.3 was changed. See `lgref-v23-declaration.md`, "Amendment 12l".
