---
name: debugging-discipline
description: >
  Language- and framework-agnostic debugging discipline. Covers the four stages of
  working a defect — discover (reproduce, narrow, trace to the origin), verify
  (prove the cause by controlling it, before any fix), fix (repair the cause at the
  right altitude, with the decision to hand off to an implementation skill), and
  document (what the next person needs that the diff won't tell them). Includes
  when a "fix" is a band-aid, how to judge whether a cause is a one-off or an
  instance of a class, and when the tool reporting the bug is itself the bug. Use
  when investigating any defect, crash, test failure, regression, flaky test, or
  unexplained behavior — and before proposing a fix for one.
metadata:
  domain: swe
  scope: investigation, implementation
  output-format: analysis, code
---

# Debugging Discipline

Debugging is the work of turning "something is wrong" into a named cause you can
control, and only then into a change. It is an investigation, not an edit: the
output of most of this skill is *knowledge*, and the diff comes last and is often
small.

This skill is language- and framework-agnostic. Examples are short pseudocode or
drawn from real incidents; apply them in whatever stack the project uses.

## When to Use This Skill

- Any defect, crash, exception, or wrong output
- A test that fails, or one that fails only sometimes
- A regression — it worked before and doesn't now
- Behavior nobody can explain, even if nothing is visibly broken yet
- A reported bug you are about to fix (start here, not at the fix)
- A fix that didn't hold, or a bug that came back

**When NOT to use this skill:** implementing new behavior that has never worked
(that is development, not debugging — the code isn't deviating from a known-good
state), or a failure whose cause is already established and only needs the repair.

## The Four Stages

Debugging moves through four stages. They are ordered because each one's output is
the next one's input — you cannot verify a cause you haven't found, and you cannot
fix one you haven't verified.

```
DISCOVER  — reproduce it, narrow it, trace it to where it originates
VERIFY    — prove that thing is the cause, by controlling it
FIX       — repair the cause at the right altitude
DOCUMENT  — record what the diff cannot say
```

The stages are not equal in size. Discover and verify are most of the work and most
of this skill. Fix is often a few lines, and is usually the point where you hand off
to an implementation skill (see **Stage 3**). Document is short but is the stage most
often skipped, and the one that decides whether the next person repeats the
investigation.

**The ordering rule that matters:** do not change code to make a symptom go away
before you can name the cause. A change that stops the symptom is not evidence that
you found the cause — it is evidence that you perturbed the system. Those are
different things, and only one of them holds up under load, on another machine, or
next month.

| Stage | Module | Load When |
|-------|--------|-----------|
| Discover | `modules/discover.md` | Reproducing, narrowing, bisecting, tracing to origin, instrumenting |
| Verify | `modules/verify.md` | Confirming a candidate cause; distinguishing correlation from cause |
| Fix | `modules/fix.md` | Choosing the altitude of the repair; one-off vs. class of bug; how much prevention it earns; detection for next time; band-aids |
| Document | `modules/document.md` | Writing the finding up; what to leave in code vs. commit vs. tracker; what would have caught it earlier |
| Non-reproducing and intermittent bugs | `modules/intermittent.md` | It fails one run in twenty; flaky tests; race conditions; heisenbugs |
| The tool is the bug | `modules/tooling-false-positives.md` | The error comes from a validator, linter, sanitizer, profiler, or test harness |

Not every defect needs every module. A stack trace with an obvious null at the top
needs the discover/verify loop and little else. Load the module the situation calls
for.

## Stage 1 — Discover

**Goal: a reliable reproduction, narrowed to the smallest trigger, traced back to
where the bad state originates.**

Three things, in order:

1. **Reproduce it.** A defect you cannot trigger on demand is one you cannot verify a
   fix for. Establish exact steps, inputs, and environment. If it won't reproduce
   reliably, that is itself a major finding about its nature — go to
   `modules/intermittent.md` rather than proceeding on a single observation.
2. **Narrow it.** Cut the reproduction down until every remaining element is load-bearing:
   smaller input, fewer steps, fewer components. Bisect across whatever dimension is
   available — input size, commit history, config, feature flags. Each halving is worth
   more than an hour of reading.
3. **Trace it to the origin.** The place the error *surfaces* is rarely the place it
   *originates*. Follow the bad value backward — who passed it, who produced it — until
   you reach the point where correct input became incorrect output. That point is the
   cause; everything between it and the crash is propagation.

Read the error text completely before theorizing — including the parts that look like
boilerplate. Stack traces, error codes, and validator messages frequently name the
answer, and skimming them is the single most common way to spend an hour on a
five-minute bug.

See `modules/discover.md` for the techniques: bisection, backward tracing,
instrumenting a multi-component boundary, and reading a trace.

## Stage 2 — Verify

**Goal: evidence that the thing you found is the cause, not a bystander.**

A candidate cause is a hypothesis until you can control the symptom with it. The test
is a two-way one, and most bad diagnoses fail the second half:

```
Can I make the bug appear on demand by introducing this condition?     → necessary
Can I make it disappear on demand by removing this condition?          → sufficient
```

One direction alone is weak evidence. Plenty of changes make a symptom vanish without
touching the cause — adding a delay, reordering initialization, disabling a feature
that merely exercises the real defect.

State the hypothesis explicitly before testing it, in a form that could be wrong: *"the
cache returns a stale entry because the invalidation runs before the write commits."*
A hypothesis you can't state precisely is not one you can test — it's a feeling, and
feelings are confirmed by every experiment.

Change one thing at a time. Bundled changes that fix the problem leave you not knowing
which one mattered, which means you have not actually finished the investigation and
will carry an unnecessary change forward forever.

**When several fixes have failed, question the shape of the problem rather than trying
another.** A sequence of plausible fixes that each half-work, or that each move the
symptom somewhere new, is not bad luck — it is a signal that the real cause sits above
the level you're working at, in the architecture or a shared assumption. Say so, and
re-open the diagnosis rather than continuing to patch.

See `modules/verify.md` for controlled-experiment technique and the common ways
correlation masquerades as cause.

## Stage 3 — Fix

**Goal: repair the cause, at the right altitude, without dragging unrelated work along.**

Two questions decide the shape of the fix, and both come before writing it.

**First: is this one bug, or one instance of a class?** Look at the shape of the repair
you are about to make. If it is "add the missing entry to the list," "handle this one
extra case," or "add this command to the set that gets patched" — ask what else belongs
in that list and isn't there. A fix that enumerates instances is a symptom fix when the
enumeration itself is the defect. This is the single most common way a bug returns under
a new ticket number.

**Second: at what altitude does this belong?** The cause you traced to might be fixable
at the origin, at the boundary that should have rejected the bad value, or at the design
level that made the bad state representable at all. Prefer the origin. Where the same
bad state can arrive by several paths, a validation at the boundary is worth adding
*in addition*, not instead.

How far up that ladder to climb is a proportionality judgment, not a default: weigh it on
blast radius, how silently the bug fails, and whether this is a recurrence. A serious or
silent failure also raises the question of whether the *next* occurrence would be noticed
at all — an assertion at the origin or an alert on the real condition is often worth more
than the fix itself. Most bugs need neither; state which you chose and why.

Then write the fix — and this is usually where this skill hands off:

- **`testing-discipline`** (if the project uses it) — for the reproduction test. Write
  the test that fails against the current code *before* the fix, so it tests the bug
  rather than enshrining whatever the fix happened to do. This is that skill's Prove-It
  pattern, and it is the verification step of this stage.
- **`safe-refactor`** (if the project uses it) — when the fix requires restructuring
  first. Do the restructure as its own change with the tests green, then fix the bug.
  Never inside one commit.
- **`code-smell-audit`** (if the project uses it) — when the cause turns out to be a
  recognized anti-pattern (a silent fallback, a duplicated source of truth, a delay
  standing in for synchronization), both for the fix pattern and to find the other
  instances.

Without those skills present, the rules still hold standalone: reproduction test first,
one change, don't bundle a refactor into a bug fix.

A band-aid is sometimes the correct call — under an outage, or when the real fix is
large and the risk is not. What makes it legitimate is naming it as one: say what the
real cause is, why you're deferring it, and leave the record. An undocumented band-aid
is indistinguishable from a wrong diagnosis, and the next person will treat it as
settled.

See `modules/fix.md` for altitude selection, the one-off-vs-class test, and how to land
a deliberate band-aid.

## Stage 4 — Document

**Goal: the next person who meets this does not repeat the investigation.**

The diff shows what changed. It cannot show what you ruled out, why the obvious fix was
wrong, or which invariant the code now depends on. That is what to write down, and the
rule for placement is how long it stays true:

- **In the code** — the non-obvious constraint the fix depends on. Not "what this line
  does"; the reason it cannot be simplified back. A comment here earns its place by
  stopping someone from undoing the fix.
- **In the commit message** — the cause, the evidence, and the symptom it produced, so
  the bisect that lands here in two years explains itself.
- **In the tracker / incident record** — the investigation: what you eliminated, the
  dead ends, what remains unknown, and any deliberate band-aid with its real cause.

Write the cause, not just the change. *"Added null check"* tells the next reader
nothing. *"Session lookup returns null for expired tokens; caller assumed it only
returned null for unknown ones"* tells them the actual defect and lets them find the
other callers making the same assumption.

Record one thing beyond the cause: **what would have caught this earlier.** That is a
separate question with a different answer — a test gap, a type that could have made the
state unrepresentable, a missing check, or honestly nothing reasonable. One answer proves
little, but the same answer recurring across several bugs is the clearest signal you get
about where the process is thin. Keep it about the gap, not the person.

If the investigation ended without a definite cause, document that honestly — what was
observed, what was ruled out, what instrumentation is now in place. A recorded dead end
is worth real time to the next investigator; a silent one costs them the whole search
again.

See `modules/document.md` for what each destination should contain.

## Relationship to Other Skills

This skill is self-sufficient — it needs no other skill present. The references below
are optional composition: when a project *also* uses the named skill, they fit together;
when it doesn't, ignore the reference.

- **`testing-discipline`** — owns the reproduction test that proves the fix, and the
  shaping of the suite the bisect runs against. This skill decides *what* to test
  (the named cause); that skill decides how to write it well.
- **`code-smell-audit`** — scans code for patterns that *will* cause defects. This skill
  works a defect that already exists. They meet at the fix: an audit finding is a bug
  that hasn't happened, and a debugged cause is often an audit pattern that did.
- **`safe-refactor`** — how to restructure safely when the fix needs structural work
  first. Keep the restructure and the fix as separate changes.

## Verification Checklist

- [ ] The bug was reproduced before any code changed
- [ ] The reproduction was narrowed — every remaining step is load-bearing
- [ ] The cause was traced to where the bad state originates, not where it surfaced
- [ ] The cause can be stated in one sentence, specifically enough to be wrong
- [ ] The symptom was controlled in both directions — made to appear *and* disappear
- [ ] The fix addresses the cause, not the symptom, and its altitude was chosen deliberately
- [ ] It was asked whether this is one bug or one instance of a class
- [ ] How much prevention the bug earned was judged deliberately, not defaulted to
- [ ] *If the failure is silent, expensive, or intermittent:* the next occurrence will be
      detected by an assertion or alert, not by a user
- [ ] A reproduction test existed and failed before the fix, and passes after
- [ ] The full suite is green — no regressions introduced
- [ ] No refactor, cleanup, or unrelated improvement rode along in the fix
- [ ] Instrumentation added during the investigation was removed or made permanent deliberately
- [ ] The cause — not just the change — is recorded where it will be found again
- [ ] What would have caught this earlier was asked and recorded
- [ ] *If a band-aid was landed:* it is labeled as one, with the real cause named
