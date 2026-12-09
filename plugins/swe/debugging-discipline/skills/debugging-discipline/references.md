# References

Materials that informed this skill.

- **systematic-debugging** — obra (Jesse Vincent). Source of the phase-ordering discipline
  (no fix before a root cause), the backward-tracing technique in `modules/discover.md`,
  the multi-component boundary instrumentation, and the "3+ failed fixes means question
  the architecture" rule in `modules/verify.md`. MIT.
  <https://github.com/obra/superpowers/tree/main/skills>
- **debugging-wizard** — Jeffallan. The reproduce → isolate → hypothesize → fix → prevent
  spine, and the module-table layout. MIT.
  <https://github.com/Jeffallan/claude-skills/blob/main/skills/debugging-wizard>
- **intermittent-issue-debugging** — aj-geddes. Basis of `modules/intermittent.md`:
  amplification, correlation ids, capture-on-failure.
  <https://github.com/aj-geddes/useful-ai-prompts/tree/main/skills>
- **performance-regression-debugging**, **database-performance-debugging**,
  **mobile-app-debugging** — aj-geddes. Consulted for stage structure; domain specifics
  deliberately left out of this skill.
  <https://github.com/aj-geddes/useful-ai-prompts/tree/main/skills>
- **debugging-detective.md** — aj-geddes. Consulted.
  <https://github.com/aj-geddes/useful-ai-prompts/blob/main/prompts/development/debugging-detective.md>
- **Vulkan-ValidationLayers#13040** — KhronosGroup. The worked example in
  `modules/tooling-false-positives.md` and the recurrence/enumeration-patch lesson in
  `modules/fix.md`. Surfaced via [@SebAaltonen](https://x.com/SebAaltonen).
  <https://github.com/KhronosGroup/Vulkan-ValidationLayers/issues/13040>

## Deliberate divergences from the sources

- **Tone.** The obra and aj-geddes skills lean on imperative enforcement framing ("The
  Iron Law", red-flag lists, rationalization tables). Dropped in favor of this repo's
  declarative voice — state the rule, give the reason, show the shape.
- **Defense-in-depth.** obra's companion doc argues for validating at every layer after
  any fix. Narrowed here to `modules/fix.md`'s altitude question: prefer the origin, add
  a boundary check *in addition* when several paths can produce the bad state. Validating
  everywhere by default trades real clarity for hypothetical safety.
- **Condition-based waiting.** obra carries a module on replacing timeouts with condition
  polling. Left out — it is a fix pattern for a specific smell, and `code-smell-audit`
  already owns "delay as synchronization." Referenced from `modules/intermittent.md`
  instead.
- **Language-specific debugger commands.** `debugging-wizard` lists pdb/delve/node
  invocations. Left out to keep the skill language-agnostic and not stale.
