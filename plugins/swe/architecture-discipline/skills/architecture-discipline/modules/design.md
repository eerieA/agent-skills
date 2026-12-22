# Design: deciding where things go

For placing a responsibility, choosing a boundary, or reviewing a structural change.

## 1. Write down the context

A few lines, from the code and the user, that the decision depends on:

- Who uses it, how many at once, and how many people maintain it
- Processes, machines and networks involved
- How much data, and what happens if some is lost or wrong
- What outside this codebase reads or writes the same data

These settle more arguments than principles do. "Everything fits in memory" rules out a cache
layer; "another program edits these files" rules out trusting what you read a minute ago.

Ask the user only when the answer would change the decision. Otherwise state the assumption
and continue.

## 2. Name the driver

What forces this decision?

- **A feature**: something the system must do
- **A quality**: speed, durability, security, testability, ease of change
- **A constraint**: a platform limit, a fixed file format, an API someone else owns

If it is a quality, write it as something that can be checked. "Reliable" can't be.

> The process is killed during a save. On the next start, every record holds either its old
> or its new content, and none is truncated.

A design that can't meet the scenario has to change. A scenario nobody could test isn't a
requirement yet. If there is no driver, there may be no decision to make: say so.

If the driver is a common one, such as undo, offline use, retries that must not repeat, or
keeping customers apart, see `patterns.md` for the usual answer and the simpler thing to try first.

## 3. Give each part one responsibility

For each part involved, write what it does in one sentence and what it must not do. The second
half does most of the work: "never touches the database" can be checked in review, "handles
orders" can't.

Signs that a responsibility is in the wrong part:

- The sentence needs "and" between unrelated things
- The same rule is worked out in two places, *and* both must change together
- Testing a rule means mocking something the rule doesn't care about
- A change to one feature regularly touches the same distant files

Two pieces of code that look alike but change for different reasons should stay apart.
Duplication costs less than sharing the wrong abstraction.

## 4. Place state and logic

**State.** Stop at the first match:

1. Must it survive a restart, or be shared? Then it lives in the system's store of record, and
   everything else holds a copy that can be rebuilt.
2. Can it be computed from other state? Compute it. If it has to be cached, deleting the cache
   must lose only speed, or a convenience you have named.
3. Is it a setting? Put it with the other settings.
4. Is it needed by only one part, for a moment? Keep it local to that part.

Two places that both claim to be the truth will disagree. Name one, and call the others copies.

**Logic.** Decisions go low, input and output go high:

- A rule about the domain is a pure function: data in, answer out, tested without mocks.
- A sequence of steps (load, decide, save, notify) belongs to a coordinator that calls the
  rules and does the I/O.
- Translation to a file format, table or API belongs to an adapter at the edge.
- Display and input belong to the interface, which shows decisions rather than making them.

## 5. Question every connection

For each new arrow between two parts:

- Which one knows about the other? Could it point the other way?
- Is it a function call, another process, the network, or a shared file?
- How much data, and how often? One call per item is fine in memory and slow over a network.
- What happens if the other side is slow, fails, or answers twice?
- What else can run between the request and the answer? (Step 6)
- Can the other side change on its own? (Step 7)

Dependencies should run one way, towards the parts that change least. A cycle usually means a
missing part, or a responsibility on the wrong side.

## 6. Check what can overlap

Overlap doesn't need threads. In single-threaded code, anything can run during a wait: another
save, a delete, an event, a switch to a different project. For each wait or timer, ask *what did I
read before this, and is it still true after it?*

- **Put writes to the same thing in one queue**, along with reads that need a settled answer. One
  queue for everything is the simplest version, and often fast enough. Between processes, use the
  shared store's own transactions or version checks: a queue in memory protects only one process.
- **Give pending work an owner.** A delayed save belongs to the record it will save. Whatever
  deletes, renames or closes that record must also cancel the save or finish it first.
- **Finish before leaving.** A save delayed by half a second loses half a second of work on exit,
  unless closing waits for it.
- **Wait for the event, not the clock.** If B needs A, B waits for A. A delay that is "long enough"
  fails on a slower machine.
- **Handle every result.** An operation nobody waits for fails without anyone knowing.
- **Decide what a failure leaves behind.** If the screen already shows the change and the save
  fails, either undo it or mark it unsaved. Don't let the two disagree silently.
- **Copy inputs before the first wait** if the operation needs them as they were when it started.

To test this, use a fake whose operations finish when the test says so, then force the bad order:
delete a record while its save is waiting, and check that it doesn't come back.

## 7. Treat shared data as someone else's too

This applies when anything outside this code can change the data: another program, a second copy
of this one, a sync tool, another service, or a person with an editor.

- **The format is an agreement.** You can't change it alone, even if you wrote it first.
- **Preserve what you don't recognise.** Unknown fields, comments, ordering and line endings should
  survive a load and a save. Change only what the user changed.
- **Compare before overwriting.** Remember the version you read, and check it is still there when
  you write. If it isn't, that is a conflict.
- **Never settle a conflict silently.** Merge if there is a safe rule, otherwise ask.
- **Don't guess.** If two things match, treat it as ambiguous. A wrong guess damages data quietly.
- **Expect notifications to be late, repeated or missing**, and to include your own writes. Use one
  as a hint to look again, and compare what you find with what you have.
- **Keep a half-finished write from being read.** Write to a temporary file and rename it over the
  original, or use a transaction. Order steps so that a crash leaves a duplicate, never a gap.
- **Show what can't be read.** A missing or damaged source must look like an error, not like
  empty data.

## 8. Decide whether a boundary earns its cost

An interface, layer or service costs a file to open and a concept to learn, forever. Add one
when at least one of these is true today:

- There are two real implementations
- A test needs to replace what is behind it
- It crosses a process, a language, a network, or a team
- It contains something you don't control and expect to change

"We might swap the database later" isn't on the list. Put the calls in one module, which is
most of the benefit, and add the interface when the second case arrives.

When you do add one, write down what it promises beyond its types: what happens on conflict,
what is preserved, which errors it can raise. Run the same tests against every implementation.

## 9. Record it

Record a decision when it changes a boundary, a contract or a stored format, or would be costly
to reverse. Use the project's own format, or this one:

```markdown
**Decision:** what we do, in a sentence or two
**Context:** the driver from step 2
**Alternatives:** each option, and why it lost
**Consequences:** what gets easier, what gets harder, what is now ruled out
```

The alternatives matter most later on. Without them, someone will propose the losing option
again in good faith.

## Anti-patterns

| Name | How to spot it | Instead |
|---|---|---|
| Two sources of truth | The same fact is saved in two places, and neither is called a copy | Name the owner, and make the other disposable |
| Silent fallback | An error is caught and an empty or default value returned | Let it surface: "failed to load" and "nothing there" are different answers |
| Delay as coordination | A sleep or timer so that something else can finish | Wait for that thing |
| Orphaned work | A timer, save or event handler outlives what it was for | Give it an owner that cancels it |
| Fire and forget | An operation's result is never looked at | Wait for it, or send failures somewhere visible |
| Leaking platform | File paths, SQL or HTTP codes far from the edge | Translate in the adapter |
| Rules in the interface | A screen or route decides something about the domain | Move the decision to a pure function |
| Speculative layer | An interface, option or event bus with one use | Call the code directly until the second use |
| Hidden global | Shared state that any module can read or change | Pass it in from where the program is put together |
| Dumping ground | `utils`, `helpers` or `common` keeps growing | Name modules after what they are about |
| Distributed monolith | Services that must be released together, or share tables | Merge them, or fix the boundary |
| Pattern by reputation | The reason given is another company's scale | Go back to the driver |

A match is a reason to look closer. A cache is a second copy on purpose, and some fallbacks are
the right behaviour. Report one only if you can say what goes wrong.

## When reviewing a change

Report only what is wrong, with the file and line:

1. Did a part gain a responsibility outside its sentence?
2. Does any new dependency run against the established direction?
3. Does each new wait, timer or event hold up against step 6?
4. Does each write to shared data hold up against step 7?
5. Does the change introduce an anti-pattern from the table?
6. Did a boundary, contract or format change without a record?

If the existing structure works and the change fits it, follow it, even where you would have
chosen differently.
