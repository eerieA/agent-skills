---
name: architecture-discipline
description: >
  Language- and framework-agnostic discipline for software architecture: deciding where
  code and state belong, drawing architecture diagrams people can read, and checking
  architecture documents against the code. Covers naming the driver behind a decision,
  giving each part one responsibility, questioning every connection, and when an interface
  or layer is worth its cost; common patterns (ledger, idempotency, outbox, undo history,
  plugins, modular monolith, multi-tenancy, workflow states, offline sync, background jobs),
  what forces each one and what to try first; component maps, context, sequence, deployment, state and data
  model diagrams in Mermaid or PlantUML, with labelled arrows, a legend, and a render-and-look
  step; and reviewing a design doc for false claims, missing reasons, and content that belongs
  in a plan or roadmap. Use when asked "where should this go", "is this the right boundary",
  or "how should we structure this"; to draw, add, improve or review an architecture or
  component diagram; to write, check, split or clean up an architecture.md or design doc; or
  when planning a feature that crosses modules in a project with no architecture guidance of
  its own. If the project has its own architecture skill or rules, those win and this fills
  the gaps.
metadata:
  domain: swe
  scope: design
  output-format: document
---

# Architecture Discipline

Architecture work produces three things: a decision, a picture of the system, and a document
that explains it. Each goes wrong in its own way. Decisions get made without naming what
forces them, pictures show everything and explain nothing, and documents describe a system
that no longer exists.

## Pick the module

Read only what the task needs.

| Task | Read |
|---|---|
| Decide where code, state or a boundary goes; plan or review a structural change | `modules/design.md` |
| Choose or question a known pattern (ledger, undo, plugins, services, multi-tenancy, workflow, offline sync, queues, caching) | `modules/design.md`, then `modules/patterns.md` |
| Draw, improve or review a diagram | `modules/diagrams.md` |
| Check, write, split or clean up an architecture document | `modules/doc-review.md` |

A new architecture document needs `design.md`, `diagrams.md` and `doc-review.md`. Adding a component map to an existing one needs
`diagrams.md`, plus the claim check in `doc-review.md` for any text you touch.

## Project guidance comes first

Before applying anything here, look for what the project already has: an architecture or
design skill, contributor rules, `architecture.md`, `docs/`, ADRs, a plan or roadmap, a list
of known issues.

- **Where the project has a rule, follow it**, even if this skill says otherwise. If the rule
  looks harmful, say so and let the user decide.
- **Where it is silent, use this skill.**
- **Reuse its homes and formats.** Don't start `docs/adr/` in a project that records decisions
  inside `architecture.md`, or introduce PlantUML where every diagram is Mermaid.

## Rules for all three jobs

1. **The code is the evidence.** Take structure from imports, calls and wiring, not from folder
   names, existing docs, or what a system like this usually looks like. Existing docs are
   claims to check, and so is anything you said earlier in the conversation.
2. **Fit the size of the project.** One maintainer and one process need fewer layers, documents
   and diagrams than five teams. Write down the scale you are assuming, because most
   over-design comes from an unstated one.
3. **Describe what exists separately from what is planned.** A box or paragraph for something
   unbuilt makes the reader doubt all the others.
4. **State each fact once.** If the diagram shows it, the text under it doesn't repeat it.
5. **Say what you left out.** A partial map is fine if it says it is partial.
6. **Write for someone new to the code.** Use plain names for roles, and define any term the
   reader couldn't look up.

## What to hand back

- **For a decision:** the recommendation first, then the strongest alternative and why it lost,
  where the code goes (module and signature), what not to build yet, and how it can fail.
- **For a diagram:** the diagram in the document where it will live, rendered and looked at,
  with a note of what was left out.
- **For a document review:** a findings table with evidence, then fixes for what the user
  approves.

If you couldn't check something, such as rendering a diagram with no renderer available, say so.

## Other skills

None of these are required. If the project uses them, they go deeper:

- `code-smell-audit` finds problems inside the code; this skill decides the structure around it.
- `safe-refactor` covers moving existing code to a new boundary without changing behavior.
- `docs-prose-compaction` tightens the prose of a document once its content is right.
- `outward-facing-docs` applies when the readers can't see the repo.
