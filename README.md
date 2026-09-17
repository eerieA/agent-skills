# agent-skills

Personal collection of reusable [Claude Code](https://claude.com/claude-code) assets - skills and a CLAUDE.md starter - to drop into coding/SWE and other types of projects.

<!-- TOC -->

- [agent-skills](#agent-skills)
    - [Contents](#contents)
        - [`CLAUDE.starter.*.md`](#claudestartermd)
        - [`skills/`](#skills)
            - [Software](#software)
            - [UI/UX](#uiux)
            - [Writing](#writing)
    - [Usage](#usage)

<!-- /TOC -->

## Contents

### `CLAUDE.starter.*.md`
Baseline `CLAUDE.md` files to copy into a project root, then prune. They're starters, not templates: fill or delete the bracketed `[...]` / `{{PLACEHOLDER}}` slots, keep the project-agnostic defaults, and when in doubt, delete.

- **`CLAUDE.starter.swe.md`** — for a coding/SWE project. Sets a default working agreement (rules 1–5 are project-agnostic and meant to stay), a git workflow, and slots for project-specific conventions.
- **`CLAUDE.starter.writing.md`** — for a writing project. Sets the agent up as an honest critic/collaborator and keeps its own prose free of AI tells; the proactive counterpart to the `writing/ai-tell-audit` skill.

### `skills/`
Skills usable via the `Skill` tool or a `/slash-command`, grouped by domain (`swe/` for software work, `uiux/` for interface design; future domains get their own folder).

#### Software

| Skill | What it does |
|---|---|
| `swe/code-smell-audit` | Code-smell audit and refactor - scans for silent fallbacks, dead code, missing guards, and other reliability anti-patterns, then fixes what you approve. Invoke with `/code-smell-audit`. |
| `swe/debugging-discipline` | Language- and framework-agnostic debugging discipline - the four stages of working a defect: discover (reproduce, narrow, trace to origin), verify (control the symptom in both directions before any fix), fix (choose the repair's altitude; is this one bug or one instance of a class), document (what the diff can't say). Modules for intermittent/flaky bugs and for when the validator, sanitizer, or harness reporting the bug is itself the bug. |
| `swe/cicd-pipeline` | Platform-agnostic CI/CD deployment pipeline design and review - stage flow, approval and metric gates, choosing a rollout strategy (rolling/blue-green/canary/feature-flag), safe rollback with backward-compatible migrations, health checks that don't lie, and build-once-promote-the-same-artifact. Applies to any runner and any target; ends with a design-review checklist. |
| `swe/docs-prose-compaction` | Compact documentation and code prose - comments, engineering docs, runbooks, commit messages, PR descriptions - by cutting what a competent reader recovers for free. Classifies each sentence as fact / derivable / narration / stamp / flourish and cuts the last four. Judged against reader cost, not a word budget: a long comment carrying a gotcha is correct at any length. Reference prose only, not fiction. Invoke with `/docs-prose-compaction`. |
| `swe/gql-frontend-arch` | Architecture guidance for a frontend web app on a GraphQL backend - module boundaries, state/data-fetching, where logic lives, the API seam, tables, forms, and testing strategy. |
| `swe/outward-facing-docs` | Write and review documents for a reader outside the repo that produced them - another team, a partner, a client's technical staff. Decides what belongs in the file at all: what must be restated because the reader can't grep your code, what to point at instead of copying, what baseline to name before any deviation reads as a choice, and where describing your own behaviour ends and asking the other team for something begins. Invoke with `/outward-facing-docs`. |
| `swe/react-best-practices` | Senior-level guidance for building and reviewing production React + TypeScript - component architecture, hooks, state management (Context, Redux Toolkit, TanStack Query), performance, Server Components, testing, and UI/interaction polish. |
| `swe/safe-refactor` | Language- and framework-agnostic refactoring discipline - restructuring code without changing behavior via the safety loop (small steps, tests green after each, commit rhythm), when NOT to refactor, and a catalog of concrete refactoring operations. |
| `swe/testing-discipline` | Language- and framework-agnostic testing discipline - test-first / prove-it-with-a-failing-test workflow, what makes a test good, how to size a suite (unit/integration/e2e), and fuzz/property testing for combinatorial systems with reproducible seeds. |

> `swe/safe-refactor` is recommended to be used together with `swe/code-smell-audit` (to find what to change) and `swe/testing-discipline` (for the tests the safety loop leans on), but it works standalone and requires neither.

> `swe/debugging-discipline` works a defect that already exists; `swe/code-smell-audit` finds the ones that haven't happened yet. They meet at the fix - a verified cause is often an audit pattern that fired. It hands off to `swe/testing-discipline` for the reproduction test and `swe/safe-refactor` when the fix needs structural work first, but requires none of them.

> `swe/docs-prose-compaction` and `writing/ai-tell-audit` split by *what's wrong with the sentence*: compaction cuts prose carrying nothing new; the tell audit fixes prose that carries its information but reads as machine-written. Reach for compaction when a doc is bloated, the tell audit when it sounds wrong.

> `swe/outward-facing-docs` sits upstream of both: it decides *what goes in* a document whose reader can't grep your code, then hands the prose off - `swe/docs-prose-compaction` for what to cut, `writing/ai-tell-audit` for how it reads. It re-teaches neither, but works standalone.

#### UI/UX

| Skill | What it does |
|---|---|
| `uiux/ux-principles` | Framework- and style-agnostic UX discipline - decides whether an interface *works*: visual hierarchy, chunking, Gestalt grouping, scale/contrast/signal-to-noise, a decision toolkit of UX laws (Hick, Fitts, etc), progressive disclosure, forgiveness, full interaction-state cycles, and accessibility as a floor. Applies to any surface - marketing, product, dashboard, form. |
| `uiux/ui-taste` | Anti-slop *visual* UI design for product and marketing surfaces. Reads the brief instead of defaulting to a templated look, then builds around a normalized **style contract**. Goes beyond avoiding tells to visual-aesthetic reasoning: a **governing concept** that gives the surface a soul (interpreted from audience/brand, not looked up from clichés), color harmony, and hierarchy as aesthetic rhythm. The aesthetic is pluggable: pick a built-in style (`minimalist`, `brutalist`, etc), describe your own, hand over a reference image, or let it infer one. Enforces style-independent invariants that no style may override, plus an AI-tells catalog and a pre-flight check. |
| `uiux/ui-style-guide` | Systematizes a resolved visual language into a shareable **style guide / design system**: a token taxonomy (color roles, type scale with size/line-height, spacing, etc), a component inventory showing every component in every state , and grid/spacing/iconography specimens. Also judges *whether a project needs a system at all* vs. a lightweight guide. |

> `uiux/ux-principles` (does it *work*) and `uiux/ui-taste` (how it *looks and feels*) are designed to pair, but each works standalone and requires neither the other nor any framework skill. `uiux/ui-taste` and `uiux/ui-style-guide` pair especially closely: `ui-taste` decides the visual language, `ui-style-guide` documents and componentizes it. New visual styles for `ui-taste` are pluggable: drop a style pack into `uiux/ui-taste/styles/` following `_template.md`.

#### Writing

| Skill | What it does |
|---|---|
| `writing/world-building` | Interactive fiction world-building - interviews you to build a coherent story world (genre-aware), enforces rules-generate-conflict and "the world is not the story" discipline, then suggests a world-bible structure. Invoke with `/world-building`. |
| `writing/world-audit` | Audit an existing fiction world - scans your notes, bible, or draft for missing rules, contradictions, unbounded magic/tech, infodump risk, and thin sensory detail, then fixes what you approve. Invoke with `/world-audit`. |
| `writing/character-building` | Interactive fiction character-building - interviews you to build one character in depth or a whole cast web, centering the want-vs-need contradiction, the ghost and lie, and revelation through choice under pressure. Invoke with `/character-building`. |
| `writing/character-audit` | Audit existing fiction characters - scans your profiles, notes, or draft for want-without-need, flat/too-perfect/too-evil characters, obstacle-only opponents, dumped characterization, and dialogue without subtext, then fixes what you approve. Invoke with `/character-audit`. |
| `writing/ai-tell-audit` | Audit prose for AI writing tells - detects and advises fixes for puffery, overused AI vocabulary, negative parallelism, superficial -ing tails, em dashes, chatbot residue, over-explanation (defending a choice already made, rating your own material, clauses that gloss the point just made), and citation hallucination, severity-ranked and cluster-gated to avoid over-correcting. Works across registers - technical docs as well as essays, fiction, and marketing - and the register decides both which tells apply and what counts as load-bearing: the same clause can be a cut in a design doc and characterization in a novel. Detect-and-advise, never a silent rewrite; a light script keeps its phrase lists synced with Wikipedia. Invoke with `/ai-tell-audit`. |

## Usage

- **Starter:** copy `CLAUDE.starter.swe.md` (coding/SWE) or `CLAUDE.starter.writing.md` (writing) → `<project>/CLAUDE.md`, then adapt and delete the leading comment block.
- **Skills:** copy the individual skill subfolder into a project's `.claude/skills/` - e.g. `skills/swe/code-smell-audit/` → `<project>/.claude/skills/code-smell-audit/` - then invoke by name. The `swe/` and `writing/` groupings are for organizing this repo; they aren't part of the invocation path.
- **`references.md` is author-only.** When a skill folder contains a `references.md`, it's a memory-jog recording what the skill was built on - not part of the skill. Leave it out when copying a skill into a project.
