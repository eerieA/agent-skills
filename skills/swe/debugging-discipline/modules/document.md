# Document

The diff records what changed. The investigation — what you ruled out, why the obvious
fix was wrong, what the code now depends on — exists only in your head until you write it
down. This stage is short, is the one most often skipped, and decides whether the next
person repeats your week.

## Placement by lifetime

The rule for where something goes is how long it stays true.

| Destination | Holds | Lifetime |
|---|---|---|
| Code comment | The non-obvious constraint the fix depends on | As long as the code |
| Commit message | The cause, the evidence, the symptom | Forever, found by bisect/blame |
| Tracker / incident record | The investigation: dead ends, unknowns, deferred work | Until the follow-up lands |
| Test name and body | The behavior that must not regress | As long as the behavior |

## In the code

Write a comment only for what a competent reader cannot recover from the code — and in a
bug fix, that is nearly always **the reason this cannot be simplified back.**

```
# Sessions are looked up before the expiry sweep, not after: the sweep can run
# between the lookup and the read, and a caller holding a swept session sees
# fields zeroed rather than a clean miss. Reordering these reintroduces #4412.
```

That comment survives a reader who thinks the ordering is arbitrary. Compare
`# get the session first` — which restates the line and prevents nothing.

Don't narrate the fix (`# fixed null check here`), don't date-stamp it, don't sign it —
version control has all of that. If the project uses `docs-prose-compaction`, the same
test applies: cut anything the reader gets for free.

**The strongest form of this comment is a test.** A comment asks the next person not to
break the invariant; a test stops them. Where the constraint can be expressed as an
assertion, prefer that — and name the test after the behavior, not the ticket:
`test_expired_session_rejected_not_treated_as_anonymous` beats `test_bug_4412`.

## In the commit message

Write the **cause and the symptom**, not the change. The diff already shows the change.

```
Reject expired sessions instead of falling through to anonymous

getSession returned null for expired sessions and unknown ones alike, and
requireAuth treated null as "not logged in" — so an expired session silently
became an anonymous request instead of a 401. Users saw an unexplained loss
of permissions mid-session rather than a re-login prompt.

Returns an explicit Expired result so the two cases are distinguishable at
the call site; the other three callers of getSession were checked and handle
it correctly.

Fixes #4412.
```

That message answers the questions a future bisect actually asks: what was broken, how
did it present, why this fix. `"Added null check"` answers none of them.

## In the tracker

The record of the investigation itself, which does not belong in the code:

- **What the symptom was**, precisely, including what was misleading about it
- **How to reproduce it** — the minimized reproduction, not the original report
- **What you eliminated**, and how. This is the highest-value part and the most-skipped:
  it is what stops the next investigator from re-walking your dead ends.
- **The cause**, stated as a mechanism
- **What remains unknown** — anything you couldn't explain but worked around
- **Any deliberate band-aid**, with the real cause named and a link to the follow-up

## How did it get here?

Separate from "what was the cause" is "what let it reach production" — and it has a
different answer. The cause is about the code; this is about the process that shipped it.
Answering it prevents the *next, different* bug, which is the only kind of prevention that
compounds.

Ask what would have caught this earlier, and be specific about the stage:

- **A test** — was there a gap in coverage, or did a test exist and assert the wrong
  thing? "Covered but the assertion was on the mock" is a more useful finding than "no
  test", and points at a different fix. (`testing-discipline` if the project uses it.)
- **A type or schema** — could the bad state have been unrepresentable? This is the
  altitude-3 question from `fix.md`, asked backward.
- **Review** — was it visible in the diff and missed, or invisible because the defect was
  in the interaction between two changes that were each fine? The second is not a review
  failure and shouldn't be recorded as one.
- **A local signal** — would a lint rule, assertion, or CI check have caught it? Cheapest
  class of answer, and the most frequently available.
- **Nothing reasonable** — a legitimate answer. Some defects need production data,
  real concurrency, or a specific device. Say so, rather than inventing a process
  improvement to have one.

Record the answer in the tracker with the rest. Keep it about the gap, not the person:
"the integration test stubbed the client so the retry path was never exercised" is
actionable; "insufficient review" is not, and it makes people defensive enough to stop
writing these down at all.

**One occurrence is a data point, not a mandate.** The value of this question is
cumulative — a recurring answer across several bugs is a real signal about where the
process is thin, while any single answer rarely justifies changing how the team works.
Note it and move on; don't propose a new checklist because of one defect.

## When there is no cause to report

Investigations end inconclusively: it stopped reproducing, the cause was outside your
system, it was real but you couldn't isolate it in the time available. **Document that
honestly rather than quietly.** A recorded dead end is worth real time to whoever picks
it up next.

Record what was observed, what was ruled out (with evidence), what instrumentation is now
in place to catch the next occurrence, and what you'd try next. "Could not reproduce
after 500 runs; added correlation-id logging around the retry path" is a genuinely useful
artifact. Closing silently is not.

Resist the urge to close an intermittent bug because it stopped appearing. It stopping is
weak evidence — see `intermittent.md`.

## What this stage produces

- A comment where the fix depends on something non-obvious, or a test that enforces it
- A commit message naming the cause and the symptom
- An investigation record including the dead ends and anything left unknown
- An answer to what would have caught this earlier — including "nothing reasonable"
- No orphaned band-aids: every deferred fix has a live, linked follow-up
