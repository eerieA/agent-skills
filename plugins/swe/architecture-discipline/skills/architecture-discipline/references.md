# references: architecture-discipline

Author-only memory-jog for what this skill was built on. Not part of the skill; leave out
when copying the skill into a project.

## Sources

- **Designing Software Architectures: A Practical Approach**, Humberto Cervantes and Rick Kazman.
  Source of design.md's driver step, quality attribute scenarios, one responsibility per element,
  and the questions asked of every relationship.
- **Architectural principles**, Microsoft Learn
  (https://learn.microsoft.com/en-us/dotnet/architecture/modern-web-apps-azure/architectural-principles)
  Dependency direction, explicit dependencies, and duplication over the wrong abstraction.
- **`architecture-diagrams` skill** (third-party; origin not recorded in the copy used). Mermaid
  and PlantUML samples per diagram type, plus a do/don't list. Kept: the range of diagram types,
  legends, one level of abstraction. Not kept: the sample diagrams, whose arrows are unlabelled
  and whose boxes carry only technology names, and its schema script, which is an empty stub.
- **Two PlantUML maps from another project of the author's.** Role names over file names, limits
  written inside boxes, layered packages, labelled arrows, outside actors. Also the source of two
  things to avoid: status notes inside the diagram, and an arrow for every relationship.
- **A session adding a component map to one of the author's own apps.** The render-and-look step
  and the layout table come from the three rounds it took. The rules for moving content out come
  from splitting a roadmap from an architecture doc, where a "completed" section claimed a
  behaviour the code didn't have.

### Sources for patterns.md

Read as search summaries, not in full; reread the page before relying on a detail.

- **Ledger:** Modern Treasury on immutability
  (https://www.moderntreasury.com/journal/enforcing-immutability-in-your-double-entry-ledger).
- **Event sourcing and CQRS, and their limits:** Azure Architecture Center
  (https://learn.microsoft.com/en-us/azure/architecture/patterns/event-sourcing), Martin Fowler
  (https://martinfowler.com/bliki/CQRS.html).
- **Idempotency:** Stripe (https://stripe.com/blog/idempotency,
  https://docs.stripe.com/api/idempotent_requests).
- **Outbox:** AWS Prescriptive Guidance
  (https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html).
- **Undo:** Game Programming Patterns, "Command", Robert Nystrom
  (https://gameprogrammingpatterns.com/command.html); ProseMirror guide
  (https://prosemirror.net/docs/guide/).
- **Plugin host:** VS Code extension capabilities
  (https://code.visualstudio.com/api/extension-capabilities/overview).
- **Modular monolith:** Shopify
  (https://shopify.engineering/deconstructing-monolith-designing-software-maximizes-developer-productivity),
  Martin Fowler (https://martinfowler.com/bliki/MonolithFirst.html).
- **Tenancy and permissions:** Azure Architecture Center
  (https://learn.microsoft.com/en-us/azure/architecture/guide/multitenant/approaches/overview),
  OWASP (https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html).
- **Workflow and compensation:** Azure saga pattern
  (https://learn.microsoft.com/en-us/azure/architecture/patterns/saga), Temporal
  (https://docs.temporal.io/evaluate/use-cases-design-patterns; a vendor, so biased towards engines).
- **Local-first and conflicts:** Ink & Switch (https://inkandswitch.com/local-first/), Figma
  (https://www.figma.com/blog/how-figmas-multiplayer-technology-works/).
- **Jobs and precomputed reads:** Azure web-queue-worker
  (https://learn.microsoft.com/en-us/azure/architecture/guide/architecture-styles/web-queue-worker) and
  materialized view (https://learn.microsoft.com/en-us/azure/architecture/patterns/materialized-view).

The "simpler first" options and the "costly to add late" advice are mostly the author's and
Claude's judgment, not taken from these pages.

## Design decisions specific to this skill

- **Patterns filed by pressure, not industry.** An industry list becomes a lookup table, and Claude
  already reaches for patterns too early. So each entry states its cost and a simpler option.
- **Overlap, shared data and anti-patterns in design.md** are generalized from a design skill for
  one of the author's own apps.
- **One skill, separate modules**, since the jobs share rules (code is the evidence, no status, state
  facts once) but are rarely needed together.
- **Project guidance wins**, so it can sit beside a project's own architecture skill.
- **No gallery of diagram types.** Syntax is easy to look up; choosing what to show is the hard part.
