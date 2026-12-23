[comment]: <> (This file is auto-generated. Do not edit directly.)

# s050_a_developer_publishes_a_python_lib

## A developer publishes a Python library

The developer publishes one of their Python libraries to PyPI. The settings of the upload (the user name and the url
of the index) are in the `/python/pypi` section of the config, so the developer only types their password, at the
moment of the upload.

## Diagram

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 900}}}%%
flowchart TD
    bump(["The developer bumps the version of the library ⓘ"]) --> publish

    subgraph to_pypi ["Publish a library to PyPI"]
        publish["The developer runs jaz<br/>python.publish with the package dir ⓘ"] --> build["Build the library into a temp dir ⓘ"]
        build --> show["Show the built files"]
        show --> password["Ask for the password ⓘ"]
        password --> empty{{"Is the password empty?"}}:::choice
        empty -- yes --> abort["Abort the upload"]
        empty -- no --> upload["Upload the built files ⓘ"]
        upload --> remove["Remove the temp dir"]
        abort --> remove
    end

    other_index(["The developer wants to publish to another index"]) --> publish_url

    subgraph to_other_index ["Publish a library to another index"]
        publish_url["Override the publish url in local.yaml ⓘ"]
    end

    publish_url --> publish

    click bump call note() "
        <b>PyPI never accepts the same version twice</b>
        <br/>• The developer bumps the <code>version</code> in the <code>pyproject.toml</code> of the library."
    click publish call note() "
        <b>A relative package dir is relative to the root dir of the project</b>
        <br/>• E.g. <code>jaz python.publish package-dir=src/libs/python_toolkit</code>."
    click build call note() "
        <b>Only the files of this build are uploaded</b>
        <br/>• The developer sees the package name and version before the upload."
    click password call note() "
        <b>The password is never stored</b>
        <br/>• It isn't echoed. For PyPI, the user name is <code>__token__</code>, and the password is an API token."
    click upload call note() "
        <b>The password never shows up in the args of a process</b>
        <br/>• The files go to <code>/python/pypi/publish_url</code>, as <code>/python/pypi/username</code>."
    click publish_url call note() "
        <b>The developer overrides the url of the index in their own config</b>
        <br/>• E.g. for TestPyPI, the developer overrides <code>/python/pypi/publish_url</code> in
        <code>local.yaml</code>."

    classDef choice color:#c9a227
```

