[comment]: <> (This file is auto-generated. Do not edit directly.)

# s030_a_developer_restarts_the_stack

## A developer restarts the stack

After a change of the dependencies, the developer compiles the requirements of the Python services and restarts
the stack. They also run one-off commands (e.g. the migrations) in a new container of a service.

## Diagram

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 900}}}%%
flowchart TD
    pip_compile(["The developer runs jaz python.pip-compile"]) --> services

    subgraph compile ["Compile the requirements of the Python services"]
        services["Read the Python services from the config"] --> each_service["Compile the requirements of each service with uv"]
    end

    restart(["The developer runs jaz compose.restart"]) --> stop

    subgraph restart_stack ["Restart the stack after a change of the dependencies"]
        stop["Stop the stack"] --> requirements["Compile the requirements"]
        requirements --> build["Build the images"]
        build --> start["Start the stack"]
    end

    run(["The developer runs jaz compose.run with a service and a command"]) --> new_container

    subgraph run_command ["Run a command in a new container"]
        new_container["Run the command in a new container of the service"] --> remove["Remove the container when the command ends"]
    end

    note_1["<b>uv resolves the editable libraries in src/libs</b><br/>• It compiles <code>requirements.in</code> and <code>requirements.editable</code> into <code>requirements.txt</code>."]:::note
    each_service -.- note_1
    note_2["<b>The restart stops when a step fails</b><br/>• Its <code>local</code> and <code>no-cache</code> arguments are passed on to build and up."]:::note
    start -.- note_2
    note_3["<b>The command runs with the compose files of up</b><br/>• E.g. <code>jaz compose.run blogs_be cmd=#quot;python manage.py migrate#quot;</code>.<br/>• Without <code>cmd</code>, the container runs the command of the service."]:::note
    new_container -.- note_3

    classDef note fill:#fdf6e3,stroke:#c9a227,color:#333,text-align:left
```

