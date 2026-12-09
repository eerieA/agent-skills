# Discover

Turning "something is wrong" into "this specific thing, triggered this specific way,
originating here." Nothing in this stage changes production code.

## Read the error completely first

Before any theory, read every line of the error output — including the parts that look
like framework boilerplate. Error text routinely contains the answer: the offending
value, the file and line, the constraint violated, sometimes the fix. Skimming it is the
most common way to turn a five-minute bug into an hour.

For a stack trace specifically:

- **The top frame is where it surfaced**, which is usually not where it originates.
- **Scan down for the first frame you own.** Framework frames above it describe the
  mechanism; your frame describes the mistake.
- **Note what is absent.** A trace that doesn't pass through the function you assumed
  ran is telling you your model of the control flow is wrong.
- **Read the whole chain on wrapped errors** — the outermost message is often the least
  specific one.

## Reproduce it

A defect you cannot trigger on demand cannot be verified as fixed. Establish:

- Exact steps or inputs that trigger it
- Whether it happens every time or sometimes (if sometimes → `intermittent.md`)
- The environment: version, platform, config, data state, concurrency
- What is *different* about the failing case versus a working one

**If it only reproduces in one environment, that difference is a lead, not an obstacle.**
Prod-but-not-local means the cause is in what differs: data volume, real latency,
concurrency, config, permissions, a version skew.

**For a regression, the reproduction includes the last known-good point.** "Worked in
v2.3, broken in v2.4" converts the search from reading code to bisecting commits, which
is mechanical and fast.

## Narrow it

Cut the reproduction down until nothing left can be removed. Each element you eliminate
removes a region of the search space; each one that survives is load-bearing and tells
you something.

- **Shrink the input.** Halve the data, the file, the request, the config. On structured
  input, delete subtrees. The minimal input that still fails often names the cause on
  its own.
- **Shrink the path.** Remove steps, disable features, cut middleware, stub components.
- **Bisect the history.** `git bisect` when there is a known-good commit — it is
  logarithmic and requires no understanding of the code. Automate the check with
  `git bisect run <script>` when the test is scriptable.
- **Bisect the configuration.** When it works in one config and not another, halve the
  difference repeatedly rather than reasoning about which setting matters.
- **Bisect the data.** When one record in a million fails, split the set.

Bisection beats reading when you can test a midpoint cheaply. Reading beats bisection
when each test is expensive or the history is not clean. Prefer bisection when in doubt —
it is mechanical and it cannot be fooled by a convincing but wrong mental model.

## Trace it to the origin

The error surfaces where bad state is *used*. It originates where bad state is *created*.
Work backward:

```
1. What value is wrong at the point of failure?
2. Who supplied that value?
3. Was it already wrong when supplied, or corrupted here?
4. If already wrong — repeat from step 2 at that caller.
5. Stop at the first point where correct input produced incorrect output.
```

That stopping point is the cause. Everything downstream is propagation, and fixing any
of it is a symptom fix.

Two things commonly end a trace early and shouldn't:

- **A default value.** When a lookup miss silently becomes `0`, `""`, or `null`, the
  trace appears to originate at a legitimate assignment. Ask whether that default was
  *chosen* for this case or *fallen into*.
- **A boundary you don't own.** A wrong value from a library or service is still traceable
  to what you passed it, or to a version/contract mismatch. "It's their bug" is a
  conclusion to reach at the end, not a place to stop looking. (If the tool reporting the
  error is the suspect, see `tooling-false-positives.md`.)

## Instrument when tracing runs out

When the chain crosses processes, threads, or services and you cannot follow it by
reading, add temporary instrumentation — one pass, designed to *localize*, not to fix.

**Log at every boundary the data crosses**, both what enters and what leaves:

```
[stage] entering  handler: id=<id> payload=<shape> config=<relevant keys>
[stage] leaving   handler: id=<id> result=<shape> elapsed=<ms>
```

One run of this tells you which boundary the value was correct at and which one it
wasn't — converting an unbounded search into a bounded one. That is the whole purpose;
resist the urge to also fix things during the instrumentation pass.

Practical notes:

- **Log the thing itself, not a summary.** `len(items)` hides which item is malformed.
- **Include a correlation id** on anything concurrent or distributed, or the lines
  interleave into noise.
- **Write where you will actually see it** — in tests, a suppressed logger means stderr
  instead.
- **Capture a stack at the suspicious operation** when you need to know *who called this*,
  not just that it ran.
- **Delete it, or promote it deliberately.** Instrumentation that was worth adding once
  is sometimes worth keeping permanently — but that is a decision to make explicitly, not
  by leaving debris behind.

## Check what changed

For anything that used to work, the cause is usually in a change. Widen the definition of
change beyond your own commits:

- Your commits, and merges into your branch
- Dependency versions — including transitive ones that moved without a manifest change
- Config, environment variables, feature flags, secrets
- Data — a new record shape, a migration, a nullable column that started being null
- The platform — OS, runtime, driver, browser, hardware
- Time itself — a certificate expiry, a scheduled job, a date-dependent branch, a leap day

## What this stage produces

Before moving to verify, you should have:

- A reliable trigger
- A minimal reproduction
- A specific candidate cause, located at its origin
- A statement of what you believe is happening, specific enough to be proven wrong
