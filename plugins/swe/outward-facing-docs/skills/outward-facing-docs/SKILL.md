---
name: outward-facing-docs
description: >
  Write and review documents aimed at a reader outside the repo that produced them —
  another team's engineers, an upstream API team, a partner, a client's technical staff.
  Decides what belongs in such a file at all: which facts must be restated because the
  reader cannot see your source, which must be pointed at instead of copied, what baseline
  has to be named before any deviation makes sense, and where the boundary sits between
  describing your own behaviour and asking the other team for something. For a document
  whose reader cannot grep your code, cannot see your conventions, and will act on what
  you wrote without checking it. NOT for internal conventions, architecture docs, or
  code comments, where the reader has the repo in front of them and restating is waste.
  Point it at a draft, a proposed file, or a folder of them. Produces a placement
  decision, a per-claim keep/point/cut verdict, and the structural moves that make the
  document usable by someone who arrives with no context. Composes with
  docs-prose-compaction (what to cut) and ai-tell-audit (how it reads); this skill decides
  what goes in. Invoke with /outward-facing-docs.
metadata:
  domain: writing
  scope: authoring-and-review
  output-format: verdict-table
---

Write documents for readers who cannot see your code. The governing constraint:
**everything the reader needs to act must be in the file, and everything else must be a
pointer — because every sentence you duplicate is one you have to keep true in two
places, and the other place is the one that changes.**

That tension is the whole skill. Internal docs resolve it by pointing at everything: the
reader can open `src/main.tsx`. An outward reader cannot. So the outward doc must
duplicate *something*, and the entire question is **which half**.

## The split: self-contained for the consequence, pointer for the why

Duplicate the **stable** half, point at the **churning** half.

- **What the system does, and what that means for the reader** — restate fully. This is
  what they act on, it changes only when behaviour changes, and a pointer here makes the
  document useless without a second tab.
- **Why we built it that way** — point. Rationale is revised far more often than
  behaviour (a new measurement, a rejected alternative, a changed constraint), and it is
  the half the outside reader does not need in order to act.

The payoff is narrow duplication on the slow-moving axis. The failure mode it prevents is
the outward doc becoming a second copy of your conventions folder, with the two rationales
drifting until a reader is quoting your stale one back at you.

## The four rules

### 1. It owns no facts

Each claim states a behaviour and its consequence for the outside reader, then points at
the file that owns the detail. **When the two disagree, the pointer wins** — say so in the
folder's README, so the outward doc can never become the authority by accident.

This is what makes the document safe to keep. An outward doc that owns facts must be
updated in lockstep with the code by people who are not thinking about it; one that owns
only consequences can drift a little without lying.

### 2. Describe, don't ask

A document that says what you *do* and a document that asks the other team to *change*
something have different lifecycles, and mixing them corrupts both:

| | Describes standing state | Asks for something |
|---|---|---|
| Lifecycle | Updated when behaviour changes | Drains — leaves when resolved |
| Folder reads as | A reference | A to-do list |
| Wrong mixture | An ask nobody closes | A description that sounds like a demand |

Keep them in separate folders and say which is which in both READMEs. If a description
folder accumulates asks, the other team stops treating any of it as settled; if an ask
folder accumulates descriptions, its backlog count stops meaning anything.

End a description document with an explicit disclaimer — *"None of the above is an ask;
open asks live in X"* — because an outside reader's default reading of "here is something
expensive we do" is that you want them to fix it.

### 3. Name the baseline before the deviations

An outward reader assumes everything you document is something you chose. List six
behaviours without a baseline and all six read as your customisations, including the four
that are stock library defaults.

So state, early and explicitly: **what is off-the-shelf, what is configured, and in which
direction.** One row or one sentence is enough. It prevents the most expensive
misreading available to an outside reader — attributing a framework's behaviour to your
team, and then optimising against a decision you never made.

Where the baseline is a well-known library, name it and characterise its *model* rather
than enumerating its settings. The settings are in the library's docs and will rot in
yours; the model is what the reader needs and it does not change between minor versions.

### 4. Audience decides what is free

`docs-prose-compaction`'s recovery test — *would a competent reader who lacked this
sentence be missing anything?* — is evaluated against a different reader here, and the
answer flips for a large class of sentences.

Free to an internal reader, **not** free outward:

- Which library does what (they cannot see your imports)
- That a component renders rather than fetches
- Which of two similarly-named systems you mean
- Your internal vocabulary, project codenames, team-specific shorthand
- Scale assumptions — "several thousand" means nothing without the entity

Still free outward: anything in their own system, their own API's behaviour, their domain
vocabulary. Do not explain the reader's own product to them.

## Structural moves

- **Lead with the reader's stake.** The opening paragraph says what the document changes
  for *them* — load, cost, failure modes, what they can now stop guessing about. Not what
  it is about, and not the history of the file.
- **Inventory documents get a table, and the table comes first.** A document listing N
  behaviours is consulted, not read. Give the whole inventory at a glance, then one
  section per row for the reader who needs depth on one.
- **Every column must add an axis.** A table column that paraphrases the label beside it
  is unfilled, not merely wordy (`docs-prose-compaction` → *label restatement*).
- **Number sections continuously, never per group.** Grouping is for reading order;
  numbers are **addresses** that get quoted in tickets, emails, and other documents. Three
  §1s in one file makes every citation ambiguous. Group with parent headings and let the
  numbering run straight through.
- **Consequences get a non-addressing marker.** *Net effect:*, *Consequence:*, not *For
  you:* (`ai-tell-audit` → C3b).
- **Give examples only to claims that already have one.** An example invented to fill a
  cell is a maintenance liability and an accuracy risk. Anchor each to something that
  exists — a measurement taken, a field shipped, a case observed — and cite it. If no such
  thing exists, the row has no example, and that is a fine outcome.

## Naming the file

Outward filenames are read by people who will never see the folder's other contents, so
the name carries more than it does internally.

- **Name the axis, not the audience.** Audiences change; a folder rename is cheap, a
  file's URL in someone else's ticket is not.
- **Prefer describing over prescribing.** `-behaviour` describes what happens;
  `-policy` claims you decided it. Use `-policy` only where you will honour it as a
  commitment — otherwise a reader holds you to the parts you documented reluctantly.
- **Check the word against your whole future surface.** A name that fits today's traffic
  (`-query-`) may exclude tomorrow's (mutations, subscriptions, webhooks). Pick the term
  that survives the next protocol you add.

## Workflow

1. **Placement first.** Does this belong in an existing folder, a new one, or in the
   internal docs with nothing outward at all? Decide on **lifecycle**: if the file drains
   when resolved it is an ask; if it gets updated forever it is a description. Different
   lifecycles → different folders, even when the subject matter is identical.
2. **State the folder's entry rule** in a README — the two rules above (owns no facts, is
   not an ask), in the project's own voice.
3. **Inventory the claims** before writing prose. For each: behaviour, its consequence
   outward, and which internal file owns the detail. A claim with no owning file is either
   a fact this document is about to own (rule 1 violation — find or write the owner) or
   something you have not verified.
4. **Verify what you assert is stock.** Rule 3 fails badly when wrong. Grep for every
   setting you claim is a default before claiming it.
5. **Draft**, applying the split and the structural moves.
6. **Hand off the prose.** Run `docs-prose-compaction` for what to cut and
   `ai-tell-audit` for how it reads. This skill does not re-teach either.
7. **Re-verify addresses** after any restructure (`docs-prose-compaction` → re-check
   internal addresses).

## Review verdicts

Reviewing an existing outward doc, give each claim one of:

| Verdict | Meaning |
|---|---|
| **Keep whole** | Behaviour or consequence — the reader acts on it |
| **Point** | Rationale, mechanism, or measurement detail — replace with a citation to the owner |
| **Cut** | Recoverable by *this* reader, or internal vocabulary they cannot use |
| **Unowned** | Asserted here with no internal file owning it — rule 1 violation, find the owner |
| **Misplaced** | An ask sitting in a description doc, or vice versa — wrong lifecycle |
| **Unverified** | A claim about what is stock/default that nobody checked |

Present as a table, then apply only what the writer approves.

## What this skill will not do

- Cut prose for length — that is `docs-prose-compaction`, and it has veto rules this
  skill defers to.
- Fix tone or AI tells — that is `ai-tell-audit`.
- Write the asks themselves. A request to another team is a different genre with different
  rules; in this repo those live in `docs/engineering/upstream-reports/` and the project's
  own guidance governs their framing.
- Decide what your team is willing to disclose. Scope of disclosure is a human judgment
  call; this skill assumes the decision is already made.
- Invent examples, numbers, or scale figures to make a document feel concrete.
