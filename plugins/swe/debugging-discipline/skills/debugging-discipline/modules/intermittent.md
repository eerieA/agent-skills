# Non-Reproducing and Intermittent Bugs

A bug that fails one run in twenty breaks the normal loop: you cannot reproduce on
demand, and you cannot tell a fix from a lucky streak. The work shifts from *finding the
trigger* to *raising the failure rate until it is findable*, and from *observing a fix
work* to *proving a rate changed*.

## First: is it actually intermittent?

"Intermittent" is often a hidden variable you haven't identified. Before treating it as
a race, check whether it is deterministic on a dimension you weren't controlling:

- **Ordering** — does it fail only when another test runs first? Run the suite in the
  failing order, then the file alone. Test pollution is the single most common cause of
  "flaky" tests and it is fully deterministic once the polluter is found.
- **Data** — one record in the set, a specific ID, an empty collection, a unicode name
- **Time** — hour of day, month boundary, DST shift, expiring token, leap day, a cache TTL
- **Environment** — a specific CI runner, core count, available memory, cold vs. warm cache
- **Accumulated state** — only after N iterations, once a pool fills, when a queue backs up

A "flaky" bug that turns out to be "fails when run after the migration test" is a normal
bug with a normal reproduction. Spend real effort here before accepting non-determinism —
this check is cheap and it resolves a large fraction of cases outright.

For test-ordering specifically: bisect the suite. Run the failing test after the first
half of the others, then the quarter that still triggers it, and so on. This converges in
a handful of runs and names the polluter exactly.

## Raise the failure rate

Once it is genuinely non-deterministic, the goal is to make it fail *more often*, which
makes it both findable and verifiable.

- **Run it in a loop.** The simplest and most effective tool. A hundred runs turns 5%
  into near-certainty and gives you a baseline rate to compare against later.
- **Add contention.** Run in parallel, add concurrent load, shrink the thread pool,
  reduce timeouts.
- **Change the timing deliberately.** Insert delays at suspected windows to *widen* the
  race — if the hypothesis is "A can land between B and C," put a sleep between B and C
  and see if it becomes reliable. Making the bug deterministic this way is the strongest
  evidence you will get, and it converts the problem back into a normal one.
- **Vary the scheduling.** Different core counts, CPU pinning, an artificially slow disk,
  a thread-ordering fuzzer if the platform has one.
- **Stress the resource.** If it smells like exhaustion — memory, handles, connections,
  ports — shrink the limit until it fails every time.

**Record the baseline rate before you change anything.** "Fails 3 in 100" is the number
every later claim is measured against; without it, "seems better now" is unfalsifiable.

## Instrument for the next occurrence

When you can't force it, prepare to catch it. Add instrumentation that will make the next
natural occurrence diagnostic instead of just another data point:

- **Log the state you'd want at the moment of failure** — the values, the thread/task id,
  the sequence, the timings
- **Correlation ids** across every component the operation touches, or concurrent logs
  interleave into noise
- **Capture on failure, not continuously** — a ring buffer dumped when the assertion trips
  keeps the cost low and the detail high
- **Assert the invariant early**, where the state first goes bad, rather than waiting for
  the downstream crash. A failure caught at the origin is worth ten caught at the symptom.
- **Keep the artifacts** — CI logs, cores, screenshots, and the seed for anything random

**Anything random must be seeded and the seed logged.** An unreproducible failure caused
by unlogged randomness is a self-inflicted wound; with the seed it is a normal
reproduction. (`testing-discipline` covers this under fuzz and property testing if the
project uses it.)

## The observer problem

Instrumentation changes timing, and timing is the thing under investigation. A bug that
disappears when you add logging has not been fixed — the logging perturbed the window.
Note it as a finding: it is strong evidence for a timing-dependent cause, and it narrows
where the window is.

Prefer low-perturbation observation when possible: sampling rather than per-event logging,
in-memory buffers flushed later rather than synchronous writes, existing platform tracing
rather than added print statements.

## Common causes, in rough order of frequency

- **Test pollution** — shared state, a module-level singleton, a file, a database row, an
  env var left set. Deterministic once ordered.
- **Real races** — unsynchronized shared mutable state, check-then-act, missing await,
  concurrent writes to a map
- **Waiting on time instead of a signal** — a fixed sleep or timeout standing in for
  "when ready." Passes locally, fails on a loaded runner. (This is `code-smell-audit`'s
  "delay as synchronization" pattern if the project uses it.)
- **Order-dependence over an unordered collection** — hash iteration, a query with no
  `ORDER BY`, concurrent results merged non-commutatively. Stable on your machine until
  the dataset or platform changes.
- **Resource exhaustion** — leaks that only bite after N iterations, pool starvation,
  port reuse
- **External dependency variance** — network latency, a rate limit, a retry, a service
  that is eventually consistent
- **Uncontrolled randomness or time** — unseeded RNG, `now()` in a comparison, timezone
  or DST

## Verifying a fix

This is where intermittent bugs punish the normal workflow: a single passing run means
nothing when the failure rate was 5%.

- **Compare against the baseline.** If it failed 3 in 100 before, a clean run of 100 after
  is weak — you need enough runs that the absence is significant. For a 5% rate, ~60 clean
  runs gives roughly 95% confidence it isn't still 5%; a rarer bug needs proportionally
  more.
- **Verify under the amplified conditions**, not just normal ones — the added contention,
  the shrunk pool, the widened window.
- **Confirm the mechanism, not just the rate.** The strongest verification is still the
  one from `verify.md`: force the bad interleaving deliberately and show the fix holds.
  A rate that improved without an explained mechanism may be a timing shift, not a fix.
- **Don't close it on a quiet week.** Intermittent bugs go quiet for reasons unrelated to
  your change — load dropped, a dependency's timing shifted, the data changed.

If you ship a mitigation without a confirmed cause (a retry, a timeout increase), that is
a band-aid: label it as one per `fix.md`, keep the instrumentation in place, and leave
the record open.
