# Writing specs

When writing a scenario spec file, please follow the examples in the `spec` directories of the examples directory.

`RULE`: spec files should not document previous versions of the system. Especially when you change a spec, avoid referring
to the old solution (e.g. don't write down how the new solution improves on the old solution).

## The goal of spec files (VERY IMPORTANT)

The goal of the specification files is to make the high-level design understandable. The specification files do mention specific functions and models that are used in the source code when these are important for understanding the high-level design (and when this will later help the reader of the source code to understand it). However, it tries to strike a balance and avoids mentioning non-essential details.

`RULE`: a scenario describes the high-level workflow and the features that the user sees. Edge cases and details
(e.g. the exact error for each invalid input, or the order of the checks) are left to the tests, which the reader
can consult.

## There are no explicit module spec files

Modules are defined implicitly through the scenario spec files. All code-unit declarations are made implicitly in the scenario files by referencing module paths such as `c.Books.Actions.CreateBook`, which implies that the books module has an Actions section with a CreateBook action.

## The layout of the spec directory

A `spec` directory has one of two layouts:

1. Flat: the `design` and `scenarios` directories are directly inside `spec`.

```
extra/spec/
├── design/
└── scenarios/
```

2. Per topic: `spec` has a subdirectory per topic (e.g. `changelog` and `release_notes`), and each topic has its
   own `design` and `scenarios` directories.

```
extra/spec/
├── changelog/
│   ├── sunya.config.yaml
│   ├── design/
│   └── scenarios/
└── release_notes/
    ├── sunya.config.yaml
    ├── design/
    └── scenarios/
```

   Each topic has its own `sunya.config.yaml`, and the root `sunya.config.yaml` lists all of them:

```yaml
configs:
  - extra/spec/changelog/sunya.config.yaml
  - extra/spec/release_notes/sunya.config.yaml
```

`RULE`: in the per-topic layout, ask me which topic we're working on when it's not clear from the task, and
put new scenarios in the scenarios directory of that topic. Don't add a new topic without asking. When you add a
topic, also add its `sunya.config.yaml` to the `configs` list of the root `sunya.config.yaml`.

In the rest of the skill files, paths such as `extra/spec/scenarios/` refer to the flat layout; in the per-topic
layout read them as `extra/spec/<topic>/scenarios/`.

## Specs import from the sunya package

The sunya package can be used to render the spec to Markdown files. However, for our purposes, we can leave this step out of consideration.

### The External module

The `External` module is a special virtual namespace used only for external actors in scenarios, such as `c.External.Actors.User`. This module does not correspond to a code-unit in the code-base that we're directly working on.

## The scenarios

Each scenario file contains:

1. A `run_scenario()` function that describes the scenario logic using the sunya Python DSL.
2. A `markdown_node` with a structured markdown section. This markdown section has a fixed format: a short
   description, and a **Diagram** section (a flow chart with call-outs).

`RULE`: by default, the diagram of a scenario is a flow chart, as described below. Only use the sequence-diagram
format (see the `app-write-sequence-diagrams` skill) when I ask for it.

### Draft scenarios

Each scenario has a status (`drafted`, `planned` or `done`) on the first line of its markdown (see the
[development workflow](./app-apply-development-phases.md)). In the design phase, a new feature is described in draft
scenarios: new or existing scenario files with the status `drafted`, whose markdown ends with a `## Design notes (to
be dropped)` section. A new draft scenario has no `run_scenario` function yet. In the scenarios phase, the draft is
converted into a final scenario: the design notes are removed, the `run_scenario` function is added or brought up to
date, and the status becomes `done`. See `examples/bookie/extra/spec/scenarios/s020_a_user_exports_a_book/scenario.py`
for an example of a draft scenario.

## Numbering

Except in legacy spec directories, the scenarios are numbered with three digits, and the initial scenarios use
decadal numbering: s010_foo, s020_bar, s030_baz, etc. This leaves room to insert other scenarios later
(s005_hello). With three digits, the scenarios stay in order when they are sorted by name, also past s090.

### The run_scenario function

The `run_scenario` function describes the scenario by:

- Assigning roles to module code-units using `r.<role> = c.<Module>.<Section>.<CodeUnit>`
- Describing goals and steps using `with goal()...` blocks and `the(...)` / `it()` step expressions

#### Goals

Every step must be nested inside a top-level goal. Goals are written as `with` blocks:

```python
with goal().create_a(r.result).using_the(r.foo):
    the(r.actor).does_something_with(r.foo)
```

#### Steps

Steps describe what each participant does. Every step starts with either:

- `the(r.actor).does_something()` — when naming a specific actor
- `it().does_something()` — as a shorthand referring back to the nearest preceding `the(...)` expression

Steps can be nested using `with`:

```python
with the(r.frontend).calls_the(r.action).with_the(r.form):
    it().validates(r.form)
    it().creates(r.result)
    it().returns(r.result)
```

### The markdown section

`RULE:` The markdown section starts with a short description that should not duplicate the details that are already described in the diagram and its call-outs. Avoid explaining the flow in the introduction and then explaining it again in the diagram.

`RULE:` Don't insert cross-references to other scenarios, as these go stale quickly. Instead, assume that the reader will find the related scenarios on their own.

The markdown section uses this fixed structure:

````
A short description of the scenario.

## Diagram

\```mermaid
%%{init: {"flowchart": {"wrappingWidth": 900}}}%%
flowchart TD
    start(["The user does X"]) --> check{{"Is Y the case?"}}:::choice
    check -- yes --> done["Show Z"]
    check -- no --> step_a

    subgraph goal_a ["Achieve goal A"]
        step_a["Do A ⓘ"] --> step_b["Do B"]
    end

    step_b --> done

    click step_a call note() "
        <b>A claim about doing A</b>
        <br/>• A rule or choice that the reader needs to know."

    classDef choice color:#c9a227
\```
````

### The flow chart

The flow chart shows the workflow of the scenario as the reader would explain it: what triggers it, the choices
along the way, and what the user ends up with. It reads top to bottom (`flowchart TD`).

- The flow starts with a stadium-shaped node (`id(["..."])`) for what triggers the scenario, usually what the user
  (or another actor) does.
- A step is a box (`id["..."]`) with a short sentence: an instruction (e.g. "Create the local proxy") or what an
  actor does (e.g. "The user sets the user name"). Use plain language, and mention a code-unit only when it helps to
  understand the flow (e.g. "Show the WelcomeView").
- A choice is a hexagon with a question (`id{{"Is this the first start?"}}:::choice`). Its edges are labelled with
  the answers (`-- yes -->`, `-- no -->`, or `-- "the user cancels" -->`).
- A loop, or a retry, is an edge back to an earlier node: from a choice (e.g. `more -- yes --> paragraph`), or
  labelled with when it happens (e.g. `error -- "the user tries again" --> question_call`). When the loop doesn't
  matter to the flow, a single step says that it is done for several items (e.g. "Fetch each new document").
- The steps that achieve a goal of `run_scenario` are grouped in a `subgraph`, named after the goal (e.g.
  `subgraph start ["Start the local proxy"]`). Steps outside a goal (such as the trigger and the steps that connect
  the goals) stay outside the subgraphs.
- When no arrow crosses the border of a subgraph, Mermaid lays it out sideways: start that subgraph with a
  `direction TB` line.
- The node ids are short snake_case names (e.g. `has_settings`).
- When the chart has choices, it ends with `classDef choice color:#c9a227`, which colours them.
- A scenario with independent goals (e.g. editing and deleting a blog post) has a trigger per goal, so that the
  chart has several starting points.
- When the chart gets too wide (e.g. several triggers or long branches next to each other), split it into several
  charts under `## Diagram`, each under a `###` heading named after its goals. Within a chart, prefer one trigger
  with a choice (e.g. "What does the participant do?") over several triggers next to each other, and keep the
  labels of parallel branches short.

`RULE`: keep the nodes short. What the reader needs to know beyond the step itself goes into a call-out of the step
(see below).

`RULE`: break the text of a node that is longer than 50 characters into lines of about equal length with `<br/>`,
preferably after a comma (e.g. `"Store the pending updates<br/>and the message in the chat"`). Long lines make the
whole chart wider, and its text smaller. (The first line of the chart raises the width at which Mermaid itself wraps
a text, which is 200px by default.)

### The call-outs

A call-out adds to a step what the reader needs to know about it: a rule, a choice that the user sees, or a reason.

- A call-out is a pop-over: the reader sees it when the mouse hovers the step. It is written as the tooltip of the
  step: `click <step> call note() "<text>"`. The name `note` has no meaning, but Mermaid needs one.
- The text of a step with a call-out ends with ` ⓘ`, so that the reader knows that there is something to hover.
- It has a bold title, which states the point of the call-out (e.g. `<b>Copies cannot be recalled</b>`), and
  optionally a bullet (`<br/>• ...`) per rule or choice. A call-out whose title says it all has no bullets.
- A step has at most one `click` line, since Mermaid only keeps the last one. When a step has several call-outs,
  they are in the same text, and each next title starts with `<br/><br/>`.
- A call-out that belongs to several steps is repeated for each of them.
- The title and each bullet start on a new line of the source, indented by 8 spaces, and long lines are wrapped. The
  pop-over ignores these line breaks: only `<br/>` starts a new line in it.
- The `click` lines come after the steps, in the order of the steps, and before the `classDef` lines.
- In a call-out, write a double quote as `#quot;`, `<` as `&lt;` and `>` as `&gt;`, and inline code as
  `<code>...</code>`. (In the text of a node, `<` is `#lt;` and `>` is `#gt;`.) Mermaid doesn't render backticks.
- When the step already links to a page, the call-out replaces the tooltip of the link:
  `click <step> href "<url>" "<text>"`.

Sunya adds the style of the pop-overs to the rendered document, so don't add it to the scenario.

`RULE`: the chart must make sense without its call-outs, since they are hidden until the reader hovers the step (and
in print). Put what the reader can't miss in the steps, the choices or the description of the scenario.

`RULE`: a call-out explains the high-level design, not the edge cases (see the goal of the spec files), and only the
technical details that the reader of the scenario needs to understand the workflow and the features. Leave out code
units, storage details and mechanisms that the reader doesn't need: the tests and the code describe them, and an
architecture decision belongs in an architecture document (e.g. an ADR card) when the project has one. Only add a
call-out to a step when there is something to explain.

`RULE`: don't use footnotes, unless a point can't be made in a call-out (e.g. a table, or an explanation that
needs several paragraphs). Such a footnote is a `####` section under `### Footnotes` after the diagram, named
`[n] - <claim>`, and its step ends with the marker `[n]`.

### The sunya DSL

Common patterns:

- `with goal().do_something(r.thing):` — a goal grouping steps
- `the(r.actor).calls(r.action).with_the(r.form)` — actor calls an action
- `it().creates(r.thing)` — creates something (shorthand for the nearest `the(...)`)
- `it().returns(r.thing)` — returns something
- `it().raises(r.error).if_something()` — raises an error conditionally
- `with the(r.actor).calls(r.action).with_the(r.form):` — a step with nested substeps
