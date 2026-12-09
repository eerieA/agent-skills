# Fix

You have a verified cause. This stage decides the *shape* of the repair — which is a
design decision, and usually a more consequential one than the code that implements it.

## Is this one bug, or one instance of a class?

Ask before writing the fix, because the answer changes what you write.

**The tell is the shape of the repair.** When the fix is any of these, stop and look wider:

- Adding a missing entry to a list, registry, switch, or lookup table
- Handling one more case in a chain that already handles several
- Adding a null check where three sibling call sites don't have one
- Special-casing a type, command, format, or platform

Each of these repairs *an instance*. If the enumeration is what's wrong — incomplete by
construction, maintained by hand, with nothing enforcing that it covers its domain — then
completing it once fixes today's report and guarantees tomorrow's.

The question to answer explicitly: **what else belongs in this list and isn't there?**
Go look. Enumerate the domain — all the commands taking that flag, all the call sites of
that function, all the subclasses, all the enum members — and compare against what the
list covers. That comparison is the real finding.

### The recurrence signal

**A bug that is "the same as #123 but with X" is evidence about the previous fix, not a
new bug.** Treat a recurrence as a re-opening of the earlier diagnosis: that fix
addressed an instance and the class stayed open.

A real example, from Vulkan's validation layers ([Vulkan-ValidationLayers#13040][issue]).
GPU-assisted validation internally adds storage-buffer usage to index and indirect
buffers so its own validation shaders can read them — but it didn't correspondingly
adjust the address-command flags that must agree with that usage. So it reported a
violation of a rule that only its own modification had broken, against application code
that was correct.

The first report was fixed by adding the affected command to the list of places that get
patched. Then the same false positive appeared on a different command, and the reporter
named the actual scope in the first sentence: *all* commands taking those flags are
affected. The maintainer's response to the second report — *"this exposed my attempt in
the other PR was a bad band-aid"* — is the recurrence signal being read correctly.

Three things generalize out of that:

- **The reporter often states the general case on day one, and the ticket narrows it to
  the reproduction.** Re-read the original report before fixing; the generalization is
  frequently already sitting there in a sentence nobody actioned.
- **The eventual real fix removed the need rather than tracking it.** The intermediate
  proposal was to record which usages had been injected so every consumer could learn to
  ignore them — a correct-but-spreading fix, requiring every current and future reader to
  cooperate. The better fix was to stop injecting the usage at all and access the buffer
  by device address instead. When a fix's shape is "and everyone who touches this must
  now account for it," check whether the thing being accounted for can be eliminated.
- **The band-aid was landed deliberately and labeled.** The short-term fix suppressed the
  error for users while keeping it visible to the layer's own self-validation, the
  tradeoff was stated plainly, and the issue was left open *for the real fix* rather than
  closed as resolved. That is how to do it (see below).

[issue]: https://github.com/KhronosGroup/Vulkan-ValidationLayers/issues/13040

## At what altitude does the fix belong?

The traced cause can usually be addressed at more than one level. Prefer the lowest one
that actually prevents the bad state:

1. **At the origin** — stop the bad value from being produced. The default choice: it
   fixes every consumer at once, including ones that don't exist yet.
2. **At the boundary** — reject the bad value where it enters a subsystem. Right when the
   origin is outside your control (external input, third-party, another team's service),
   or when several origins can produce the same bad state.
3. **At the design** — make the bad state unrepresentable: a type that can't hold it, an
   API that can't express it, a single source of truth that can't disagree with itself.
   The most durable and the most expensive; justified when the same bug keeps arriving in
   new costumes.
4. **At the symptom** — handle the bad value at the point of failure. Almost always
   wrong on its own. Legitimate only as a *deliberate* band-aid, or as defense-in-depth
   *in addition* to a real fix.

Adding validation at a boundary is worth doing *alongside* an origin fix when the same
bad state can arrive by several paths — a second layer that makes the class of bug
loud instead of silent. That is different from fixing only at the boundary and calling
it done.

**Where the fix goes is not necessarily where the symptom was, and the noisiest file is
rarely the right one.** A fix scattered across five call sites where one origin would do
is a sign the altitude is too low.

### How much prevention this bug earns

Climbing the ladder costs more the higher you go, and not every defect justifies the
climb. Altitude 3 — redesigning the type so the state can't exist — is the right answer
for a bug class that has burned you three times and the wrong answer for a one-line
display glitch in a feature being deprecated next quarter.

Weigh it on what a recurrence would actually cost:

- **Blast radius** — silent data corruption, money, or safety justifies the structural
  fix on the first occurrence. A cosmetic defect does not.
- **Detectability** — a bug that fails loudly the moment it happens is cheap to meet
  again. One that corrupts quietly and surfaces weeks later is worth preventing
  structurally, because you will pay the investigation cost again in full.
- **Recurrence history** — the second occurrence is the signal. The same bug in new
  costumes means the previous altitude was too low; that is the evidence for climbing.
- **Remaining lifetime** — code being deleted or rewritten soon doesn't earn structural
  work. Say that explicitly rather than leaving it implied.

Under-investing is the common failure, but over-investing is real: a type redesign
shipped for a trivial bug is its own risk, and it spends the credibility you need the
next time you argue for one. State which level you chose and why in the commit — a
deliberate "fixed at the origin; the design-level fix isn't worth it for this" is a
decision, and the next person meeting the bug can read it and disagree with evidence.

## Will the next occurrence be noticed?

A fix stops this instance. It does not tell you whether the same failure returns through
a path you didn't fix, in a form nobody watches. Before closing, ask how you would find
out — and note that the honest answer is often "a user tells us," which is the thing to
change.

Where the failure mode is serious enough to warrant it:

- **Assert the invariant in code**, at the origin, where violating it is cheap to detect.
  A fix plus an assertion converts a silent wrong answer into a loud one — the difference
  between the next investigation taking an hour and taking a week.
- **Add the alert, not just the log line.** A metric on the error path that nobody has a
  threshold on is not detection. If the condition is worth knowing about, something must
  page or report on it.
- **Prefer detecting the cause over the symptom.** Alert on the invariant breaking, not
  on the downstream crash — the same reasoning as the altitude ladder.
- **Keep useful investigation instrumentation** deliberately, per `discover.md`. Some of
  what you added to find this is worth promoting to permanent; decide explicitly rather
  than deleting it all by reflex or leaving it all behind as debris.

This is proportional in the same way as the altitude choice — most bugs need none of it.
Reach for it when the failure is silent, expensive, or intermittent.

## Writing the fix

**The reproduction test comes first — before the fix, failing for the right reason.**
This is the verification of the whole investigation: a test written after the fix tends
to enshrine whatever the fix happened to do, rather than describe the bug. If the project
uses `testing-discipline`, this is its Prove-It pattern and that skill owns how to shape
the test well.

Then:

- **One change.** The fix for the verified cause, and nothing else.
- **No bundled cleanup.** The unrelated improvement you noticed during the investigation
  is a separate commit. Bundling it means a revert of the fix reverts the cleanup, and a
  bisect that lands here can't tell which part broke something. If the fix *requires*
  restructuring first, do the restructure as its own green-tested change (`safe-refactor`
  if the project uses it), then fix the bug.
- **Check the siblings.** If the cause was a pattern, the same pattern elsewhere is a
  bug that hasn't been reported yet. Fix them in the same change only if they are
  genuinely the same fix; otherwise file them. (`code-smell-audit` if the project uses
  it — a verified cause frequently turns out to be one of its named patterns, and it
  carries the fix pattern and the search.)
- **Remove the instrumentation** added during discovery, or promote it to permanent
  logging on purpose. Don't leave debris.
- **Run the full suite.** The fix is not done because the reproduction passes.

## Landing a deliberate band-aid

Sometimes the correct call is a temporary fix: an outage is running, the real fix is
large, the risk window matters more than the elegance. A band-aid is a legitimate
engineering decision — what makes it legitimate is that it is labeled as one.

Required, every time:

- **Name the real cause** in the comment and the commit, not just the workaround
- **Say why it was deferred** — risk, scope, timing, a dependency you don't control
- **Leave the record open.** A tracker item for the real fix, referenced from the code.
  Closing the ticket because the symptom stopped is how a band-aid becomes permanent
  architecture.
- **Say what it doesn't cover** — the conditions under which it will fail anyway

An undocumented band-aid is indistinguishable from a wrong diagnosis. The next person
finds working code, assumes it's the considered solution, and builds on it.

## What this stage produces

- A failing-then-passing reproduction test
- A fix at a deliberately chosen altitude, addressing the cause
- An answered question about whether other instances of the class exist
- A judgment, stated, about how much prevention this bug earned
- A green suite, and no unrelated changes riding along
