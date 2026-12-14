[comment]: <> (This file is auto-generated. Do not edit directly.)

# s020_a_developer_builds_and_starts_the_stack

## A developer builds and starts the stack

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

