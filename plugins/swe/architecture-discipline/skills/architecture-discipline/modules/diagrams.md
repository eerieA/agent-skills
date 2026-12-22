# Diagrams people can read

A diagram is worth having when it answers a question faster than the text does. Start from the
question.

## 1. Choose the question, then the type

| The reader asks | Draw |
|---|---|
| What are the parts, and how do they fit together? | Component map |
| What does this system talk to? | Context diagram: the system as one box, with everything outside around it |
| What happens, in what order, when X occurs? | Sequence diagram, one scenario each |
| What runs where? | Deployment diagram |
| What states can this be in? | State diagram |
| What is stored, and how is it related? | Entity-relationship diagram |

One diagram answers one question at one level of detail. A map that mixes services with
functions, or structure with the steps of a request, should be two diagrams. For most projects,
one component map is the first diagram to draw, and often the only one needed.

Skip the diagram if a sentence or a short table says it: three parts in a row don't need boxes.

## 2. Collect the facts before drawing

List the parts and connections from the code first:

- **Imports** give the static dependencies.
- **Wiring** gives what imports miss: callbacks, events, watchers, dependency injection,
  messages, routes. Read the place where the program is put together. A connection that runs
  *back* up the layers is usually wired this way, and it is easy to leave out.
- **The outside**: files, databases, services, operating system features, and other programs or
  people that touch the same data. These often explain why the design is the way it is.

Check each limit you plan to write in a box. "Only X does Y" is a claim about every other part,
so search for a counterexample.

When you improve an existing diagram, check its arrows too. Don't assume they are still true.

## 3. Write the boxes

Up to three things, in this order:

1. **The role**, in bold and plain words: "Order store", not `orders.ts`
2. **Where it lives**: the file or folder, so the reader can go there
3. **What it does, or what it must not do**, in a few words

Limits are often the most useful line in the diagram: "Never touches the database", "Display
only, not a security check". They carry the design's intent, which boxes and arrows can't show.

Group small files that play one role into one box. A file with no part in the question gets no
box. Past about 20 boxes, group more, or split the diagram.

## 4. Group by layer

Put boxes in named groups that match how the system divides: by layer, process, or owner. Order
them so the main flow runs one way, usually top to bottom, with stored data and outside systems
at the edge. Three to five groups is typical.

## 5. Label the arrows

- **Say what passes along it**: "typed text", "order id", "read, write, watch". Leave a label
  off only when the two boxes make it obvious.
- **Give arrows one meaning**, such as "uses", and state it in the text above. Draw a different
  relationship, such as "implemented by", with a different line and a label.
- **Use a two-way arrow** when data really goes both ways and one label covers it.
- **Draw the main arrows only.** Helpers used everywhere would add a line to every box: leave
  those out, and say so in one sentence below the diagram.

An arrow for every relationship gives a complete picture that nobody can follow.

## 6. Use colour for kind

- Give each colour a meaning: stored data, something outside the system, the one or two boxes
  that matter most. Everything else stays neutral.
- Don't rely on colour alone. Pair it with a shape or line style, such as cylinders for data
  and a dashed outline for things outside.
- Where you set a fill, set the text colour too. Otherwise a reader's dark theme can put light
  text on your light box.
- Leave the background and the font to the page.

## 7. Keep out what goes stale

No status ("in progress", "settled"), version numbers, dates, ticket ids or counts, and nothing
unbuilt. Move long notes into the text. If a decision needs explaining, link to its record.

## 8. Render it and look

Diagram code that parses can still be unreadable. Always render it and look at the image:

- If the project or machine already has a renderer, use it: Mermaid's own CLI
  (`mmdc -i map.mmd -o map.png`), PlantUML, or a small local HTML page that loads the project's
  `mermaid.min.js`, screenshotted with a headless browser. Ask before installing anything.
- **Don't send the diagram to an online renderer** without asking. It describes a private system.
- Check it in both a light and a dark theme if its home supports both.
- Keep render files out of the repo.

| What you see | What to try |
|---|---|
| An arrow passes behind a box | Reorder the lines that declare the boxes or arrows; layout follows the order |
| An interface sits below the things that implement it | Point the arrow from the interface, labelled "implemented by" |
| A group drifts far to one side | Look for an arrow running backwards, and check the drift is worth what it shows |
| Text wraps in odd places | Break lines yourself, and shorten |
| Lines cross everywhere | Remove minor arrows or merge boxes before trying layout tricks |

Two or three rounds is normal. Stop when a newcomer could follow the main flow. Other renderers
will place things slightly differently, so don't tune for exact positions.

## 9. Put words around it

Above: what the arrows mean, what the colours mean, and where paths start from. Below: only what
the picture can't show, including what was left out. If a sentence repeats a box or an arrow,
delete the sentence.

## Example

An invented shop service, showing the pieces together:

```mermaid
flowchart TD
    subgraph UI["Web app"]
        Pages["<b>Pages</b><br/>web/pages/<br/>Catalogue, basket, checkout"]
        Client["<b>API client</b><br/>web/api.ts<br/>The only code that calls the server"]
    end

    subgraph Server["Server"]
        Routes["<b>Routes</b><br/>server/routes/<br/>Checks input and sign-in.<br/>No business rules"]
        Orders["<b>Order service</b><br/>server/orders.ts<br/>Runs each order from<br/>basket to paid"]
        Rules["<b>Pricing rules</b><br/>server/pricing.ts<br/>No I/O"]
        Pay{{"<b>Payments interface</b><br/>server/payments.ts"}}
        CardPay["<b>Card adapter</b><br/>server/card.ts"]
        FakePay["<b>Test adapter</b><br/>server/fake.ts"]
    end

    DB[("<b>Database</b><br/>orders, products")]
    Provider(["<b>Card provider</b>"])

    Pages -->|basket, order| Client
    Client -->|JSON over HTTPS| Routes
    Routes -->|valid order| Orders
    Orders -->|items| Rules
    Orders -->|charge, refund| Pay
    Orders <-->|orders| DB
    Pay -. implemented by .-> CardPay
    Pay -. implemented by .-> FakePay
    CardPay -->|charge| Provider
    Provider -->|payment result| Routes

    classDef part fill:#eef1fb,stroke:#7a86b8,color:#1c2233
    classDef data fill:#e3f3ea,stroke:#5f9c7b,color:#1c2233
    classDef outside fill:#f1f1f1,stroke:#888,color:#1c2233,stroke-dasharray:4 3
    class Pages,Client,Routes,Rules,CardPay,FakePay part
    class DB data
    class Provider outside
    style Orders fill:#3355dd,stroke:#2440b0,color:#fff
    style Pay fill:#ffe9b3,stroke:#c79a2e,color:#1c2233
```

The text above it would read: "The main arrows show who uses what, labelled with what passes
along them. Blue is the centre of the system, yellow is an interface, green is stored data, and
the dashed box is outside the system."

## Mermaid or PlantUML

Use what the project uses. For a new one, Mermaid renders directly on GitHub and in many
Markdown tools. PlantUML gives more control over layout, but usually needs a build step or an
image file next to the source.

Mermaid flowchart details:

- Put labels in double quotes when they contain brackets, commas or other punctuation.
- Don't name a node `end` in lowercase: it is a keyword.
- Use `<br/>` for line breaks.

## Checklist

- [ ] It answers one question, at one level of detail
- [ ] Every box and arrow was checked against the code, including wiring that imports don't show
- [ ] Boxes have a role name and a path, and limits where they matter
- [ ] Arrows are labelled, and their meaning is stated
- [ ] Colours and line styles are explained
- [ ] No status, dates or unbuilt parts
- [ ] Rendered, looked at, and readable in the themes it will be seen in
- [ ] What was left out is stated
