# When the Tool Is the Bug

Most of debugging assumes the error report is trustworthy — the validator, test harness,
linter, sanitizer, profiler, or type checker is a neutral observer describing your code.
Sometimes it isn't. A tool that *instruments* the thing it measures is part of the system
under test, and it can report a violation that exists only because it created it.

This is a narrow situation and the wrong default: the overwhelming majority of the time
the tool is right and the code is wrong. Assuming "it's a tool bug" is a classic way to
waste a day and then find the real defect exactly where the tool said it was. But the
situation is real, and when you're in it, no amount of staring at correct application
code will explain the message.

## When to suspect it

Weigh these cumulatively — one alone is usually not enough:

- **The error describes a state your code cannot produce.** Not "shouldn't" — *can't*:
  the value is impossible given the constructor, the flag was never passed, the field is
  immutable after init.
- **The error disappears when the tool is disabled**, and the underlying behavior is
  demonstrably correct without it. (Careful: this is also exactly what a real bug that
  the tool correctly detects looks like, if the tool is the only thing checking.)
- **The tool is known to modify what it inspects** — instrumentation, added allocations,
  injected usage flags, wrappers, proxies, rewritten bytecode, extra descriptors.
- **The message references something you never wrote** — a resource, binding, symbol, or
  allocation that appears nowhere in your source.
- **The tool is new, recently upgraded, or on a fast-moving spec**, especially near a
  feature that just shipped.
- **The reported constraint is one the tool itself must satisfy** to do its job. This is
  the sharpest tell: if the tool needs write access to inspect something, and the error is
  about write access, the call is coming from inside the house.

## The shape of the failure

The recurring mechanism: **the tool adds a capability to observe, and the added capability
violates a rule the tool also checks.**

The Vulkan validation layer case ([Vulkan-ValidationLayers#13040][issue]) is a clean
specimen. GPU-assisted validation needs to read index and indirect buffers from its own
shaders to check them, so it silently adds storage-buffer usage to those buffers. But a
separate set of address-command flags must agree with a buffer's usage — and the layer
didn't update those. It then validated the buffer against its own modification and
reported the application's correct code as a specification violation, naming a usage flag
the application had never set.

Notably, the project also runs "self-validation" — a second pass of core checks against
the validation layer's own API calls, on the principle that someone has to validate the
validator. That is what kept the problem visible after the user-facing symptom was
suppressed, and it is a good pattern to steal: an instrumenting tool should be checked by
the same rules it enforces.

[issue]: https://github.com/KhronosGroup/Vulkan-ValidationLayers/issues/13040

The same shape appears well outside graphics:

- A **sanitizer** whose redzones and quarantine change allocation layout, so an
  out-of-bounds read that was benign now faults — or one that was fatal now isn't
- A **profiler** whose per-call overhead changes the timing it is measuring, turning a
  race into a non-race or vice versa
- A **test harness** whose fixture setup, parallelism, or cleanup order causes the failure
  it reports
- A **mocking framework** that reports an unexpected call made by its own instrumentation
- A **coverage tool** that rewrites code and changes line numbers, closures, or timing
- A **linter autofix** that produces code tripping its own next rule
- A **debugger** whose breakpoints change scheduling, or whose evaluation of a watch
  expression has side effects

## How to confirm it

Do not conclude "tool bug" from a hunch. Confirm it:

1. **Read the rule the tool cites, in the primary source.** Validators reference a spec
   section, a rule id, a documented constraint. Read that text directly — sometimes the
   rule genuinely applies and the tool is right in a way that wasn't obvious.
2. **Reproduce minimally with the tool on and off.** Strip to the smallest case that
   triggers the message. Verify the underlying behavior is correct without the tool — by
   output, by a different tool, by inspecting the actual state.
3. **Account for the mechanism.** Explain *how* the tool's modification produces the
   message. Without this you have a suspicion, not a diagnosis — this is the same
   "explain the mechanism" bar from `verify.md`.
4. **Search the tool's issue tracker before filing.** This class of bug is almost always
   already reported, often with a workaround, sometimes fixed on main. Search by the rule
   id or the exact message text, not by your symptom.
5. **Check the version.** Upstream may already have fixed it; a bump is cheaper than a
   workaround.

## What to do once confirmed

- **Report it, with the minimal reproduction.** You already built it in step 2. Include
  version, platform, the exact message, and — this matters — **state the general case if
  you can see it.** In the Vulkan issue, the reporter noted in the first sentence that
  every command taking those flags was affected, not just the one they hit. Per `fix.md`,
  that generalization is what prevents the fix from being an enumeration patch that
  recurs. It is the most useful sentence you can put in a bug report.
- **Work around it narrowly, and label it.** Suppress the specific rule at the specific
  site — never disable the whole tool, which is how a class of real defects starts
  shipping. Comment with the upstream issue link and the condition for removal.
- **Do not restructure correct code to satisfy a broken check.** Changing working code to
  appease a tool bug leaves you with worse code and an obligation to remember why. If you
  must, treat it as a band-aid: name it, link the issue, and set the condition for
  reverting.
- **Leave the record open.** A suppression with no follow-up outlives the tool bug and
  hides the real defect when one eventually appears at that site.

## The inverse: when the tool is right and you don't believe it

Worth stating, because it is far more common than the above. A tool reporting something
"impossible" usually means your model of the code is wrong — which is precisely the
valuable finding from `verify.md`. Before suspecting the tool, verify the beliefs that
make the report seem impossible: is the deployed build actually this commit, is that
config actually loaded, is that function actually unreachable, is that field actually
immutable.

Check your assumptions first. Suspect the tool only when you have exhausted them and can
explain the tool's mechanism — in that order.
