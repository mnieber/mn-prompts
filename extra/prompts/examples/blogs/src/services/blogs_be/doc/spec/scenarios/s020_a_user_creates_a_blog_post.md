[comment]: <> (This file is auto-generated. Do not edit directly.)

# s020_a_user_creates_a_blog_post

## A user creates a blog post

The frontend creates a new blog post in a blog through the API of the backend. A blog post with forbidden words in
its title or content is refused.

## Diagram

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 900}}}%%
flowchart TD
    request(["The frontend calls the CreateBlogPostApiView"]) --> check

    subgraph create_blog_post ["Create a blog post in the blog"]
        check["Check the title and the<br/>content for forbidden words"] --> forbidden{{"Are there forbidden words?"}}:::choice
        forbidden -- yes --> refused["Raise an error"]
        forbidden -- no --> create["Create the blog post"]
        create --> returned["Return the blog post"]
    end

    classDef choice color:#c9a227
```

