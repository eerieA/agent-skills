# Patterns, and what forces them

Ten patterns that recur in software products. They are filed by the pressure that justifies
each one, because the pressure is what transfers. An industry only tells you which pressures
are likely.

## How to use this

1. Do steps 1 and 2 of `design.md` first: the context, and what forces the decision.
2. Find that pressure in the table. If it isn't there, you may not need a pattern.
3. **Point to the pressure in this project**: a requirement, a measurement, or something that has
   already gone wrong. "We are building a finance app" isn't evidence. "Support has to explain
   any balance from last year" is.
4. Try the entry's *simpler first* option. Move up only when you can say what it fails to do.
5. Apply the pattern to the part under pressure, not the whole system.

If the project already uses one of these, follow its version rather than the textbook's.

| Pressure | Pattern | Often found in |
|---|---|---|
| Every change must be explained later | 1. Append-only ledger | Finance, billing, stock control |
| Doing something twice causes harm | 2. Idempotent operations | Payments, bookings, webhooks |
| A change here must also reach another system | 3. Outbox | Integrations, order handling |
| Users must be able to undo anything | 4. Document model with command history | Image, 3D, audio, video and text editors |
| Outsiders need to extend it | 5. Plugin host | Creation tools, code editors, shop platforms |
| Many rules, moderate load, a growing team | 6. Modular monolith | Business management software |
| Customers must never see each other's data | 7. Tenant isolation | Business software sold as a service |
| Work waits on people or takes days | 8. Explicit workflow states | Approvals, claims, onboarding, publishing |
| It must work without a network | 9. Local-first with sync | Notes, field work, mobile, design tools |
| Slow work, or far more reads than writes | 10. Background jobs and precomputed reads | Media processing, feeds, shops, reports |

## 1. Append-only ledger

**What it is.** Record each change as a new entry that is never edited. Correct a mistake with a
reversing entry. In a double-entry ledger, the entries in each transaction also sum to zero, so
money can move but not appear or vanish.

**Why there.** People must be able to explain any balance, and an edited row destroys the
explanation.

**Costs.** Current values have to be computed or cached, and a cached balance needs checking
against the entries. Personal data that must be erasable shouldn't sit in entries that can't be
changed.

**Simpler first.** Ordinary tables with an audit log written in the same transaction. That
answers "who changed this, and when" for most business software.

**Don't confuse it with event sourcing**, which makes a stream of events the source of truth and
rebuilds all state from it. That adds event versioning, replay and separate read models, and is
expensive to adopt or leave. A ledger table needs none of it.

## 2. Idempotent operations

**What it is.** Doing the same operation twice has the same effect as doing it once. The caller
sends a unique key with each intended action and reuses it on every retry. The receiver records
the key with the result, and returns that result if the key comes back.

**Why there.** When a connection drops after a request, the caller can't tell whether it worked.
Retrying risks a second charge, and not retrying risks none.

**Costs.** Keys must be stored, given a lifetime, and checked against the original request. The
key and the effect have to be saved together, or a crash between them brings the problem back.

**Simpler first.** Make the operation naturally repeatable: "set status to paid" instead of "add
a payment", or a unique constraint on something the business already numbers.

**Skip it** for reads, and for actions where a duplicate is harmless and easy to spot.

## 3. Outbox

**What it is.** When a change must be saved *and* announced to another system, save the message
in an outbox table in the same transaction as the change. A separate process sends it and
retries until it succeeds.

**Why there.** Saving and then sending are two writes with a gap between them. A crash in the
gap leaves the two systems disagreeing, with nothing to show it.

**Costs.** Another process to run and watch, a delay before the other side knows, and messages
that can arrive more than once, so receivers need pattern 2.

**Simpler first.** Keep both parts in one database and one transaction. Or run a regular check
that finds and repairs differences, if a delay is acceptable.

**Skip it** when losing a message now and then does no harm, as with usage statistics.

## 4. Document model with command history

**What it is.** The document is a data structure that knows nothing about the screen. Every edit
goes through one path, as a command or transaction that can be reversed. Views draw from the
document and never hold their own version of it.

**Why there.** Undo has to cover everything, and one missed action makes users distrust all of
it. The same document also appears in several views at once: canvas, layers, timeline, inspector.

**Costs.** Every feature must use the one path. Someone has to decide what counts as one step (a
drag is one undo, not two hundred), what isn't undoable, such as zoom, and how much history fits
in memory.

**Simpler first.** Keep snapshots of the whole state. For small documents this is less code and
harder to get wrong. Immutable structures that share unchanged parts extend its reach.

**Skip it** for forms and records. A "restore previous version" button is usually enough.

## 5. Plugin host

**What it is.** The core offers a small, documented, stable API, and extensions can use only that.
Often they run in a separate process or sandbox.

**Why there.** Professionals have workflows the core team will never build, and extensions become
a reason to stay. Isolation keeps a bad extension from taking down the user's work, and hiding
the internals leaves the core free to change.

**Costs.** The API is a promise to strangers: changing it breaks code you can't see. It also
needs permissions, versioning, documentation and support.

**Simpler first.** Configuration, templates, import and export, or a scripting command. Build a
few of your own features against an internal API before opening it to others.

**Skip it** until real outsiders are asking. An API designed without users exposes the wrong things.

## 6. Modular monolith

**What it is.** One application and one deployment, divided into modules by business area. Each
module owns its data, and others use it only through its public functions. A check in the build
enforces this.

**Why there.** The difficulty is in the number of rules, not the traffic. One deployment keeps
transactions and debugging simple, and the module lines keep teams out of each other's way.

**Costs.** Boundaries need enforcing, because nothing physical stops a shortcut. Everything is
deployed together, and one module's memory leak is everyone's.

**Simpler first.** For a small team, a well-organised application with folders by feature.

**Move to separate services** when a specific module needs its own scaling, release schedule,
security boundary or team, and move that module only. Boundaries drawn at the start are often
wrong, and are far cheaper to move inside one codebase.

## 7. Tenant isolation

**What it is.** Every piece of data belongs to a customer, and the system enforces that in one
place instead of in every query. The options run from shared tables with a tenant column, through
a schema or database each, to a separate deployment each.

**Why there.** Showing one customer another's data is among the worst failures such a product can
have, and one forgotten filter is enough to cause it.

**Costs.** More separation costs more to run and to upgrade. Less separation relies on software to
hold the line, and lets one heavy customer slow down the rest.

**Simpler first.** Shared tables, with the tenant taken from the signed-in session (never from the
request), a filter applied by the data layer or by database row rules, and a test that tries to
cross the line. Give a customer their own database when a contract or their size calls for it.

**Go with it:** permission checks on the server, for every request, denied unless allowed. Cover
search, exports, counts and background jobs too, which are easy to forget.

**Skip it** for software with one customer per installation.

## 8. Explicit workflow states

**What it is.** A named set of states and the moves allowed between them, defined in one place:
draft, submitted, approved, paid. Each move records who made it and when.

**Why there.** The process *is* the product, it changes often, and people ask "why is this stuck?"

**Costs.** Items already in progress when the rules change need a plan. So do steps that never
finish.

**Simpler first.** One status column and one function that makes every move. This covers most
approval processes. Scattered flags such as `isApproved` and `isSent` don't, because they allow
combinations that mean nothing.

**Move to a workflow engine** when processes run for days across several systems, with timers,
retries and steps that must be undone. Undoing isn't automatic: someone writes each reversing
step, and those can fail too.

## 9. Local-first with sync

**What it is.** The app reads and writes a copy on the device, so it is fast and works offline.
Syncing happens in the background.

**Why there.** The network can't be relied on, or waiting for it would spoil the work, or users
want to own their files.

**Costs.** Two devices can change the same thing, so every kind of data needs a rule for that.
Old app versions keep syncing old formats. Permission changes and deletions arrive late.

**Simpler first.** Local files with no sync of your own. Or an online app that keeps unsent
changes and retries.

**Choose the conflict rule by what losing an edit costs:**

- *Last write wins, per field*: simple, and enough when people rarely edit the same field. It
  needs something to decide the order, usually a server.
- *Ask the user*: right for whole documents that rarely conflict.
- *Merging data types (CRDTs) or operational transforms*: for people typing in the same text at
  once. Use an established library.

**Skip it** when the answer must be right at that moment for everyone, such as the last seat on a
flight. A device can show a copy, but one place has to decide.

## 10. Background jobs and precomputed reads

Two answers to "this is too slow to do while the user waits".

**Background jobs.** Accept the request, put the work on a queue, and let a worker do it. Use for
video encoding, imports, exports, email and slow outside services. *Costs:* the user needs
progress and failure messages, jobs can run twice (pattern 2), and jobs that keep failing need
somewhere to go. *Simpler first:* a jobs table in the database you already have.

**Precomputed reads.** Store an answer that is read far more often than it changes: a cache, a
summary table, a search index. *Costs:* it can be out of date, and something must refresh it.
*Simpler first:* fix the query or add an index, and measure again. State how old an answer may be
before choosing how to store it.

**Skip both** until a measurement shows the slow part. Never use a cached value to make a decision
that must be exact, such as whether there is enough money.

## Combining them

Real products use several, each in its own area. An invoicing service might be a modular
monolith (6) with tenant isolation (7), workflow states for approvals (8), a ledger for money (1),
and idempotent calls to a payment provider (2). Its settings page needs none of them.

Add them one at a time, when each pressure appears. Two are costly to add late, so decide early
whether you will need them: **tenant isolation**, because every table and query is affected, and
**undo**, because every edit is. Idempotency keys belong in the first version of anything that
moves money.

## Warning signs

- The reason given is an industry, a famous company, or "best practice"
- Nobody can say what would go wrong without it
- The simpler option was never tried or costed
- It is applied everywhere because it is needed somewhere
- The team can't say how they would debug it when it fails
