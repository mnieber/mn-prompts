# The development workflow

A new feature goes through five phases. Each phase is a separate task: I tell you which one we're working on.

The paths below assume a flat `spec` directory. When `spec` has a subdirectory per topic (see
[writing specs](./app-write-specs.md)), they are relative to the topic directory (e.g.
`extra/spec/<topic>/design/test_plan.md`).

`RULE`: dont insert cross-references (e.g. to milestones) into the spec documents or the code. These cross-references are not helpful and easily go stale. The one exception is the design notes of a draft scenario (see below): they are dropped at the end, so their milestones may refer to the groups of the flow chart, and to other scenarios.

## Fast-tracking and brief-mode

I can ask you to fast-track a feature to a phase, e.g. "fast-track to the tests". You then do all the phases from
the current one up to and including that phase, in one go, without stopping for my reviews in between.

- Fast-tracking skips my reviews, not my answers: when questions come up (in any phase), still stop and ask me, and
  continue once I have answered. Ask about everything that would change the design or what the tests assert.
- Where a phase tells you to ask me about a minor design choice (one with a clear best option), you may pick the
  answer that you would have proposed, and record it in the draft scenario as usual.
- When you reach the end of the fast-tracked phase, list the decisions that you made on my behalf, and ask me to
  review the result. For each decision, also list the alternatives that you didn't pick, so that I can ask you to
  switch to one of them.

I will ask you to use brief-mode when I anticipate that the design notes and the test-plan are not going to be
interesting to me. In that case you can keep them very brief and just write down the essentials there so that they can serve you
in the next phases.

## The status of a scenario

Each scenario has a status, on the first line of its markdown (e.g. `Status: drafted`):

- `drafted`: the scenario describes features that are designed, but not yet covered by the test plan.
- `planned`: the test plan covers all the changes in the scenario, but the code isn't written yet.
- `done`: the scenario describes what was built.

A scenario goes from `done` (or from nothing, when it is new) to `drafted` in the design phase, from `drafted` to
`planned` in the test plan phase, and from `planned` to `done` in the scenarios phase. A scenario with the status
`drafted` or `planned` is called a draft scenario.

The changes of a draft scenario are its diff with the last commit in which it had the status `done` (for a new
scenario: the whole file). A draft may hold several features: they are all part of its changes, and the scenario
only goes back to `done` when all of them are built.

`RULE`: a scenario only goes from `done` to `drafted` when its `done` version is committed. When it isn't, ask me to
commit it first.

## 1. Design

The new features are designed in draft scenarios (`extra/spec/scenarios/`) that describe what the user does, what
should happen, and the decisions that were made. A feature is designed in a new scenario, in existing scenarios, or
both: write the new behaviour into the scenarios where it belongs, as they will read when the feature is done, and
set their status to `drafted`. A draft scenario has the layout of a final scenario (see
[writing specs](./app-write-specs.md)), with an extra `## Design notes (to be dropped)` section at the end of its
markdown. A new draft scenario has no `run_scenario` function yet; in an existing scenario, the `run_scenario`
function is brought up to date in the scenarios phase.

`RULE`: don't decide on the code units in the design phase: the tests decide them (see the test plan). The flow chart
and its call-outs describe the workflow and the features. Only name a code unit that already exists, when it helps
to understand the flow.

`RULE`: when I ask you to review a design then focus on weaknesses and gaps in the main features and workflows. Details and less important edge-cases can be identified later.

### The layout of a draft scenario

`RULE`: write a draft scenario in this layout (see the example in
`examples/bookie/extra/spec/scenarios/s020_a_user_exports_a_book/scenario.py`):

- The introduction and the diagram (with its call-outs) are written as in a final scenario. The flow chart groups
  its steps in titled subgraphs, one per goal (e.g. `subgraph export ["Write the export file"]`). The call-outs
  stay short: they describe the main design, and they are brought up to date when the draft is converted into the
  final scenario.
- The `## Design notes (to be dropped)` section holds what the final scenario leaves to the tests, or that is only
  needed while the feature is being made:
  - Each milestone is a numbered `###` section, named after what the user does (e.g. `### 2. Alice exports a book
    that was exported before`). Under the title, a `Groups:` line names the subgraphs of the flow chart that the
    milestone covers.
  - The milestone is a flow chart of the steps of the workflow (see "The milestone charts" below): what the user
    does, and what should happen. Use example people and data (Alice, Bob, a concrete title).
  - A call-out in the chart, attached to the step that it belongs to, adds the rules and technical choices of that
    step (e.g. how a file name is derived), and the edge-cases, marked with `Edge-case:`, which describe what
    happens when something goes differently (e.g. the file exists, the disk is full). Keep these out of the steps
    of the chart, so that the steps stay the main story.
  - The section ends with a `### Other decisions` section: one bullet per decision that the charts don't show
    already, with the alternative(s) that were not chosen, and "(the user's choice)" when I made the decision. A
    decision that a chart shows (the diagram or a milestone chart, with their call-outs) is not repeated here.
    Open questions also go here, marked as open, with a proposal.

```markdown
## Design notes (to be dropped)

### 2. Alice exports a book that was exported before

Groups: "Write the export file".

(the milestone chart, see below)

### Other decisions

- Export is an option of `create-book`, since Bookie doesn't store books (the user's choice). Alternative: store the
  books, and add an `export-book` command.
- Open: can a user export a single chapter? Proposal: no, only whole books.
```

### The milestone charts

`RULE`: write the chart of a milestone in this format:

- It is a `flowchart TD`. A rounded start node (`(["..."])`) says who starts the milestone, and in which situation.
  The labels of the arrows say what the user does, and the boxes what the app does in response. A short milestone
  has a short chart; a milestone with a single step has a chart with a single arrow.
- Each call-out is a node with the class `note`, joined to its step with a dotted line (`step -.- note_1`). It has a
  bold title, which states the point of the call-out (as in the call-outs of a scenario), and a bullet (`•`) per rule,
  choice or edge-case. Only edge-cases get a label (`Edge-case:`). A step may have more than one call-out, e.g. to
  keep the call-outs of one topic together.
- The text of a call-out is broken into lines of at most about 112 characters with `<br/>`; a continuation line of
  a bullet starts with `#nbsp;#nbsp;`. The first line of the chart raises the width at which Mermaid wraps a label
  (it is 200px by default), so that the call-outs are as wide as their lines. The chart ends with the `classDef`
  of the call-outs.
- In the labels, write a double quote as `#quot;`, `<` as `#lt;` and `>` as `#gt;`, and inline code as
  `<code>...</code>` (Mermaid doesn't render backticks). Don't use a Mermaid keyword (e.g. `end`, `call`) as the id
  of a node.

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 900}}}%%
flowchart TD
    start(["Alice has exported The Lorem Book before"]) -- "Alice exports The Lorem Book again" --> ask["Ask whether to overwrite the_lorem_book.md"]
    ask -- "Alice confirms" --> write["Overwrite the file"]
    note_1["<b>The file name follows the title</b><br/>• The file name is the title of the book in snake case.<br/>• Edge-case: with <code>--yes</code>, Bookie overwrites the file without asking."]:::note
    ask -.- note_1

    classDef note fill:#fdf6e3,stroke:#c9a227,color:#333,text-align:left
```

### The glossary

The important concepts of the project are described in a glossary (`extra/spec/design/glossary.md`). Unlike the
design notes, the glossary is never emptied: it describes the concepts of the whole project, not only of the feature
that is being designed.

`RULE`: when a design introduces a new concept that seems important (e.g. a term that the specs, tests or code will
use, or that a reader needs to know to understand the design), add it to the glossary. When a design changes the
meaning of a concept that is already in the glossary, update its entry. Create the glossary if it doesn't exist yet.

Each entry is a `###` heading with the name of the concept, followed by a short description of what it is and how
it relates to other concepts. Keep the entries in alphabetical order.

```markdown
# Glossary

### Library

The collection of books of a user. A book belongs to exactly one library.
```

## 2. Test plan

Translate the draft scenarios into a test plan (`extra/spec/design/test_plan.md`) that contains a high-level
description of the tests. Group the tests in batches (one feature or group of related features per batch). In this
phase we only write and review the test plan: no tests are written yet.

- Find the changes of each draft scenario with `git diff` (see "The status of a scenario"). The test plan covers
  every change: each one is tested by a test of the plan, or the plan says why it needs no test (e.g. it only
  rewords the scenario).

- Before writing a batch, ask me about the design choices that change what the tests assert, and propose an
  answer. I often refine the proposal.
- Record every decision in the draft scenario (in its design notes, or in its flow chart and call-outs when the
  decision changes the workflow), so that the draft scenarios stay the single description of the design.
- Per batch, the test plan lists the test files, and the code units (e.g. action files, rules files, and the errors
  that they define) that the tests exercise. The tests are the spec of the code structure: what they import (e.g. the
  action file that defines an error) implies which code units exist and where they live. Browser tests import no app
  code; there, the urls, component names, fake endpoints and field labels that they use play this role.
- Ask me to review the test plan when it's done. When I have approved it, set the status of the draft scenarios to
  `planned`.

`RULE`: after generating the test-plan you don't need to summarize it for me.

`RULE`: while a scenario is `planned` (in the tests and code phases), every change to the scenario also updates the
test plan, in the same step, so that the test plan keeps covering all the changes of the scenario.

## 3. Tests

Write all the tests of the test plan, batch by batch. The tests follow the workflow-test skill file of the layer
(for Python: the `py-write-workflow-tests` skill; for React apps: the `fe-write-workflow-tests` skill). All the tests
are written before the code exists, so they stay disabled until their code is written.

- When writing a test raises a design choice that the draft scenarios don't settle, ask me, and record the decision
  in the draft scenario.
- When a test deviates from the test plan (e.g. a test is split in two files), update the test plan.

## 4. Code

You write the code that makes the tests pass, following the skills of the layer.

- Read the draft scenarios and the tests of the feature first.
- Enable the new tests in batches, and make each batch pass before you continue.
- Run the whole test suite at the end. Don't run tests that cost money (e.g. e2e tests that call an external
  service) without asking.
- When the draft scenarios and the tests don't settle a choice, pick a sensible option, and mention it in your report. When the choice matters to the design, ask.
- When such a choice adds behaviour that no test covers, say so in your report.

## 5. Scenarios

The draft scenarios are converted into final scenarios, which describe the high-level workflows and features that
were built (see [writing specs](./app-write-specs.md)). Edge cases and details are left to the tests.

- Split the work in one or more suitable batches (as you see fit), and ask me to review each batch.
- To convert a draft scenario into a final scenario:
  - Bring the introduction, the flow chart and its call-outs up to date with what was built: the decisions that
    were made in the later phases, including the choices that were made in the code phase.
  - Move what the reader needs to understand the high-level design from the design notes into the call-outs of the
    flow chart. The rest is covered by the tests.
  - Add the `run_scenario` function (or bring it up to date), with the code units of the feature.
  - Remove the `## Design notes (to be dropped)` section.
  - Set its status to `done`.
- A new draft scenario may also be merged into an existing scenario, when that reads better.
- These changes describe what was built, so they don't update the test plan.
- When no draft scenario is left, the feature is done. The glossary is not emptied: check that the concepts of the
  feature are in it, and that their entries match the final design.
- Format the scenario files with `black`. Don't render them with sunya: I do that myself.
