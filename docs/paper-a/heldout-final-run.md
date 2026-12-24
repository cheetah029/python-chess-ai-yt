# V2.3 held-out final run and test-set run: declaration

Frozen commit: be7c6a4eac6a9819e2a89ea91e5755e5edd51820

This file permits the held-out final run and the test-set run of V2.3 (`lgref_v23`, the method
`lgref_v23_c3f12l`) at the frozen commit above, as `lgref.identify.heldout_guard` requires. It was written on
2026-12-23; nothing in `lgref/` changes after that commit for V2.3 (this change adds only this file and its test).

It replaces the first freeze, 12k at e3e9d35465b1af439fb69f4a6a87a876726dd19a (2026-12-22). The runs started at that
commit are kept: V1 to V2.2, C3F and 12k give identical groupings at both commits on the development games (9,720
inputs), and 12k is reported beside V2.3. The same check on the test and held-out games is the first step after
this freeze; a record is kept only where it passes. No result of those runs had been read when V2.3 was changed.
See `lgref-v23-declaration.md`, "Amendment 12l".
