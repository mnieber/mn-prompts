import sunya
from sunya import C as c
from sunya import R as r
from sunya import goal, it, the

scenario = sunya.add_scenario("s030_a_developer_restarts_the_stack")


def run_scenario():
    r.developer = c.External.Actors.Developer
    r.docker_compose = c.External.Actors.DockerCompose
    r.uv = c.External.Actors.Uv
    r.pip_compile_target = c.Python.Targets.PipCompile
    r.restart_target = c.Compose.Targets.Restart
    r.down_target = c.Compose.Targets.Down
    r.build_target = c.Compose.Targets.Build
    r.up_target = c.Compose.Targets.Up
    r.run_target = c.Compose.Targets.Run

    with goal().compile_the(r.requirements).of_the(r.python_services):
        with the(r.developer).runs(r.pip_compile_target):
            it().reads_the(r.python_services).from_the(r.config)
            with it().for_each_of_the(r.python_services):
                it().asks(r.uv).to_compile_the(r.requirements).with_the(r.libs_dir)

    with goal().restart_the(r.stack).after_a_change_of_the(r.dependencies):
        with the(r.developer).runs(r.restart_target):
            it().calls(r.down_target)
            it().calls(r.pip_compile_target)
            it().calls(r.build_target)
            it().calls(r.up_target)
            it().stops().if_a(r.step).fails()

    with goal().run_a(r.command).in_a(r.new_container):
        with the(r.developer).runs(r.run_target).with_a(r.service).and_a(r.command):
            it().asks(r.docker_compose).to_run_the(r.command).in_a(r.new_container)
            the(r.docker_compose).removes_the(r.new_container).when_the(
                r.command
            ).ends()


markdown_node = sunya.add_markdown_node(scenario, "A developer restarts the stack")

markdown_node.markdown = """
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
"""
