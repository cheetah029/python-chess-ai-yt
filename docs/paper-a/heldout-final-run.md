# V2.3 held-out final run and test-set run: declaration

Frozen commit: 2278f5ce9d2f17ea2b9ae050ad874f3e1037845e

This file permits the held-out final run and the test-set run of V2.3 (`lgref_v23`, the method `lgref_v23_c3f12l`) at the
frozen commit above, as `lgref.identify.heldout_guard` requires. It was written on 2026-12-26 and takes effect when the pull request
that contains it is merged, which waits for the user's own go-ahead. Nothing in `lgref/` changes after that commit for V2.3; the
method code is 3d447f5.

It replaces the first freeze, 12k at e3e9d35465b1af439fb69f4a6a87a876726dd19a (2026-12-22). The runs started at that commit are kept: V1 to V2.2,
C3F and 12k are reported from them where they give identical groupings at both commits. That check on the test and held-out games is
the first step after this freeze; a record is kept only where it passes. 12k is reported beside V2.3. No result of those runs had been read
when V2.3 was changed. See `lgref-v23-declaration.md`, "Amendment 12l".
