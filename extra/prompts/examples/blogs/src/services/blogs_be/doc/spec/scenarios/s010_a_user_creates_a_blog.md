[comment]: <> (This file is auto-generated. Do not edit directly.)

# s010_a_user_creates_a_blog

## A user creates a blog

The frontend creates a new blog for the user through the API of the backend. A blog with forbidden words in its
name or description is refused.

## Diagram

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 900}}}%%
flowchart TD
    request(["The frontend calls the CreateBlogApiView"]) --> check

    subgraph create_blog ["Create a blog for the user"]
        check["Check the name and the<br/>description for forbidden words"] --> forbidden{{"Are there forbidden words?"}}:::choice
        forbidden -- yes --> refused["Raise an error"]
        forbidden -- no --> create["Create the blog"]
        create --> returned["Return the blog"]
    end

    classDef choice color:#c9a227
```

