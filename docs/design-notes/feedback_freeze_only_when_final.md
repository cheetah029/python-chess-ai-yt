---
name: feedback-freeze-only-when-final
description: "Never let a version (e.g. LGREF V2.2) be frozen, or a test set be run, until every user decision for it is built in and I've confirmed the design is final; agents must wait for my explicit go."
metadata:
  node_type: memory
  type: feedback
  originSessionId: 252cea8a-14f9-463b-9e1e-3eb11c31618d
  modified: 2026-12-06T07:02:05.305Z
---

On 2026-12-05 the Paper A agent froze LGREF V2.2 on the development games while the user was still
making design decisions about it (no overlap + "also used by", pool plus displayed groups, evidence
framing, full reference coverage, patterns A/B). I had relayed decisions one at a time without telling
the agent to hold the freeze. The user: "Why would you let the agent freeze something that isn't
updated? ... the agent is in your control. Only freeze V2.2 after all of these changes."

**Why:** a freeze is the method's commitment before test data; freezing an unfinished design and then
"amending and refreezing" muddies the record and the paper's claims.

**How to apply:** whenever I brief an agent on work that ends in a freeze, a test-set run or any other
irreversible commitment, tell it up front: build and re-check everything, then STOP and report; freeze
or run on test only after my explicit go, which I give only once the user's decisions are final. While
the user is still deciding, say so to the agent at once. A freeze made too early is recorded as a
withdrawn draft, never kept as the version's freeze. Related: [[feedback-design-strictly-better]].
