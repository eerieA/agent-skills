# AI tell catalog

The patterns that mark prose as machine-generated, grouped by kind. Each entry has
a tier (see `SKILL.md`) and a before → after. **High** flags standalone; **Medium**
flags only in a cluster; **Voice** flags only for expressive registers.

Read `false-positives.md` before writing any finding - several of these patterns
occur in clean human writing and are only tells when they cluster.

**Dated** marks a tell that was common in output from older models and is now rare
(per Wikipedia's "historical indicators"). It keeps its tier for text written in
that era. For newer text, drop it one tier (High → Medium, Medium → Low), and do not
read its absence as evidence the text is human.

---

## A. Wording

### A1. Significance / legacy inflation - High
Puffing up importance by asserting that something represents a broader trend, marks
an era, or leaves a legacy.

Watch: *stands/serves as, is a testament/reminder, plays a vital/crucial/pivotal/key
role, underscores/highlights its importance, reflects broader, marking a shift, key
turning point, indelible mark, deeply rooted, enduring/lasting legacy, forms part of
the wider, distinction matters because.*

A variant situates the subject in "debates" or "discussions" it supposedly shaped,
often with a triple attached: *has shaped discussions about X, Y, and Z; prompted
broader reflection on; raised questions about.*

- Before: *Her campaign against polygamy also contributed to wider discussions about
  marriage and women's legal protection. Her articles in Sedar addressed issues that
  remained part of debates about women's rights in Indonesia.*
- After: *She campaigned against polygamy, including in articles for Sedar.* (Name who
  took up the debate, and where, only if a source says so.)

- Before: *The Statistical Institute of Catalonia was officially established in 1989,
  marking a pivotal moment in the evolution of regional statistics in Spain.*
- After: *The Statistical Institute of Catalonia was established in 1989.*

### A2. Promotional / advertisement tone - High (dated: 2023-2025)
Neutral facts dressed up as a brochure. Worst on place, culture, and product topics.
Newer models rarely write this way unless asked to, so in recent text the promotion
shows up in *what* is included (awards, coverage, reach) more than in the adjectives;
see A10.

Watch: *boasts, vibrant, rich (figurative), breathtaking, nestled, in the heart of,
must-visit, stunning, renowned, groundbreaking, revolutionary, transformative,
cutting-edge, state-of-the-art, unparalleled, seamless.*

The puffery phrase list below (spanning A1 + A2) is refreshed from Wikipedia by
scripts/sync-wikipedia.py; hand-written guidance around it stays untouched.

> AUTO-GENERATED PUFFERY - do not hand-edit below; refreshed by scripts/sync-wikipedia.py
<!-- SYNC:PUFFERY:START -->
boasts, breathtaking, commitment to, contributing to the, cutting-edge,
deeply rooted, enduring legacy, evolving landscape, exemplifies, focal point,
groundbreaking, in the heart of, indelible mark, is a testament,
key turning point, must-visit, nestled, plays a vital role, profound,
reflects broader, renowned, rich tapestry, seamless, setting the stage for,
stands as, state-of-the-art, stunning, transformative,
underscores its importance, unparalleled
<!-- SYNC:PUFFERY:END -->

- Before: *Nestled within the breathtaking region of Gonder in Ethiopia, Alamata Raya
  Kobo stands as a vibrant town with a rich cultural heritage and a significant place
  within the Amhara region.*
- After: *Alamata Raya Kobo is a town in the Amhara region of Ethiopia.* (Add what the
  heritage consists of only from a source.)

### A3. Overused AI vocabulary - Medium
Words that spike in post-2023 text and tend to co-occur. One is nothing; three in a
paragraph is a cluster.

Watch: *delve, tapestry, testament, leverage (as filler), robust, holistic,
comprehensive (when "complete" works), pivotal, paramount, intricate/interplay,
underscore, showcase, garner, foster, align with, crucial, vital, ever-evolving,
in today's world.*

> AUTO-GENERATED VOCAB - do not hand-edit below; refreshed by scripts/sync-wikipedia.py
<!-- SYNC:VOCAB:START -->
actually, additionally, align, boasts, bolstered, crucial, deep dive, delve,
emphasize, emphasizing, enduring, enhance, foster, fostering, garner,
highlight, highlighting, interplay, intricate, key, landscape, meticulously,
pivotal, robust, showcase, showcasing, tapestry, testament, underscore,
valuable, vibrant
<!-- SYNC:VOCAB:END -->

- Before: *An enduring testament to the influence of Italian colonial rule in Somalia
  is the widespread adoption of pasta and lasagne in the local culinary landscape,
  especially in the south, showcasing how these dishes have integrated into the
  traditional diet alongside rice.*
- After: *Pasta and lasagne, adopted under Italian colonial rule, are widely eaten
  alongside rice, especially in the south.*

### A4. Vague attribution / weasel words - Medium
Opinions pinned on nobody in particular.

Watch: *experts argue, observers have cited, industry reports, some critics say,
it is believed, several sources* (when few are named).

- Before: *The Kwararafa (Kororofa) confederacy is described in scholarship as a
  shifting Benue valley coalition led by Jukun groups.*
- After: *The Kwararafa (Kororofa) confederacy was a shifting Benue valley coalition led
  by Jukun groups.* (with the scholarship as the citation, or name the historian if
  the view is disputed)

### A5. Stiff synonyms and stacked hedges - Medium
Plain words swapped for stiffer or euphemistic ones, and claims qualified more than
once.

Watch: *utilized* (used), *authored* (wrote), *relocated* (moved), *attempted*
(tried), *passed away* (died), *commenced* (began); and doubled hedges (*could
potentially*, *may possibly*).

- Before: *The team authored the report before it relocated to the new office.*
- After: *The team wrote the report before it moved to the new office.*
- Before: *It could potentially possibly be argued that the policy might have some
  effect.*
- After: *The policy may affect outcomes.*

**Not this entry:** wordy stock phrases (*in order to*, *due to the fact that*, *all
of the*) and single qualifiers (*perhaps*, *very*, *tends to*). Wikipedia lists these
as more common in human writing than in AI text. Tightening them can still be a fair
style edit, but never report them as an AI tell. *It is important to note that* is
covered by E6.

### A6. Authority tropes - Medium
Pretending to cut through noise to a deeper truth, then restating an ordinary point.

Watch (sentence-start): *at its core, in reality, fundamentally, what really matters,
the real question is, the heart of the matter, the deeper issue.*

- Before: *At its core, what really matters is organizational readiness.*
- After: *That mostly depends on whether the organization will change its habits.*

### A7. Aphorism formulas - Medium
Turning a plain claim into a portable-sounding maxim.

Watch: *X is the Y of Z, X becomes a trap, not a tool but a mirror, the language of,
the currency of, the architecture of.*

- Before: *Symmetry is the language of trust.*
- After: *We kept the layout symmetric so the page would feel predictable.* (The
  writer's actual reason, stated as theirs, not a law of design.)

### A8. Totalizing quantifiers - Medium
*Every*, *all*, *any*, *always*, *never*, *fully*, *complete* claiming a completeness
nobody measured. It reads as boasting, and a reader who finds one exception stops
trusting the sentence.

Fix: drop the quantifier, use *each* where the point is one-at-a-time, or name the
actual scope.

- Before: *reports every problem with its source line*
- After: *reports each problem with its source line*
- Before: *The validator, the renderer and docs-gen all read it.*
- After: *The stages after the parser read it, and so does docs-gen.*

**Keep** a quantifier that states a guarantee something enforces (*every entry has a
`doc`; a missing one fails the build*), or a literal small scope (*all three stops*).
There the word is the claim, not decoration. Keep a sourced superlative too (*was the
first*, *is the only*, *one of the largest*).

This is mostly a credibility fix, and weaker evidence of AI than most entries here.
Definite and superlative statements are more common in human writing than in AI text
(see `false-positives.md`). The AI form is the vague totalizer with nothing behind it
(*universally*, *across the board*, *in every case*), which recent models overuse.

### A9. Vague connection or association - Medium
Saying two things are "associated" or "connected" instead of stating the relation:
who did what, for whom, when. Wikipedia lists it among the commonest signs in
current AI text.

Watch: *associated with, in connection with, connected to/with, in association with,
particularly/widely associated with.*

- Before: *He later became associated with musical education in Knokke-Heist, where
  he taught violin, viola and chamber music.*
- After: *He later taught violin, viola and chamber music in Knokke-Heist.*
- Before: *The concerts were organised in connection with celebrations of the 50th
  anniversary of Pakistan.*
- After: *The concerts were part of the celebrations of Pakistan's 50th anniversary.*

**Keep** it where the relation really is loose or unknown and the sentence says so,
or where *associated with* is the field's term (statistics, medicine).

### A10. Source-pointing and notability padding - Medium
Proving that a subject matters by listing where it was covered or how a record
describes it, instead of saying what the coverage says. The sources become the
subject.

Watch: *featured in, profiled in, has been extensively documented across, independent
coverage, national/regional media outlets, trade publications, [record/website/
database] identifies/lists/describes [subject] as, maintains an active (social
media/digital) presence.*

- Before: *She spoke about AI on CNN, and was featured in Vogue, Wired, Toronto Star,
  and other media.*
- After: *She has spoken about AI on CNN.* (Each outlet that matters gets a sentence
  on what it said, with the article as the citation.)
- Before: *His personal website identifies him as a retired Indian Administrative
  Service officer.*
- After: *He is a retired Indian Administrative Service officer.* (with the site as
  the citation)

In READMEs and marketing the same move is the "as seen in" line and the badge wall.
One "as seen in" line is ordinary. The tell is the paragraph that stands in for the
substance.

---

## B. Structure

### B1. Rule of three - Medium
Forcing ideas into triples to sound complete. Two often suffice; use the number that
fits.

- Before: *keynote sessions, panel discussions, and networking opportunities...
  innovation, inspiration, and industry insights.*
- After: *talks and panels, plus time for informal networking.*

It covers triple adjectives and triple examples as well as triple nouns. In reference
prose one trio is normal, but a doc where most paragraphs carry one has the cluster by
itself. In order of preference: drop the weakest item; turn one item into a clause;
and when there really are three things that each matter, make a list, so the count
is visibly the content's and not the sentence's rhythm.

- Before: *The point is fast, readable, versionable wireframes.*
- After: *The point is quick, readable wireframes that live in version control.*
- Before: *There are no colour, font or border props.*
- After: *There are no styling props such as colour or font.*

**Keep** an enumeration that is exhaustive: the complete set of node kinds, the parts
of a grammar (*a node's label, props and flags*). Dropping an item there makes the
sentence wrong.

### B2. Negative parallelism / binary contrast - High
The telegraphed reversal. Overused enough to be a strong tell on its own.

Watch: *not X but Y; it's not just X, it's Y; isn't X, it's Y; the answer isn't X,
it's Y; stops being X and starts being Y; not X. But Y; no X, no Y, just Z;* and the
reversed form, common in recent output: *Y rather than X; rather than X, it Y.*

- Before: *It's not merely a song, it's a statement.*
- After: *The song works as a political statement.*
- Before: *Rather than introducing a new decompiler, REA acts as an interface between
  agents and existing tools.*
- After: *REA connects agents to existing analysis tools.*

When the contrast is a caution about how to read a source or claim (*should be
treated as X rather than Y*), use E6. When it is a trailing clause reassuring the
reader, use E2.

### B3. Negative listing - Medium
A striptease of what something is *not* before the reveal.

- Before: *Not a warning. Not a suggestion. A command.*
- After: *A command.*

### B4. "Despite challenges" / future-outlook sections - Medium
The formulaic "Challenges and Future Prospects" shape.

- Before: *Despite its industrial and residential prosperity, Korattur faces
  challenges typical of urban areas. [...] With its strategic location and ongoing
  initiatives, Korattur continues to thrive as an integral part of the Ambattur
  industrial zone.*
- After: *Korattur is part of the Ambattur industrial zone.* (Name the specific
  challenges, with sources, in the section they belong to.)

A related dated habit (Medium, dated): a closing "Conclusion" section, or paragraphs
that end with *In summary*, *In conclusion*, *Overall* and restate what was just said.

### B5. Superficial -ing analyses - High
Present-participle tails bolted on to fake depth.

Watch: *highlighting..., underscoring..., emphasizing..., ensuring..., reflecting...,
symbolizing..., contributing to..., showcasing..., cultivating/fostering...,
encompassing..., enhancing...* appended to an otherwise complete sentence. Also the
non-participle forms *valuable insights*, *aligns/resonates with*.

Recent models attach the analysis to a named source (*Roger Ebert highlighted the
lasting influence*), whether or not the source says anything like it. Check the
source before keeping the attribution.

- Before: *The temple's color palette of blue, green, and gold resonates with the
  region's natural beauty, symbolizing Texas bluebonnets, the Gulf of Mexico, and the
  diverse Texan landscapes.*
- After: *The temple's palette is blue, green, and gold.* (Keep the symbolism only if
  a source attributes it to the designers.)

### B6. Fragmented headers - Medium
A heading followed by a one-line paragraph that just restates the heading.

- Before: `## Performance` / *Speed matters.* / *When users hit a slow page...*
- After: `## Performance` / *When users hit a slow page...*

### B7. Diff-anchored writing - Medium
Docs/comments that narrate a change instead of describing the thing as it is (unless
the doc is inherently version-scoped: changelogs, migration guides).

- Before: *This function was added to replace the previous O(n²) approach.*
- After: *This function uses a hash map for O(1) lookups.*

### B8. Rhetorical setups / signposting - Medium
Announcing the point instead of making it.

Watch: *let's dive in, let's break this down, here's what you need to know, what if
[reframe]?, here's what I mean, think about it, in this section we will discuss.*

- Before: *Let's dive into how caching works. Here's what you need to know.*
- After: *Next.js caches at several layers: request memoization, data cache, router
  cache.*

### B9. Colon and semicolon chaining - Medium
A claim, a colon, then its reason or elaboration (*X: Y*), or several clauses strung
on semicolons. One is ordinary; a doc full of them reads as one breathless sentence
per paragraph. It is the colon form of the dash tell, so a dash replaced by a colon
keeps the tell.

Fix: split it, and let a short connector carry the relation: *[what it does].
[Connector], [why].* Connectors that work: *That way*, *So*, *That is how*, *Because
of it*, *Like X*.

- Before: *No `npm install`: zero dependencies.*
- After: *There are no dependencies, so there is no `npm install`.*
- Before: *Layout is delegated to the browser: containers become flexbox or grid.*
- After: *Containers become flexbox or grid. That way, the browser does the layout.*
- Before: *`a.js` is the node types; `b.js` resolves the names; `c.js` lays out the
  page.*
- After: *`a.js` holds the node types. `b.js` resolves the names. `c.js` lays out
  the page.*

**Keep** a colon that introduces a list, a code block or an example, and the
`label: value` shape of a reference entry. Those announce structure rather than
chain a claim to its reason.

**Don't over-split.** Models from late 2026 on avoid dashes entirely and write short
sentences in a narrow band (roughly 8-20 words) with heavy period and comma use.
Wikipedia now treats that as a tell of its own. Split one chain where it helps the
reader, then check the paragraph still varies in length. Rejoining two short sentences
with *and*, *because* or *which* is often the better fix.

---

## C. Voice & tone

These are Voice-tier: flag only for expressive registers (essay, blog, personal,
marketing), never for reference/technical text, where neutral plainness is correct.

### C1. Soulless-but-clean prose - Voice
Technically tell-free, but every sentence is the same length, no opinion, no
first person, no uncertainty. Reads like a press release.

- Before: *The experiment produced interesting results. Some were impressed, others
  skeptical. The implications remain unclear.*
- After: *I don't know how to feel about this. Half the people I trust are thrilled;
  the other half think it's a parlor trick. I keep landing somewhere in between.*

### C2. Manufactured punchlines / staccato drama - Medium
Every sentence lands like a closer; short fragments stacked to fake momentum. One
short sentence for emphasis is fine; a run of them is engineered.

- Before: *Then it arrived. No preference for symmetry. No aesthetic prior. The old
  rules were gone.*
- After: *It changed the search because it didn't favor symmetry, which made some old
  assumptions less useful.*

### C3. Sycophantic / servile tone - High
People-pleasing filler, usually chatbot residue pasted into content.

Watch: *Great question! Certainly! You're absolutely right! I hope this helps! Let me
know if... Would you like me to...*

This also covers chatbot correspondence artifacts and prompt-refusal residue pasted
into content (*as an AI language model, I cannot..., I hope this email finds you
well*), and advice meant for the person who prompted it (*a Wikipedia-style article;
verify these figures before publishing; you can copy and paste this*). The phrase list
below is refreshed from Wikipedia by scripts/sync-wikipedia.py.

> AUTO-GENERATED COMMS - do not hand-edit below; refreshed by scripts/sync-wikipedia.py
<!-- SYNC:COMMS:START -->
as a large language model, as an ai language model, certainly,
great question, here is a, i cannot provide,
i hope this email finds you well, i hope this helps, is there anything else,
let me know, let me know if, of course, would you like me to,
you're absolutely right
<!-- SYNC:COMMS:END -->

- Before: *Great question! You're absolutely right that this is complex.*
- After: (drop; state the point.)

**Graded praise in correspondence - Medium.** The list above catches chatbot residue,
but the commoner case in real work is a *review or reply to a colleague* that opens
with a paragraph of escalating approval before the substance. Warmth toward a person
is legitimate and should survive; the tell is praise that is **multi-clause, graded,
and pre-emptive** - complimenting several things at increasing strength, then softening
the criticism before making it.

- Before: *Both proposals read well from the consumer side, and the two decisions that
  most affect us are the right ones: [X], and [Y]. Moving validation server-side is a
  straightforward win we're glad to absorb. Four notes, one of which we think is a
  genuine gap.*
- After: *The two decisions that most affect our client: [X], and [Y]. Great decisions.
  There just might be one gap.*

Compliment once, briefly, then get to the point. Also cut the pre-softened framing of
the criticism (*one of which we think is a genuine gap* → *There might be one gap*) -
hedging a concern twice reads as fear of raising it.

### C3b. Addressing a reader the document has no reason to address - Medium
Second person used as the default grammatical subject in reference prose, and the
inline-header form `**For you:**` / `**What this means for you:**` introducing a
consequence. Distinct from C3: there is no servility and no chatbot residue, so the
sycophancy list does not catch it. The tell is that the document keeps turning to face
someone, in a genre where nobody is being spoken to.

Reference prose has a subject already - the system. Naming a reader instead is the
model's reflex toward the chat register it was trained in, and it survives into docs
that will be read by people the writer never pictured.

- Before: *Six behaviours that change how portal-side symptoms map to API-side causes -
  things you would otherwise have to infer from our source.*
- After: *...what one would otherwise have to infer from portal source.*
- Before: *`**For you:**` a p99 latency spike is a user-visible failure.*
- After: *`**Net effect:**` a p99 latency spike is a user-visible failure.*

Two fixes, in order of preference: **recast to the system as subject** (usually shorter),
or **swap the addressing label for a non-addressing attention marker** - *Net effect*,
*Key point*, *Worth noting*, *Consequence*. Keep the label's function; drop the person.

**Keep second person where the genre is instructional.** A runbook step, a README
quickstart, and a tutorial all address an operator who is doing something right now, and
*"you"* is correct there. The tell is second person in a document that **describes** rather
than **instructs** - a behaviour note, a convention, an architecture doc, a postmortem.
Test: is the reader being asked to perform an action in the next minute? No → recast.

### C4. Conversational fake-candor openers - Medium
A theatrical pause-and-reveal before an ordinary claim.

Watch (as standalone hooks): *Honestly? Look, Here's the thing, The thing is, Let's
be honest, Real talk.*

- Before: *Is it worth it? Honestly? It depends how often you'll use it.*
- After: *Whether it's worth it depends on how often you'll use it.*

### C5. False agency - Medium
Inanimate things given human verbs to avoid naming the actor.

- Before: *The complaint becomes a fix. The decision emerges.*
- After: *The team fixed it that week. She decided to ship it.*

### C6. Copula avoidance - Medium
Elaborate constructions dodging a plain *is/are*.

Watch: *serves as, stands as, functions as, operates as, represents, marks, boasts,
features, maintains, offers* where *is/has* would do. Also *X refers to...* opening a
definition, which describes the term instead of the thing (*Catchment area refers to
the area...* → *A catchment area is the area...*).

- Before: *Gallery 825 on La Cienega Boulevard serves as LAAA's exhibition space for
  contemporary art. The gallery features four separate spaces.*
- After: *Gallery 825 on La Cienega Boulevard is LAAA's exhibition arm for
  contemporary art. There are four individual gallery spaces.* (The human-written
  version the AI edit replaced.)

### C7. Generic positive conclusion - Medium
Vague upbeat endings that commit to nothing.

- Before: *The future looks bright. Exciting times lie ahead on the journey to
  excellence.*
- After: (drop, and end on the last concrete fact. If there is a real plan, state it
  with its date and source.)

---

## D. Formatting & typography

### D1. Em / en dashes - High (dated: 2022 to late 2026)
One of the most reliable mechanical tells when paired with sales-y rhythm. Prefer a
period, comma, colon, or parentheses. Catch spaced ` - ` and double `--` too.

Newer models are tuned to avoid dashes altogether, so a dash-free text is not
evidence of a human writer. Their replacement habit, short sentences of even length,
is covered under B9.

- Before: *The policy - announced without warning - affects thousands.*
- After: *The policy, announced without warning, affects thousands.*

### D2. Mechanical boldface - Medium
Bolding phrases reflexively, or inline-header lists (`**Term:** sentence`).

- Before: *It blends **OKRs**, **KPIs**, and the **Balanced Scorecard**.*
- After: *It blends OKRs, KPIs, and the Balanced Scorecard.*

### D3. Title Case In Headings - Medium
Capitalizing every main word. Prefer sentence case.

- Before: `## Strategic Negotiations And Global Partnerships`
- After: `## Strategic negotiations and global partnerships`

### D4. Emoji decoration - Medium
🚀 / ✅ / 💡 studding headings and bullets.

### D5. Curly quotes - Low
`"..."` for `"..."`. Weak on its own (editors auto-curl); a tell only when stacked
with others.

### D6. Elegant variation - Medium (dated)
Cycling synonyms to dodge repetition (*the protagonist... the main character... the
central figure... the hero*). Pick one term and reuse it. Common in older models,
which penalised repeated words. Writers schooled in other languages are often taught
the same habit (see `false-positives.md`).

### D7. False ranges - Medium
*from X to Y* where X and Y aren't on a real scale.

- Before: *from the singularity of the Big Bang to the enigmatic dance of dark
  matter.*
- After: *the Big Bang, star formation, and dark matter.*

### D8. Hyphenated-pair overuse - Low
*data-driven, cross-functional, high-quality, real-time* hyphenated uniformly, even
in predicate position. Keep the hyphen when attributive (*a high-quality report*),
drop it after the noun (*the report is high quality*).

### D9. Unfilled placeholders - High
Template slots the model left for its user to fill, and the user didn't. Like a bad
citation, one is enough: humans rarely publish a literal `[Your Name]`.

Watch: bracketed slots (*[Your Name], [Article Title 1], [brief reason]*), parenthetical
ones (*(Add your channel URL here)*), constant-style tokens (`INSERT_SOURCE_URL_30`,
`PASTE_YOUTUBE_VIDEO_URL_HERE`, `SOURCE_PUBLISHER`), dates like `2025-XX-XX`, and
`example.com` subpages (`example.com/article`, `example.com/source1`) used as real
links.

**Keep** placeholders in a document that is itself a template, and `example.com` in
docs that are explaining a URL format.

---

## E. Over-explanation

The model's habit of never letting a claim stand alone. Each of these adds a clause
that defends, rates, or softens a point already made. Individually they look like
diligence; together they are the single biggest source of bloat in AI-written
technical docs, and the most reliable tell in prose that has no vocabulary problems
at all.

The habit is not confined to technical prose. In fiction and essays it surfaces as
narration that will not trust the scene - the beat lands, then a clause explains what
it meant. Same reflex, different costume, and there it costs implication rather than
lines.

**Register scope.** E1, E2, E3, and E5 apply in **any** register; each carries a
creative-register example below. E4 is **technical-only** - fiction has no rules with
rationales attached. E6 belongs to informational prose: reference, reports, articles.

These are **Medium** and cluster-judged. Read the *load-bearing clauses* guard in
`false-positives.md` before cutting any clause under this group. The test is **whose
objection the clause answers.** A reader who might otherwise go wrong - keep it. A
critic in the writer's head - cut it. In expressive registers the keep-test shifts:
ask whether the clause does **tonal or characterizing** work rather than whether it
prevents a mistake. A narrator who hedges may be hedging *in character*.

### E1. Defending a choice already made - Medium
Committing to something, then arguing the rejected alternative's merits so no one can
object. The choice plus one reason is complete.

In technical prose this is a recommendation followed by a defence of the option it
turned down. **The creative-register form is the same move without the vocabulary of
recommendations:** a character decides, or the narrator frames a decision, and the
prose then litigates the road not taken. There is no "recommendation" and no "reader
who might object" - but there is a writer who does not trust the choice to stand.

- Before: *Rendering the shell against a not-yet-known ability flashes affordances off
  then on; blocking on a splash costs a gate we don't have today. **Recommend
  blocking** - one round-trip on an internal tool.*
- After: *Rendering the shell against a not-yet-known ability flashes affordances off
  then on. Recommend blocking: one round-trip on an internal tool.*
- Before: *She took the coast road. The inland route would have been faster, and in
  better weather she might have chosen it, but the coast road was the one she knew.*
- After: *She took the coast road. It was the one she knew.*

Also: *Two viable shapes; pick one when building* → *Two options.* Do not narrate that
a choice is a choice - in either register.

### E2. The reassurance clause - Medium
A trailing qualifier that pre-empts an objection nobody raised. Often signalled by
*rather than*, *though*, *but*, *not X*, appended after the point is complete.

In expressive registers this is the commonest E tell and the most damaging, because
the clause usually explains the thing the scene just did. The beat lands, then the
narration turns around and glosses it. Cutting restores the implication.

- Before: *That is a display bug rather than a data-loss bug, since `permissions.ts` is
  explicit the client is not a security boundary - and it is what makes the
  `/current-user` call mandatory.*
- After: (drop entirely; the preceding sentence stated the effect.)
- Before: *a small loss, but one we'd feel during demos.*
- After: *a small loss.*
- Before: *He put the photograph back in the drawer, though not because he had stopped
  wanting to look at it.*
- After: *He put the photograph back in the drawer.*
- Before: *She said nothing, which was not the same as agreeing.*
- After: *She said nothing.*

The *rather than* form overlaps B2 (negative parallelism). File it here when it trails
a finished point, under B2 when the contrast is the sentence's whole structure.

**Creative-register guard.** A trailing qualifier that *reverses* or complicates the
sentence is doing work - keep it. The tell is the qualifier that merely reassures the
reader they read correctly. *"She said nothing, and went on drying the plate"* adds;
*"She said nothing, which was not the same as agreeing"* explains.

### E3. Rating your own material - Medium
Grading the thing being described instead of naming it. The model praises its source,
its own ordering, and its own proposals.

The creative-register form is **asserting significance instead of earning it**: the
narration tells you a moment was rare, telling, or unforgettable, which is the writer
grading their own scene. If the moment works, the label is redundant; if it does not,
the label will not save it.

Watch (technical): *exactly right, pins it precisely, the natural fit, genuinely new,
worth more than, and rightly so, correctly notes* - and headings that judge (*the item
X misses*, *staler still*).

Watch (expressive): *it was a rare thing, something she would never forget, the moment
that changed everything, more telling than anything he could have said, in a way that
mattered.*

- Before: *DESIGN-07 pins the break site **exactly right**.*
- After: *DESIGN-07 pins the break site.*
- Before: *`sessionStorage` **is the natural fit** - per-tab and dies with the tab.*
- After: *`sessionStorage` looks right here: per-tab, and dies with the tab.*
- Before: *Ordered **so each builds on the last**.*
- After: *Ordered by dependence sequence.*
- Before: *He laughed, and it was the first time she had heard him do it - **a rare
  thing, and one she would remember for years.***
- After: *He laughed. She had not heard him do it before.*
- Before: *The kitchen still smelled of woodsmoke, **a detail more telling than
  anything he might have said**.*
- After: *The kitchen still smelled of woodsmoke.*

**Distinguish from a narrator with a real opinion.** A first-person or close-third
narrator *is allowed to judge* - that is characterization, and cutting it flattens
voice. The tell is judgment in the authorial seat, praising the material rather than
revealing the person seeing it. *"It was the best meal of my life"* from a narrator
is voice; *"it was a genuinely remarkable meal"* from nowhere is a grade.

### E4. Explaining the rule after stating it - Medium, technical registers only
A rule, then a sentence on why the rule is the rule. Distinct from recording *why a
decision was made* (which is often load-bearing - see the guard above): this is
reasoning about the instruction's own correctness. Does not apply to fiction or
personal essays, which have no instructions to justify.

- Before: *⚠️ **Not "DESIGN-08 approved" - `token_mint.py` actually deleted.** Between
  those two moments the endpoint is still live, so a doc saying it's gone would be
  wrong in the dangerous direction: it reads as "that doesn't exist" while someone may
  still be using it.*
- After: *⚠️ **`token_mint.py` actually deleted from the gateway,** not the design doc
  being officially settled.*

The same move in a README describes a design by its principle instead of by what the
reader can rely on. Replace the abstract *why* with the concrete consequence:

- Before: *It is made to be syntax only, to separate responsibilities.*
- After: *It handles syntax only. Which types and props are valid is left to the
  validator.*

### E5. Emphasis quoting and scare-italics - Low
Italicising or quoting a phrase already carried by the sentence. The emphasis marks
tell the reader that a word matters instead of putting it where it lands. Flag only
alongside other E-group findings.

- Before: *scopes the client at *two files plus one header line*.*
- After: *scopes the client at two files plus one header line.*
- Before: *She had not been invited. She had *arrived*.*
- After: *She had not been invited. She had arrived.*
- Before: *It was, in a sense, a kind of "homecoming."*
- After: *It was a homecoming.*

**Keep italics that do a job:** titles, foreign terms, a genuine stress that changes
the reading (*I* never said that / I never said *that*), and interior monologue set in
italics by convention. The tell is decorative emphasis on a word the sentence already
stresses.

### E6. Source disclaimers and corrective framings - Medium
Telling the reader how to read the material instead of giving it to them. Wikipedia
lists this among the commonest signs in current AI text. It comes in two forms.

**Gap disclaimers** draw attention to missing information, often followed by a guess
at what it "likely" is: *while specific details are limited, not widely documented,
is limited in the provided sources, based on available information.*

**Corrective framings** (the form recent models favour) warn against a reading nobody
proposed: *should be treated as X rather than Y, should be distinguished from, does
not by itself establish, should not be confused with.* The older form is the didactic
aside: *it is important to note/remember that, it is crucial to differentiate.*

- Before: *Claims concerning its miraculous suspension should be treated as
  religious tradition rather than as archaeological explanation.*
- After: *Religious tradition holds that it is miraculously suspended.* (Attribute
  the claim to whoever makes it; the reader can weigh it.)
- Before: *The guidance explains why subsurface conditions require separate attention
  from visible planting. It does not establish that Benjakitti has a particular
  contamination problem or groundwater configuration.*
- After: *The guidance explains why subsurface conditions require separate attention
  from visible planting.*
- Before: *While specific details about Kumarapediya's history or economy are not
  extensively documented in readily available sources, ...*
- After: (drop; say nothing, or find a source.)

**Keep** a caveat that a reader would otherwise get wrong: a real, documented dispute
over a date, a name genuinely confused with another (a hatnote), a known limit of the
only available source. The test is the same as E2: whose misreading does it prevent?
A real one, keep it. A hypothetical one, cut it.
