[comment]: <> (This file is auto-generated. Do not edit directly.)

# s010_a_developer_runs_commands_in_a_tmux_session

## A developer runs commands in a tmux session

The developer opens a tmux session for the blogs project, which has a menu of commands. Each command that the
developer picks runs in its own pane next to the menu.

## Diagram

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 900}}}%%
flowchart TD
    run(["The developer runs jaz tmux"]) --> session_name

    subgraph open_session ["Open a tmux session with a menu of the commands"]
        session_name["Read the session name from the local config ⓘ"] --> exists{{"Does the tmux session exist?"}}:::choice
        exists -- no --> create["Create the tmux session ⓘ"]
        exists -- yes --> attach["Attach to the tmux session ⓘ"]
        create --> attach
    end

    attach --> menu

    subgraph run_commands ["Run the selected commands in the tmux session"]
        menu["Show the menu ⓘ"] --> pick["The developer selects commands, or types a command"]
        pick --> panes["Run each command in a new pane next to the menu ⓘ"]
        panes -- "the developer picks the next commands" --> menu
    end

    click session_name call note() "
        <b>The session name is in the config</b>
        <br/>• It is <code>/tmux/session</code> of <code>env/local/config/base.yaml</code>."
    click create call note() "
        <b>The session knows the config files of the project</b>"
    click attach call note() "
        <b>Inside tmux, the developer switches to the session</b>"
    click menu call note() "
        <b>The menu is defined in the local config</b>
        <br/>• It is <code>/tmux/menu</code>."
    click panes call note() "
        <b>The developer can pick several commands at once</b>
        <br/>• E.g. <code>1,3-4</code>. The menu pane is selected again afterwards."

    classDef choice color:#c9a227
```

