# Checking an architecture document

For reviewing, writing or splitting a document that explains how a system is designed. It
covers the text; `diagrams.md` covers the pictures.

## 1. Find what exists

Look for `architecture.md`, `ARCHITECTURE.md`, `docs/`, `docs/adr/` or `docs/decisions/`, design
sections in the README, and long comments at the top of central modules. Look too for the
documents next to them: plan, roadmap, known issues, changelog.

Work out what each one is for. If two describe the same design, that is the first finding: one
will go stale.

**If there is none**, say so, and say whether the project needs one. A small tool with an
obvious layout may not. If it does, propose the smallest useful document: a component map, the
data model, and the decisions a newcomer would otherwise undo. Create it only if the user asked
for one or agrees.

## 2. Check the claims against the code

This finds the most serious problems, because readers trust a design document and stop looking.

- **Names first.** Search for every file path, function, setting and command the document
  mentions. This is quick, and a missing one points to a stale paragraph.
- **Then behaviour.** For each claim about what the system does, find the code that does it.
  Pay most attention to "never", "always", "only", and to what happens on failure.
- **Then the diagram**, arrow by arrow.

Mark each claim as *true*, *false*, or *not checked*, with a file and line for the first two.
If the document and code disagree, don't assume the document is wrong: the code may have
drifted from a design someone chose on purpose. Report it, and let the user say which is right.

## 3. Check the design logic

Read it as someone who has to change the system next month.

- **Is there a reason** for each choice that isn't obvious? "We write to a temporary file and
  rename it" needs "so a crash can't leave half a file".
- **Do the reasons hold?** Does the design do what the reason says, and is the reason still true?
- **Do two sections contradict each other**, or make conflicting promises?
- **What happens when things go wrong?** Look for the failures that matter here: a crash halfway,
  a slow or missing dependency, two changes at once, data changed from outside.
- **Are the limits stated**: what it doesn't handle, and what isn't guaranteed?
- **Who owns each piece of data?** For anything stored twice, which copy is the truth?

A gap matters only if someone could make a wrong change because of it. Don't ask for a section
because documents usually have one.

## 4. Check what belongs

An architecture document describes how the system works now, and why. Everything else has a
better home:

| Content | Home |
|---|---|
| Features not built yet | Roadmap |
| Steps and status of current work | Plan |
| Known bugs and postponed fixes | Issue tracker or tech-debt list |
| What changed, and when | Version control or changelog |
| What the code plainly shows | Nowhere: delete it |
| Full history of a decision | Decision record, linked from here |

Use the homes the project already has, and suggest a new file only when there is none.

**Moving content out safely:**

1. Sections about finished work often mix history with facts about the current design. Keep the
   design facts, reworded as "how it works" with no version labels.
2. Check those facts again before keeping them. Text written as a plan may describe something
   that was built differently, or never finished.
3. Move text about future work unchanged, and compare it with the original afterwards.
4. Search for links and mentions of what you moved, by file name and by section title. Update
   the README and any index.

## 5. Report, then fix

| # | Severity | Where | Problem | Evidence | Suggested fix |
|---|---|---|---|---|---|
| 1 | High | Storage, para 2 | Says deletes can be undone; they can't | `store.ts:88` | Correct the text, or restore the behaviour? |

- **High**: false, or likely to cause a wrong change
- **Medium**: a missing reason or failure case that a maintainer needs
- **Low**: content in the wrong place, repetition, wording

List what you didn't check. Fix only what the user approves, except that a request such as "fix
the doc" already covers plain factual corrections. Always ask when the document and the code
disagree about intent.

If nothing is wrong, say that. Don't fill the table to look thorough.

## A shape to start from

Use only the sections the project needs, and follow the existing document's structure if there
is one.

1. What the system is and the main thing the design is trying to achieve
2. Component map
3. Data: what is stored, where, and which copy is the truth
4. One section for each part of the behaviour that isn't obvious from the code: how it works,
   why, and what happens when it fails
5. Links to the decisions, the known issues and the roadmap
