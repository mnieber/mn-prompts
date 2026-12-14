import sunya
from sunya import C as c
from sunya import R as r
from sunya import goal, it, the

scenario = sunya.add_scenario("s050_a_developer_publishes_a_python_lib")


def run_scenario():
    r.developer = c.External.Actors.Developer
    r.uv = c.External.Actors.Uv
    r.pypi = c.External.Actors.PyPI
    r.publish_target = c.Python.Targets.Publish

    with goal().publish_a(r.library).to(r.pypi):
        the(r.developer).bumps_the(r.version).of_the(r.library)
        with the(r.developer).runs(r.publish_target).with_the(r.package_dir):
            it().asks(r.uv).to_build_the(r.library).into_a(r.temp_dir)
            it().shows_the(r.built_files)
            it().asks_the(r.developer).for_the(r.password)
            with it().asks(r.uv).to_upload_the(r.built_files).to(r.pypi):
                it().uses_the(r.username).and_the(r.publish_url).from_the(r.config)
                it().passes_the(r.password).in_the(r.environment)
            it().removes_the(r.temp_dir)

    with goal().publish_a(r.library).to_another(r.index):
        the(r.developer).sets_the(r.publish_url).in_their(r.local_config)
        the(r.developer).runs(r.publish_target).with_the(r.package_dir)


markdown_node = sunya.add_markdown_node(
    scenario, "A developer publishes a Python library"
)

markdown_node.markdown = """
The developer publishes one of their Python libraries to PyPI. The settings of the upload (the user name and the url
of the index) are in the `/python/pypi` section of the config, so the developer only types their password, at the
moment of the upload.

## Diagram

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 900}}}%%
flowchart TD
    bump(["The developer bumps the version of the library"]) --> publish

    subgraph to_pypi ["Publish a library to PyPI"]
        publish["The developer runs jaz python.publish with the package dir"] --> build["Build the library into a temp dir"]
        build --> show["Show the built files"]
        show --> password["Ask for the password"]
        password --> empty{{"Is the password empty?"}}:::choice
        empty -- yes --> abort["Abort the upload"]
        empty -- no --> upload["Upload the built files"]
        upload --> remove["Remove the temp dir"]
        abort --> remove
    end

    other_index(["The developer wants to publish to another index"]) --> publish_url

    subgraph to_other_index ["Publish a library to another index"]
        publish_url["Override the publish url in local.yaml"]
    end

    publish_url --> publish

    note_1["<b>PyPI never accepts the same version twice</b><br/>• The developer bumps the <code>version</code> in the <code>pyproject.toml</code> of the library."]:::note
    bump -.- note_1
    note_2["<b>A relative package dir is relative to the root dir of the project</b><br/>• E.g. <code>jaz python.publish package-dir=src/libs/python_toolkit</code>."]:::note
    publish -.- note_2
    note_3["<b>Only the files of this build are uploaded</b><br/>• The developer sees the package name and version before the upload."]:::note
    build -.- note_3
    note_4["<b>The password is never stored</b><br/>• It isn't echoed. For PyPI, the user name is <code>__token__</code>, and the password is an API token."]:::note
    password -.- note_4
    note_5["<b>The password never shows up in the args of a process</b><br/>• The files go to <code>/python/pypi/publish_url</code>, as <code>/python/pypi/username</code>."]:::note
    upload -.- note_5
    note_6["<b>The developer overrides the url of the index in their own config</b><br/>• E.g. for TestPyPI, the developer overrides <code>/python/pypi/publish_url</code> in <code>local.yaml</code>."]:::note
    publish_url -.- note_6

    classDef choice color:#c9a227
    classDef note fill:#fdf6e3,stroke:#c9a227,color:#333,text-align:left
```
"""
