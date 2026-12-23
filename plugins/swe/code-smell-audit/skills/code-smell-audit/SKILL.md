---
name: code-smell-audit
description: >
  Code smell audit and refactoring skill. Scans a codebase (or specified files)
  for silent fallbacks, dead code, missing guards, hardcoded external names,
  order-dependent behavior, duplicated sources of truth, timing band-aids over
  race conditions, fire-and-forget async calls, deferred work that outlives its
  target, unserialized async read-modify-write, identity keys that collide or
  change between loads, one bad item failing a whole batch,
  success reported before a write is final, and other reliability anti-patterns. Produces a prioritized findings table, then
  fixes what the user approves. Invoke with /code-smell-audit.
---

Perform a focused reliability audit of the current codebase (or files the user names).
Do not refactor style, rename things, or change logic beyond what is needed to fix each
finding. Match existing code style exactly.

## Audit checklist

Work through each category below. For each finding, record:
- **File:line** — exact location
- **Severity** — High / Medium / Low (see definitions)
- **Pattern** — which smell (use the names below)
- **What goes wrong** — the failure mode, not just the smell name
- **Suggested fix** — one-line description

Present findings as a markdown table, grouped by severity. After the table, ask the
user which findings to fix before touching any code.

---

### 1. Silent fallbacks (High)

Code that substitutes a default value when an external lookup returns nothing, instead
of raising. The caller receives plausible-looking data and continues, propagating the
bad state far from the source.

Look for:
- `x or "default_string"` / `x or 0` / `x or []` after an API/DB call result
- Functions that `return ""` / `return None` / `return some_const` on lookup failure
  when callers depend on the value being real
- `getattr(obj, "field", "fallback")` on objects from external systems
- `except Exception: return default` swallowing lookup errors
- Conditional branches where the else arm silently skips required work

**Fix pattern:** raise a `ValueError` (or domain-appropriate exception) with a message
that names the missing object and the query used to find it.

#### When the fallback gets written back

Check whether any later path saves the fallback value to the source it failed to read.
If it does, a recoverable read error becomes permanent data loss: the damaged but
salvageable original is overwritten with the empty default on the next save.

```ts
async function readIndex(): Promise<VaultIndex> {
  try {
    return JSON.parse(await readTextFile(INDEX_PATH))
  } catch {
    return { folders: [], notePaths: {} }   // a corrupt file reads as an empty index...
  }
}
// ...and the next writeIndex(index) replaces the corrupt file with the empty one.
```

Tell "absent" apart from "unreadable". A missing file returning an empty default is often
correct (first run). A file that exists but fails to parse is not: raise, and never write
over a file you could not read. Say in the finding that the fallback is persisted, and
fix it ahead of other High findings.

The fallback can also sit inside a decoder, with no `catch` or default to spot. A lenient
read swaps what it can't represent for a placeholder and reports success, and the next save
makes the swap permanent:

```ts
const text = new TextDecoder().decode(bytes)   // bytes that aren't UTF-8 become U+FFFD
// ...the user edits one word, and the save writes the U+FFFD characters over the original
```

Look for the same thing in `errors="replace"` / `errors="ignore"`, `from_utf8_lossy`, file
helpers that decode leniently by default, and parsers that drop fields they don't know. It
matters where the result is written back; for display only, it is usually fine. Decode
strictly (`{ fatal: true }`, `errors="strict"`) and treat a failure as unreadable, or keep
the original bytes and fields and write those back.

---

### 2. Missing None guards before attribute access (High)

External API calls that return `None` on miss, followed immediately by attribute access
without a None check. Produces an `AttributeError` with no context about what was
missing or why.

Look for:
- `result = api.get(...)` followed by `result.field` without `if result is None`
- Chained access like `obj.nested.field` where `nested` comes from an external call
- `for item in api.filter(...)` where the iterable could be None rather than empty

**Fix pattern:** add an explicit `if x is None: raise ValueError(f"<Object> not found: {query!r}")`
immediately after the lookup, before any attribute access.

---

### 3. Hardcoded external names (Medium)

String literals that must match names in an external system (database, API, config) exactly.
A rename in the external system silently breaks the code — often returning None rather
than an error.

Look for:
- String literals passed directly to `.get(name=...)` / `.filter(name=...)`
- Interface names, role slugs, tag slugs, group names, VlanGroup names embedded as
  string constants in business logic
- Magic strings repeated in multiple files (drift risk if one is updated and another isn't)

**Fix pattern:** prefer tag/slug-based discovery over name-based lookup where the API
supports it. If a name must be used, centralise it as a named constant at module level
and add a comment explaining the external coupling. Do not invent an abstraction — one
constant per coupling is enough.

---

### 4. Dead code — unused results (Low)

A call whose return value is never used. Wastes a round-trip and misleads readers into
thinking the result matters.

Look for:
- `result = expensive_call(...)` where `result` is never read afterward
- `_ = api.get(...)` or bare `api.get(...)` where the return value is silently dropped
- Variables assigned inside a branch and never referenced outside it

**Fix pattern:** delete the call entirely if the side-effect is not needed. If the call
is needed for its side-effect, add a comment explaining why.

---

### 5. Wrong return-type on partial failure (High)

A function whose docstring or type annotation says it returns `X`, but on certain failure
paths it silently returns `None`, `""`, or a different type. Callers written against the
declared type will crash or misbehave.

Look for:
- Functions annotated `-> str` that have `return None` paths
- Functions annotated `-> list[X]` that return `None` instead of `[]`
- Functions annotated `-> SomeDataclass` that return a partially-populated instance
  when a required field could not be resolved

**Fix pattern:** either make the return type honestly nullable (`-> str | None`) and
handle None at every call site, or raise on the failure path instead of returning a
wrong-typed value.

---

### 6. Type-narrowing bypass (Medium)

Code that checks a value for None or a sentinel, then passes the unchecked value into
a call that assumes it is non-None.

Look for:
- `if x: use(x.field)` where `x` could be a non-None falsy value (empty string, 0)
  and the intent was a None check
- `x and x.field or default` — short-circuits but leaves the type ambiguous
- `assert x is not None` in production code (hides a real validation gap)

**Fix pattern:** use explicit `if x is None` / `if x is not None` rather than truthiness
checks when the value comes from an external system.

---

### 7. Exception swallowing (High)

A `try/except` that catches a broad exception class and either silences it entirely or
converts it to a silent default.

Look for:
- `except Exception: pass`
- `except Exception: return None` / `return {}`
- `except (TypeError, AttributeError, KeyError): continue` inside a loop that
  processes external data

**Fix pattern:** catch only the specific exception you expect. Log or re-raise
unexpected exceptions. If None is a valid return, make that explicit in the type and
document why.

#### Implicit swallowing: fire-and-forget async calls

No `try` or `except` appears anywhere, yet the error is still lost. An async call whose
promise (or task, or future) nobody awaits, returns, or attaches a handler to drops its
failure on the floor, while the code around it carries on as if it succeeded. A search
for `catch` finds nothing to flag.

```ts
function renameFolder(folder: Folder, name: string) {
  setFolders((fs) => fs.map((f) => (f.id === folder.id ? { ...f, name } : f)))  // UI shows it done
  adapter.saveFolder({ ...folder, name })   // a rejection here reaches no one
}
```

Look for:
- A promise-returning call used as a bare statement: no `await`, `return`, or `.catch`
- `void someAsyncCall()`
- Async callbacks passed to something that ignores their result: `setTimeout(async () => ...)`,
  event handlers, `array.forEach(async ...)`
- `asyncio.create_task(...)` or `go func()` whose result or error is never collected

**Fix pattern:** await the call at a level that can tell the user, or attach a handler
that reports the failure with context (what was being saved). A handler that only logs to
a console nobody reads is the same swallowing in a new place. In TypeScript, the
`@typescript-eslint/no-floating-promises` rule finds these mechanically.

---

### 8. No-op wrapper — identity logic dressed up as work (Medium)

A function (or block) whose branches all collapse to the same trivial result the caller
could get directly, but whose name, comment, or type signature claims it does something
meaningful. The ceremony impersonates logic: a reader trusts the name and assumes a
guard, a transform, or a side effect is happening when nothing is.

The canonical shape is an identity function — every path returns its own input unchanged:

```
// returnRowErrorOnTxFailure returns the error from in-transaction work so the row
// fails and processing does not continue.
func returnRowErrorOnTxFailure(err error) error {
    if err == nil {
        return nil
    }
    return err
}
```

Both branches return `err` (when `err` is nil, `err` *is* nil) — the whole function is
`return err`. The comment promises control-flow significance the code does not provide.

Look for:
- Functions where every `return`/branch yields the input unchanged (`return err`,
  `return x`, `if v: return v else: return v`)
- A wrapper that only forwards its argument with no added context, validation, logging,
  or transformation
- A name or comment asserting behavior ("ensures…", "so that…", "guards against…") that
  the body does not actually implement
- Conditionals whose arms produce identical results (`if c: return a else: return a`)

**Fix pattern:** delete the wrapper and use the value directly at the call sites. If the
wrapper was *meant* to do something (add context to the error, log, validate), make it
actually do that — e.g. wrap with `fmt.Errorf("tx failed: %w", err)` — so the name
becomes true. Never keep a no-op whose only output is a misleading name.

---

### 9. Order-dependent behavior over an unordered collection (High)

Code whose *result* depends on the order in which items are processed, but which iterates
a collection with no guaranteed order — a hash map/set, a query without `ORDER BY`, a
parallel reduce, filesystem listing, or an event-handler list built in registration
order. It works on the author's machine because the order happens to be stable there,
then silently produces a different result under a different runtime, dataset size, or
platform. The same failure class covers unseeded randomness used where a reproducible
sequence is needed.

The tell is that reordering the inputs would change the output, yet nothing pins the order:

```python
# Applies discounts by iterating a dict — insertion order is not the domain order.
for rule in discount_rules.values():   # order is incidental, not intended
    price = rule.apply(price)          # non-commutative: order changes the result
```

If `discount_rules` were built differently, `price` would differ — with no error.

Look for:
- Iteration over a `set`/`dict`/hash map where the loop body accumulates, mutates shared
  state, or emits output in that order
- A DB query feeding ordered output or "first match" logic with no `ORDER BY`
- Reductions/merges of results gathered concurrently (thread pool, `Promise.all`,
  goroutines) where combination is not commutative
- "First one wins" / "last one wins" resolution over an unordered source
- `random(...)` / `shuffle(...)` without a seed in code that must reproduce (tests,
  simulations, fixtures) — see the fuzz/property-testing note in the testing skill

**Fix pattern:** sort explicitly by a stable, meaningful key at the point of iteration
(`sorted(rules, key=...)`, `ORDER BY`), or use an ordered container if insertion order
*is* the intended contract — and say so in a comment. For randomness that must repeat,
thread an explicit seed through. The test: if reordering the input can change the output,
the order must be pinned deliberately, not inherited by accident.

---

### 10. Duplicated source of truth that can silently drift (Medium)

The same fact — an enum value, a route path, a config key, a type's field list, a status
name — is written out by hand in two or more places that must stay in agreement, with
nothing enforcing it. When one copy is updated and the others aren't, the mismatch does
not fail loudly; it produces a subtle wrong-mapping bug far from either edit site.

```
// Declared here…
enum ComponentType { Bleed, Poison, /* ... */ };

// …and the name repeated by hand there — update one, forget the other, silent drift.
REGISTER_COMPONENT(Bleed, "bleed");   // string "bleed" must match the enum, but nothing checks
```

Look for:
- A name/value duplicated across an enum and a lookup table, a constant and a string key,
  a type and its (de)serializer, a route constant and its handler registration
- Parallel lists that must line up by position or by name across files
- "Add a new X in three places" steps in a README or comment — a standing drift hazard
- Copy-pasted blocks that encode the same fact, where updating one but not the rest breaks
  a mapping rather than raising an error

**Fix pattern:** make one place the source of truth and derive the rest — generate the
table from the enum (codegen/build step), read the key from the single constant, drive
(de)serialization from the type. Where full derivation is overkill, add a compile-time or
startup assertion that the copies agree, so drift fails loudly instead of silently. Don't
add a heavy abstraction for a single pair — a check that they match may be enough.

#### Across a boundary, where the compiler can't check

The examples above live in one language, so at least a compile-time or startup assertion can
catch drift. The harder case is when the two copies sit on opposite sides of a boundary that
shares no symbols — CPU and GPU, client and server, app code and DB schema, host and wasm,
migration and ORM model. Neither side can see the other's declarations, so agreement has to
come from a shared header included by both, a generated file with one authoring source, or a
test that reads both sides (below). Treat a hand-written literal that must match a value on the
other side of such a boundary as higher severity than an in-language duplicate — the usual
safety net is unavailable, and the failure is silently reading the wrong slot rather than
erroring.

A common shape is a **positional index into an externally-defined slot** — a raw integer or
offset that is correct only by convention:

```hlsl
Texture2D<float4> albedo_texture   = ResourceDescriptorHeap[64];
Texture2D<float4> normal_texture   = ResourceDescriptorHeap[65];
Texture2D<float>  ao_texture       = ResourceDescriptorHeap[69];   // matches CPU-side binding by convention only
```

Insert a texture on the CPU side and every number below it means something else — with no
error, just wrong pixels. The same shape appears as `row[7]`, `match.group(2)`,
`sys.argv[3]`, tuple-index unpacking, fixed byte offsets into a packed struct, and column
indices into a query result.

Note that the ergonomic API is often the unsafe one: `ResourceDescriptorHeap[64]` is the
shortest thing to write, so raw indices are the path of least resistance and accumulate
fastest in new or unfamiliar code. A cluster of bare literals indexing the same external
registry is the tell.

**Fix pattern:** name the slots once on the authoring side — an enum or constant block in a
shared header, or a generated binding table — and index with the name on both sides. Where
neither side can include a shared file, generate both from one source. If the count or
layout is what must agree, assert it where the boundary is crossed (a startup check that the
binding table length matches) so drift fails loudly on the first run rather than silently.

For one or two values, a test is usually enough and much cheaper than code generation: read
the other side's source or config as text, extract the value, and compare it with the value
on this side.

```ts
const rust = readFileSync('src-tauri/src/paths.rs', 'utf8')
const theirs = rust.match(/const CACHE_DIR: &str = "(.*)";/)?.[1]
expect(theirs).toBe(CACHE_DIR)   // also fails if the constant was moved or renamed
```

The test must fail when it can't find the value, or a rename turns it into a check of
nothing. Change one side to see it fail before trusting it.

**Before collapsing the copies, diff them — the drift may have already happened.** This
smell is *reported* as "these should agree", but by the time it is found they often already
disagree, and the fix silently picks a winner. Enumerate every copy and compare the actual
values first. If they match, the consolidation is a pure refactor. If they don't, the
disagreement is a **behavior question that must be answered before any code moves** — which
value is correct, and what changes at the call sites now reading the other one? Answer it
explicitly (and record why), then consolidate. Never let the choice fall out of whichever
copy you happened to open first, and never assume the majority is right: the odd one out is
sometimes the copy someone deliberately fixed. Note this in the finding itself when the
copies differ — it raises the severity, because a live inconsistency is not the same as a
maintenance hazard.

---

### 11. Delay as synchronization — a timing band-aid over an ordering bug (High)

An arbitrary time or frame delay inserted so a bug "goes away": `setTimeout(fn, 0)`, wait
one frame before acting, `sleep()` then retry, yield a coroutine once, `queueMicrotask`,
`requestAnimationFrame` used to defer logic (not paint). The delay does not *fix* the
underlying ordering or lifecycle problem — it just reorders two operations often enough
that the race stops reproducing on the author's machine. Under load, on slower hardware,
or with different scheduling it comes back, now harder to debug because the trigger is
timing-dependent.

The tell is that no one can explain *why that specific delay* is correct — only that the
symptom disappears with it and returns without it. The canonical case: opening a dropdown
on the same frame as the click that opened it, where the still-active "click outside"
immediately dismisses it — so a one-frame delay is added instead of ordering the events.

```js
// The dropdown dismisses itself because the opening click is still "active & outside".
// "Fix": wait a frame so the click has cleared. Works until it doesn't.
onClick = () => setTimeout(() => openDropdown(), 0);   // why 0? why a frame? nobody knows
```

Look for:
- `setTimeout(..., 0)` / `setTimeout(..., 1)` / tiny hardcoded delays whose comment (if any)
  says "so that…", "to let X finish", "otherwise it breaks"
- Waiting one or more frames (`requestAnimationFrame`, `yield return null`, coroutine yield,
  `process.nextTick`, `queueMicrotask`) before running *logic* that has an ordering
  dependency — as opposed to deferring *paint*
- `sleep`/`delay` then retry, or a poll loop, standing in for waiting on an actual signal
- A magic delay that was tuned by trial and error until the flake stopped

**Fix pattern:** fix the ordering, don't hide it. Make the dependency explicit — establish
the correct sequence (handle the triggering event before building the state that observes
it), consume/capture the event so a later observer doesn't re-handle it, or gate on the
real readiness signal (a callback, promise, "mounted"/"first frame" flag, or observer)
instead of a guessed interval. If an element must ignore input on the frame it appears,
encode that lifecycle rule explicitly rather than delaying its creation. A *single*
deferral with a comment that explains the precise ordering guarantee it provides can be
legitimate; a tuned magic delay with no such explanation is the smell. (For the
React/DOM-layout-specific instance of this — chained rAF to guess at layout timing — see
the `react-best-practices` skill.)

---

### 12. Lookup-miss conflated with "not loaded yet" (High)

A derived value is computed by looking a key up in a map/dict built from an async
source (a second query, a join, a cache). The lookup's "not found" result (`undefined`/
`None`/absent key) is used as the *only* signal for "the source hasn't loaded yet" —
but a real, resolved-empty answer (the key legitimately has zero/no matches) produces
the exact same "not found" result. The two states are indistinguishable at the read
site, so a genuinely-resolved-to-nothing case is stuck forever looking like it's still
loading (or, in the opposite direction, treated as data before the source has arrived).

The tell: the "loading" check and the "value" check are the same expression — there is
no separate signal for "has the source itself resolved."

```ts
// countsByBuildingId is a Map built once its source query resolves. A building with
// zero matches (never inserted into the map) reads as `undefined` from `.get()` —
// identical to "map hasn't loaded yet." Its skeleton/spinner never clears.
switchCount: countsByBuildingId?.get(building.id),
```

Look for:
- `map.get(key)` / `dict.get(key)` / `record[key]` used directly as a "pending" or
  "loaded" signal, where the map is itself the product of an async fetch
- A `pending`/`isLoading` predicate defined as `value === undefined` where `value` comes
  from a lookup that can also legitimately miss
- Client-side joins (React Query, GraphQL resolvers assembled in multiple round trips)
  where a joined field defaults via `map.get(id) ?? fallback` unconditionally, instead of
  branching on whether the *source itself* has arrived
- Caches/memoized maps where "key absent" is overloaded to mean both "not computed yet"
  and "computed, no result"

**Fix pattern:** gate on the source's own loaded/undefined state first (`if (!map) return
undefined /* still loading */`), and only fall back to a real default (`?? 0`, `?? null`)
once the source has resolved. The two states — "source not ready" and "source ready, no
match" — must be checked independently, never inferred from the same `.get()` call.

---

### 13. Deferred work outlives its target (High)

A timer, debounce, retry, in-flight request, or subscription is scheduled for an entity,
and the entity is deleted, renamed, closed, or swapped out before the work runs. When it
runs, it acts on the old entity anyway: a debounced save writes a deleted record back, a
late response fills a view that now shows something else, a retry recreates what the user
removed. Unlike #11, the delay itself is legitimate. The bug is that nothing cancels it
when its target goes away.

```ts
const saveTimers = new Map<string, ReturnType<typeof setTimeout>>()

function scheduleSave(note: Note) {
  clearTimeout(saveTimers.get(note.id))
  saveTimers.set(note.id, setTimeout(() => adapter.saveNote(note), 300))
}

function deleteNote(id: string) {
  setNotes((ns) => ns.filter((n) => n.id !== id))
  adapter.deleteNote(id)   // a save scheduled in the last 300 ms still fires and writes it back
}
```

Look for:
- A map or set of timers, handles, or controllers keyed by entity id, and an end-of-life
  path (delete, rename, close, unmount) that never touches it
- Debounced or throttled writes, and retries, keyed to something the user can delete
- `.then` callbacks on a request that write into state for an entity that may be gone by
  the time the response arrives
- Listeners or subscriptions added on create and never removed on teardown
- Work tied to a whole context that can switch (account, workspace, open folder) and
  still running after the switch

Check every path that ends the entity's life, not just the obvious one. Cascading deletes
(deleting a folder deletes its notes) and context switches are the paths most often missed.

**Fix pattern:** cancel the pending work where the entity's life ends: clear the timer,
abort the request (`AbortController`), unsubscribe. Put the cancellation in the one
function every end-of-life path goes through, so cascades get it for free. Where the work
cannot be cancelled, have the callback check that its target still exists (or that a
generation counter has not moved) before it writes anything.

---

### 14. Unserialized async read-modify-write (High)

An async function reads shared state, awaits, and then writes state based on what it read.
Another call on the same state can run during the await, so the write is based on a stale
read: one call's change overwrites the other's, an entry is removed while another call is
halfway through adding it, or two writes of the same file finish out of order and the
older snapshot wins. Single-threaded runtimes (JavaScript, Python asyncio) hide this,
because every line looks atomic. Every `await` is a point where other code can run.

```ts
async function saveNote(note: Note) {
  const path = notePath(note, index)         // reads shared state
  await mkdir(dirname(path))                 // other calls run here...
  await writeTextFile(path, serialize(note)) // ...and here
  index.notePaths[note.id] = path            // writes a path computed before a folder rename ran
  await writeIndex(index)                    // two of these in flight can land out of order
}
```

Look for:
- Module or closure state read before an `await` and written after it
- Async functions on the same resource that can be called while another is still running:
  from an unawaited caller, a timer, a UI event, a file watcher
- More than one write of the same file or record in flight at once
- Cleanup passes that judge state halfway through another call's operation ("drop index
  entries whose file does not exist yet")

**Fix pattern:** run every mutation of the shared resource through one queue owned by the
module that owns the resource, so each call starts after the previous one finishes and
sees its result. Where it fits, move the read and the write together so no `await` sits
between them.

```ts
let queue: Promise<unknown> = Promise.resolve()

function serialized<T>(op: () => Promise<T>): Promise<T> {
  const run = queue.then(op)
  queue = run.catch(() => {})   // one failed call must not block every later one
  return run
}
```

The caller still receives `run`, failure included, so the queue does not swallow errors.
Do not scatter per-function locks: two locks on one resource bring back the interleaving
between them.

---

### 15. Identity keys that collide or change between loads (High)

The key that identifies a record is either not unique (two records get the same key and
silently share one storage slot) or not stable (the same record gets a different key on
each load, so anything that referred to it breaks). The first loses or merges data. The
second breaks references and leaves orphaned entries behind. Neither raises an error.

```ts
// Not unique: two notes titled "Untitled" in one folder both map to Untitled.md.
// Saving the second overwrites the first; deleting either deletes both.
const path = `${folderDir}/${note.title}.md`

// Not stable: a file without a stored id gets a new random one on every load.
const id = meta.id ?? crypto.randomUUID()
```

Look for:
- File paths, storage keys, cache keys, or URL slugs built from a user-editable or
  non-unique field (title, name, label), with no collision check where records are
  created or renamed
- "Create" paths that save immediately under a default name ("Untitled", "New item")
- Ids generated at load time (random, counter, timestamp) for records whose identity must
  survive a restart, and that are never saved back
- Ids taken from a record's position in a list
- Keys compared case-sensitively when the storage is not: `Note.md` and `note.md` are one
  file on Windows and default macOS filesystems

**Fix pattern:** decide what identifies the record, then enforce it where keys are made:
pick a free name on create (`Untitled 2`), refuse a rename that collides, or key storage
on something unique. For stability, persist a generated id, or derive the key from
something that does not change between loads. Compare keys under the same case and
normalization rules as the storage that holds them.

---

### 16. One bad item fails the whole batch (High)

A loop or a `Promise.all` handles many independent items from outside the program (files,
rows, messages, API results), and an error on any one rejects them all. One locked file and
nothing opens. The caller sees an error about a single item, or a generic one that doesn't
say which.

```ts
// One unreadable file, and the user can't open any of their documents
const docs = await Promise.all(paths.map(async (p) => parse(await readTextFile(p))))
```

The quick repair is as bad. `catch { continue }` lets the rest load, but the item vanishes
without a word, and later code can take "couldn't read it" for "it was deleted": a sync
removes its remote copy, or a cleanup drops its metadata.

Look for:
- `Promise.all`, or a loop with no error handling per item, over data the program doesn't
  control
- A `catch` in such a loop that skips the item without recording it (see #7)
- A comparison of the previous list with the latest scan that treats every missing item as
  deleted, when the scan can also leave out what it failed to read
- Startup or import code, where one bad item locks the user out of everything else

It is not a smell when the items only make sense together, such as the steps of a
transaction or the parts of one document. There, failing as a whole is correct.

**Fix pattern:** catch errors per item and return both lists: what loaded, and what failed
with its name and reason. Show the failures to whoever can act on them. Keep "unreadable"
apart from "gone" in every later step, so only an item confirmed missing counts as deleted.
Still fail the whole operation when its source can't be read, such as the folder itself:
an empty result there would look like real data.

---

### 17. Success reported before the write is final (High)

A write goes through several steps (accepted, buffered, committed), and the code reports
success after an early one. If a later step fails, the user has already been told the data
is saved, and nothing raises an error. Unlike #7, the code does await something and handle
its errors. It awaits the wrong event.

```ts
// Resolves when the request succeeds. The transaction can still abort after that, for
// example when the disk is full, and the write is undone.
const t = db.transaction('notes', 'readwrite')
const req = t.objectStore('notes').put(note)
await new Promise((resolve, reject) => {
  req.onsuccess = resolve
  req.onerror = () => reject(req.error)
})
```

Look for:
- IndexedDB code that waits for a request's `onsuccess` and never for the transaction's
  `oncomplete`
- "Saved" returned or shown inside a database transaction, before the commit
- An ignored error from closing or flushing a file that was written to, such as Go's
  `defer f.Close()`, or a stream treated as done after `write()` instead of `finish`
- A message counted as sent once it is in a local buffer, before the broker confirms it
- Two functions on the same store that wait for different events. One of them is often wrong

**Fix pattern:** find the step after which the system promises to keep the write, and report
success only then: the transaction's `oncomplete`, the commit, a checked `close()`, the
broker's acknowledgement. Pass a failure at that step to the caller. If waiting is too slow,
say "saving" instead of "saved". Forcing data to the physical disk (`fsync`) is a further
step, needed only where losing the last writes in a power cut matters.

To test it, make the write fail after the early step has succeeded, for example by aborting
the transaction in the request's success handler. A test that fails the request itself
passes with the bug in place.

---

## Severity definitions

| Severity | Meaning |
|----------|---------|
| High | Can produce wrong data delivered to the caller, or an uncontrolled crash with no context |
| Medium | Creates maintenance risk or future breakage but does not currently corrupt data |
| Low | Wasted work or misleading code; no current failure risk |

---

## After presenting findings

1. Show the findings table.
2. Ask: "Which findings should I fix? (e.g. 'all High', 'items 1 3 5', 'skip dead code')"
3. Fix only what the user approves — one finding at a time, show the diff.
4. Do not touch adjacent code, formatting, or naming unless the fix requires it.
