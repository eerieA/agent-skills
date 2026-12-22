# agent-skills

Personal collection of reusable [Claude Code](https://claude.com/claude-code) assets - skills and a CLAUDE.md starter - to drop into coding/SWE and other types of projects.

<!-- TOC -->

- [agent-skills](#agent-skills)
    - [Contents](#contents)
        - [`CLAUDE.starter.*.md`](#claudestartermd)
        - [`plugins/`](#plugins)
            - [Software](#software)
            - [UI/UX](#uiux)
            - [Writing](#writing)
    - [Usage](#usage)
        - [Installing skills](#installing-skills)
        - [Authoring](#authoring)
        - [`CLAUDE.md` starters](#claudemd-starters)

<!-- /TOC -->

## Contents

### `CLAUDE.starter.*.md`
Baseline `CLAUDE.md` files to copy into a project root, then prune. They're starters, not templates: fill or delete the bracketed `[...]` / `{{PLACEHOLDER}}` slots, keep the project-agnostic defaults, and when in doubt, delete.

- **`CLAUDE.starter.swe.md`** — for a coding/SWE project. Sets a default working agreement (rules 1–5 are project-agnostic and meant to stay), a git workflow, and slots for project-specific conventions.
- **`CLAUDE.starter.writing.md`** — for a writing project. Sets the agent up as an honest critic/collaborator and keeps its own prose free of AI tells; the proactive counterpart to the `writing/ai-tell-audit` skill.

### `plugins/`
Skills usable via the `Skill` tool or a `/slash-command`, one plugin per skill, grouped by domain (`swe/` for software work, `uiux/` for interface design, `writing/` for prose and fiction; future domains get their own folder). Each lives at `plugins/<domain>/<name>/skills/<name>/`. The domain folders only organize this repo; they aren't part of the install or invocation name. See Usage for installing.

#### Software

| Skill | What it does |
|---|---|
| `swe/architecture-discipline` | Language- and framework-agnostic software architecture discipline - deciding where code and state belong and when a boundary is worth its cost, common patterns filed by what forces them (each with its costs and a simpler option to try first), drawing architecture diagrams people can read (role names, limits inside boxes, labelled arrows, render and look), and checking architecture docs against the code. A project's own architecture guidance wins where it exists. |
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

> `swe/architecture-discipline` decides the structure around the code; `swe/code-smell-audit` finds problems inside it, and `swe/safe-refactor` moves code to a new boundary safely. For a GraphQL frontend, `swe/gql-frontend-arch` is the more specific guide. It requires none of them.

> `swe/docs-prose-compaction` and `writing/ai-tell-audit` split by *what's wrong with the sentence*: compaction cuts prose carrying nothing new; the tell audit fixes prose that carries its information but reads as machine-written. Reach for compaction when a doc is bloated, the tell audit when it sounds wrong.

> `swe/outward-facing-docs` sits upstream of both: it decides *what goes in* a document whose reader can't grep your code, then hands the prose off - `swe/docs-prose-compaction` for what to cut, `writing/ai-tell-audit` for how it reads. It re-teaches neither, but works standalone.

#### UI/UX

| Skill | What it does |
|---|---|
| `uiux/ux-principles` | Framework- and style-agnostic UX discipline - decides whether an interface *works*: visual hierarchy, chunking, Gestalt grouping, scale/contrast/signal-to-noise, a decision toolkit of UX laws (Hick, Fitts, etc), progressive disclosure, forgiveness, full interaction-state cycles, and accessibility as a floor. Applies to any surface - marketing, product, dashboard, form. |
| `uiux/ui-taste` | Anti-slop *visual* UI design for product and marketing surfaces. Reads the brief instead of defaulting to a templated look, then builds around a normalized **style contract**. Goes beyond avoiding tells to visual-aesthetic reasoning: a **governing concept** that gives the surface a soul (interpreted from audience/brand, not looked up from clichés), color harmony, and hierarchy as aesthetic rhythm. The aesthetic is pluggable: pick a built-in style (`minimalist`, `brutalist`, etc), describe your own, hand over a reference image, or let it infer one. Enforces style-independent invariants that no style may override, plus an AI-tells catalog and a pre-flight check. |
| `uiux/ui-style-guide` | Systematizes a resolved visual language into a shareable **style guide / design system**: a token taxonomy (color roles, type scale with size/line-height, spacing, etc), a component inventory showing every component in every state , and grid/spacing/iconography specimens. Also judges *whether a project needs a system at all* vs. a lightweight guide. |

> `uiux/ux-principles` (does it *work*) and `uiux/ui-taste` (how it *looks and feels*) are designed to pair, but each works standalone and requires neither the other nor any framework skill. `uiux/ui-taste` and `uiux/ui-style-guide` pair especially closely: `ui-taste` decides the visual language, `ui-style-guide` documents and componentizes it. New visual styles for `ui-taste` are pluggable: drop a style pack into `plugins/uiux/ui-taste/skills/ui-taste/styles/` following `_template.md`.

#### Writing

| Skill | What it does |
|---|---|
| `writing/world-building` | Interactive fiction world-building - interviews you to build a coherent story world (genre-aware), enforces rules-generate-conflict and "the world is not the story" discipline, then suggests a world-bible structure. Invoke with `/world-building`. |
| `writing/world-audit` | Audit an existing fiction world - scans your notes, bible, or draft for missing rules, contradictions, unbounded magic/tech, infodump risk, and thin sensory detail, then fixes what you approve. Invoke with `/world-audit`. |
| `writing/character-building` | Interactive fiction character-building - interviews you to build one character in depth or a whole cast web, centering the want-vs-need contradiction, the ghost and lie, and revelation through choice under pressure. Invoke with `/character-building`. |
| `writing/character-audit` | Audit existing fiction characters - scans your profiles, notes, or draft for want-without-need, flat/too-perfect/too-evil characters, obstacle-only opponents, dumped characterization, and dialogue without subtext, then fixes what you approve. Invoke with `/character-audit`. |
| `writing/ai-tell-audit` | Audit prose for AI writing tells - detects and advises fixes for puffery, overused AI vocabulary, negative parallelism, superficial -ing tails, vague "associated with" links, source disclaimers, chatbot residue, over-explanation (defending a choice already made, rating your own material, clauses that gloss the point just made), and citation hallucination, severity-ranked and cluster-gated to avoid over-correcting. Works across registers - technical docs as well as essays, fiction, and marketing - and the register decides both which tells apply and what counts as load-bearing: the same clause can be a cut in a design doc and characterization in a novel. Detect-and-advise, never a silent rewrite; a light script keeps its phrase lists synced with Wikipedia. Invoke with `/ai-tell-audit`. |

## Usage

### Installing skills

This repo is a Claude Code plugin marketplace named `eeriea-skills`, with one plugin per skill, so each project can turn on only the skills it uses.

**Install on any machine.** Register the marketplace once per machine, then install a skill into each project that needs it:

```
claude plugin marketplace add eerieA/agent-skills
claude plugin install ai-tell-audit@eeriea-skills --scope project
```

`--scope project` records the choice in the project's `.claude/settings.json`, so the project's skill list is committed with it. A fresh clone still needs the `install` command run once; the committed setting doesn't download the plugin by itself. Turn on auto-update for the marketplace in `/plugin` → Marketplaces so pushes to this repo reach every machine.

### Authoring

**Use the local checkout on the machine you edit from.** Register the local folder instead of GitHub:

```
claude plugin marketplace add /path/to/agent-skills
```

**Improve a skill from the project you're working in.** A local marketplace loads plugins in place, so the skill files a project uses *are* the files in this checkout. In the project's Claude session, run `/add-dir /path/to/agent-skills` and ask Claude to edit the skill under `plugins/<domain>/<skill>/skills/<skill>/`. Claude keeps the project's context, and the change takes effect in every project on that machine at the next session or after `/reload-plugins`. Commit and push from the checkout to release; there is no version number to bump.

On a machine that installed from GitHub, the project uses a cached copy under `~/.claude/plugins/cache/`, and the next update overwrites it. Edit a checkout there instead (clone this repo and `/add-dir` it the same way), or copy your edited files into a checkout, then commit and push. Other machines pick up the change on their next marketplace update.

For a one-off test without registering anything, run `claude --plugin-dir plugins/<domain>/<skill>`.

**Invoking.** A plugin skill's full name is `/<plugin>:<skill>` (`/ai-tell-audit:ai-tell-audit`). The bare `/ai-tell-audit` works too, unless something else in the project uses that name, such as an old hand-copied `.claude/skills/ai-tell-audit/`. Delete those copies when you switch a project to the plugin.

**Adding a skill.**
1. Put it at `plugins/<domain>/<name>/skills/<name>/SKILL.md`. The plugin is named after its skill, and the SKILL.md frontmatter `name` must match the folder.
2. Run `python scripts/build-manifests.py`. It writes the plugin's `.claude-plugin/plugin.json` and the catalog at `.claude-plugin/marketplace.json` from the frontmatter. Those files are generated, so don't edit them by hand; `--check` exits 1 if they're stale.
3. Run `claude plugin validate .` to check the result.

**`references.md` is author-only.** When a skill folder contains a `references.md`, it's a memory-jog recording what the skill was built on, not part of the skill. It ships with the plugin, but nothing in the skill links to it, so Claude never reads it.

### `CLAUDE.md` starters

Copy `CLAUDE.starter.swe.md` (coding/SWE) or `CLAUDE.starter.writing.md` (writing) → `<project>/CLAUDE.md`, then adapt and delete the leading comment block.
