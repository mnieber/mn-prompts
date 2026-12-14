import sunya

scenario = sunya.add_scenario("s020_a_user_exports_a_book")

markdown_node = sunya.add_markdown_node(scenario, "A user exports a book")

markdown_node.markdown = """
A user exports the book that Bookie creates to a file, so that they can read it in another program. Bookie writes
the book in Markdown or as plain text, and never overwrites a file without asking.

## Diagram

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 900}}}%%
flowchart TD
    start(["The user creates a book with --export"]) --> create["Create the book"]

    subgraph render ["Render the book"]
        create --> format{{"Which format did the user choose?"}}:::choice
        format -- markdown --> markdown["Render the chapters as Markdown sections"]
        format -- text --> text["Render the chapters as plain text"]
    end

    markdown --> exists
    text --> exists

    subgraph export ["Write the export file"]
        exists{{"Does the file exist?"}}:::choice
        exists -- no --> write["Write the file"]
        exists -- yes --> confirm{{"Does the user confirm?"}}:::choice
        confirm -- yes --> write
        confirm -- no --> skipped["Keep the existing file"]
    end

    write --> report["Print the path of the file"]

    note_1["<b>The format follows the extension</b><br/>• The user chooses it with the extension of the file (<code>.md</code> or <code>.txt</code>)."]:::note
    format -.- note_1
    note_2["<b>An existing file is never overwritten silently</b>"]:::note
    exists -.- note_2

    classDef choice color:#c9a227
    classDef note fill:#fdf6e3,stroke:#c9a227,color:#333,text-align:left
```

## Design notes (to be dropped)

### 1. Alice exports a book to Markdown

Groups: "Render the book", "Write the export file".

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 900}}}%%
flowchart TD
    start(["Alice has written The Lorem Book"]) -- "Alice runs bookie create-book --title #quot;The Lorem Book#quot; --export the_lorem_book.md" --> create["Create the book"]
    create --> write["Write the_lorem_book.md: the title as a # heading, and each chapter as a ## section with its paragraphs"]
    write --> print["Print the path of the file after the summary of the book"]
    note_1["<b>The format follows the extension</b><br/>• Without a path (<code>--export</code> alone), the file name is the title of the book in snake case, with the <code>.md</code><br/>#nbsp;#nbsp;extension.<br/>• Edge-case: an unknown extension (e.g. <code>.pdf</code>) fails before the book is created, with #quot;Bookie can only export to<br/>#nbsp;#nbsp;.md or .txt#quot;."]:::note
    write -.- note_1

    classDef note fill:#fdf6e3,stroke:#c9a227,color:#333,text-align:left
```

### 2. Alice exports a book that was exported before

Groups: "Write the export file".

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 900}}}%%
flowchart TD
    start(["Alice has exported The Lorem Book before"]) -- "Alice exports The Lorem Book again" --> ask["Ask whether to overwrite the_lorem_book.md"]
    ask -- "Alice confirms" --> overwrite["Overwrite the file"]
    note_1["<b>An existing file is only overwritten after a confirmation</b><br/>• Edge-case: with <code>--yes</code>, Bookie overwrites the file without asking.<br/>• Edge-case: when Alice doesn't confirm, the existing file stays, and Bookie prints #quot;The book was not exported#quot;."]:::note
    ask -.- note_1

    classDef note fill:#fdf6e3,stroke:#c9a227,color:#333,text-align:left
```

### 3. Bob exports a book as plain text

Groups: "Render the book".

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 900}}}%%
flowchart TD
    start(["Bob has a book"]) -- "Bob exports the book to book.txt" --> text["Underline the chapter titles with =, and wrap the paragraphs at 80 characters"]
    note_1["<b>The title style is kept</b><br/>• The title style of the chapters (see the chapter title styles) is kept in both formats."]:::note
    text -.- note_1

    classDef note fill:#fdf6e3,stroke:#c9a227,color:#333,text-align:left
```

### Decisions

- The format follows the extension of the file (the user's choice). Alternative: a `--format` option.
- An existing file is only overwritten after a confirmation, or with `--yes`. Alternative: add a number to the file
  name.
- Export is an option of `create-book`, since Bookie doesn't store books. Alternative: store the books, and add an
  `export-book` command.
- Open: can a user export a single chapter? Proposal: no, only whole books.
"""
