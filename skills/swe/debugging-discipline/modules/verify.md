# Verify

A candidate cause is a hypothesis. This stage turns it into a fact, or kills it — both
are progress, and the second is more common than people expect.

## State the hypothesis so it can be wrong

Write it down before testing, in a form that makes a prediction:

> *"`getSession` returns null for expired tokens as well as unknown ones, and
> `requireAuth` treats both as 'not logged in', so an expired session silently becomes
> an anonymous request instead of a 401."*

Compare with *"something's wrong with session handling"* — that survives every
experiment, which is exactly what makes it useless. A hypothesis that cannot fail cannot
be confirmed either.

A good hypothesis names: the mechanism, the place, and the consequence. If you can't
fill in all three, you are still in `discover.md`.

## Control the symptom in both directions

The test of causation is control. One direction is not enough:

```
Introduce the condition  → the bug appears      (the cause is sufficient)
Remove the condition     → the bug disappears   (the cause is necessary)
```

Only when both hold do you have a cause rather than a correlate.

**The second direction is where bad diagnoses die.** Many changes make a symptom vanish
without touching the cause:

- Adding a delay — reorders a race without fixing it
- Disabling a feature — removes a *trigger* of the defect, not the defect
- Adding a null check — stops the crash, leaves the wrong value flowing
- Reordering initialization — moves the window, doesn't close it
- Upgrading a dependency — may have changed timing rather than fixed anything

All of these "work." None establish cause. The question that separates them: *can I
explain the mechanism by which this condition produces this symptom?* If the answer is
"I don't know, but it stops happening," you have a correlate.

**Where the fix can't be toggled cleanly, force the condition instead.** You can often
prove a cause without a fix at all: if the hypothesis is a race, insert a delay that
makes the losing order *certain* and confirm the symptom becomes deterministic. If it's
a stale cache, write the stale value by hand. Making the bug appear on demand is
frequently easier than making it disappear, and it's the stronger evidence.

## One variable at a time

Change one thing, observe, revert, change the next. It is slower per step and far faster
overall.

Bundled changes that fix the problem leave you unable to say which mattered — so the
investigation is unfinished, the unnecessary changes ship anyway, and one of them may be
carrying its own new bug. When you're tempted to bundle because each cycle is slow, fix
the cycle time first: a faster reproduction is worth building.

Keep a record as you go — hypothesis, experiment, result. Under a long investigation
you will otherwise re-test things you already eliminated, and misremember which
combination produced which result.

## Common ways correlation impersonates cause

- **The last thing you changed.** Strong prior, not proof. Sometimes the change merely
  exposed a latent defect — which makes the change innocent and the defect older than
  the branch.
- **The thing that looks wrong.** Code can be ugly, outdated, or obviously improvable
  and still not be this bug. Resist fixing it during the investigation; note it and move on.
- **The frequent coincidence.** "It always happens on large files" may mean size is the
  trigger, or that large files take a path small ones don't, or simply that they take
  long enough to collide with something else.
- **The fix that worked once.** After an intermittent failure, a single passing run
  proves nothing. See `intermittent.md` for the run counts that do.
- **The environment.** "Only fails in CI" is a clue about the cause, not the cause.
  Something differs there; name it.

## When the evidence contradicts your model

A result that "makes no sense" is the most valuable thing in the stage. It means a
belief you hold about the system is false — and that belief is probably why the bug was
hard.

When this happens, verify the belief directly rather than reasoning past it. Is that
function actually called? Is the deployed build actually this commit? Is that config
actually loaded? Is that test actually running? Assumptions in this category — "obviously
it's doing X" — are load-bearing precisely because nobody checks them.

## When several fixes have failed

Three plausible fixes that each half-worked, or each moved the symptom somewhere new, is
a pattern with a specific meaning: the cause is above the level you are working at. The
individual diagnoses may each have been locally correct while the real problem is a
shared assumption, a structural coupling, or a design that makes the bad state
representable in many places at once.

Stop patching and re-open the diagnosis one level up. Say explicitly that this is what
you're doing and why — and if the conclusion is architectural, that is a decision to
raise rather than to implement quietly inside a bug fix.

## What this stage produces

- A cause you can state in one sentence and demonstrate on demand
- A mechanism — *how* that cause produces that symptom
- Knowledge of what is *not* the cause, recorded so it isn't re-tested
