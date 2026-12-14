import sunya
from sunya import C as c
from sunya import R as r
from sunya import goal, it, the

scenario = sunya.add_scenario("s020_a_developer_builds_and_starts_the_stack")


def run_scenario():
    r.developer = c.External.Actors.Developer
    r.docker_compose = c.External.Actors.DockerCompose
    r.build_base_images_target = c.Compose.Targets.BuildBaseImages
    r.build_target = c.Compose.Targets.Build
    r.up_target = c.Compose.Targets.Up
    r.down_target = c.Compose.Targets.Down
    r.compile_env_files_action = c.Compose.Actions.CompileEnvFiles

    with goal().keep_the(r.developer_settings).in_a(r.local_config_layer):
        the(r.root_module).loads_the(r.base_config)
        it().loads_the(r.local_config).if_it_exists()
        the(r.local_config).overrides_the(r.base_config)

    with goal().build_the(r.images).of_the(r.stack):
        with the(r.developer).runs(r.build_base_images_target):
            it().reads_the(r.custom_packages).from_the(r.config)
            it().asks(r.docker_compose).to_build_the(r.base_images)
        with the(r.developer).runs(r.build_target):
            it().calls(r.compile_env_files_action)
            it().reads(r.use_dockerfile_local).from_the(r.config).unless_the(
                r.local_argument
            ).is_given()
            it().asks(r.docker_compose).to_build_the(r.service_images)

    with goal().compile_the(r.env_files).of_the(r.services):
        with the(r.compile_env_files_action).creates_the(
            r.secrets_file
        ).if_it_is_missing():
            it().renders_each(r.env_file_template).with_the(r.secrets)

    with goal().start_and_stop_the(r.stack):
        with the(r.developer).runs(r.up_target):
            it().creates_the(r.override_file).if_it_is_missing()
            it().calls(r.compile_env_files_action)
            it().asks(r.docker_compose).to_start_the(r.stack).with_the(r.compose_layers)
        with the(r.developer).runs(r.down_target):
            it().asks(r.docker_compose).to_stop_the(r.stack)


markdown_node = sunya.add_markdown_node(
    scenario, "A developer builds and starts the stack"
)

markdown_node.markdown = """
The developer builds and runs the blogs stack with the `compose` layer of the root module. The targets run
`docker compose` with the compose files of the local env.

## Diagram

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 900}}}%%
flowchart TD
    load(["jaz loads the root module"]) --> base

    subgraph settings ["Keep the developer's settings in a local config layer"]
        base["Load base.yaml"] --> has_local{{"Does local.yaml exist?"}}:::choice
        has_local -- yes --> local["Load local.yaml, which overrides base.yaml"]
    end

    build_base(["The developer runs jaz compose.build-base-images"]) --> base_images
    build_stack(["The developer runs jaz compose.build"]) --> compile_for_build

    subgraph build ["Build the images of the stack"]
        base_images["Build the base images with the custom packages"]
        compile_for_build["Compile the env files"] --> use_local{{"Use the Dockerfile.local files?"}}:::choice
        use_local -- yes --> local_images["Build the images from the Dockerfile.local files"]
        use_local -- no --> images["Build the images from the Dockerfiles"]
    end

    compile(["compose.build and compose.up compile the env files"]) --> has_secrets

    subgraph env_files ["Compile the env files of the services"]
        has_secrets{{"Does secrets.env exist?"}}:::choice
        has_secrets -- no --> create_secrets["Create an empty secrets.env"]
        has_secrets -- yes --> render["Render each env file template with the secrets"]
        create_secrets --> render
    end

    up(["The developer runs jaz compose.up"]) --> override
    down(["The developer runs jaz compose.down"]) --> stop

    subgraph start_and_stop ["Start and stop the stack"]
        override["Create the override file if it is missing"] --> compile_for_up["Compile the env files"]
        compile_for_up --> start["Start the stack with the compose layers"]
        stop["Stop the stack"]
    end

    note_1["<b>local.yaml holds the settings of the developer</b><br/>• It is not in git. It overrides e.g. <code>/compose/use_dockerfile_local</code> and <code>/docker/shell</code>."]:::note
    local -.- note_1
    note_2["<b>The custom packages come from the config</b><br/>• The packages of <code>/compose</code> are passed as build args."]:::note
    base_images -.- note_2
    note_3["<b>The local argument overrides the config</b><br/>• Yes when <code>local=true</code> is given, or when <code>/compose/use_dockerfile_local</code> is true and <code>local</code><br/>#nbsp;#nbsp;is not given."]:::note
    use_local -.- note_3
    note_4["<b>The env files are rendered from templates</b><br/>• Each <code>#lt;service#gt;.env.in</code> becomes <code>#lt;service#gt;.env</code>, with the secrets of <code>secrets.env</code>."]:::note
    render -.- note_4
    note_5["<b>The stack is started with the compose layers</b><br/>• The base file, the src overlays, the <code>Dockerfile.local</code> images (when local is on) and the override file."]:::note
    start -.- note_5
    note_6["<b>compose.down can also remove the volumes</b><br/>• With <code>volumes=true</code>, the next <code>compose.up</code> starts with a new and uninitialised stack."]:::note
    stop -.- note_6

    classDef choice color:#c9a227
    classDef note fill:#fdf6e3,stroke:#c9a227,color:#333,text-align:left
```
"""
