[comment]: <> (This file is auto-generated. Do not edit directly.)

# s030_a_user_edits_and_deletes_a_blog_post

## A user edits and deletes a blog post

The frontend updates or deletes blog posts through the API of the backend. An update with forbidden words in the
title or content is refused.

## Diagram

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 900}}}%%
flowchart TD
    update_request(["The frontend calls the UpdateBlogPostApiView"]) --> check

    subgraph edit_blog_post ["Edit a blog post in the blog"]
        check["Check the title and the<br/>content for forbidden words"] --> forbidden{{"Are there forbidden words?"}}:::choice
        forbidden -- yes --> refused["Raise an error"]
        forbidden -- no --> update["Update the blog post"]
        update --> returned["Return the blog post"]
    end

    delete_request(["The frontend calls the DeleteBlogPostsApiView"]) --> delete_posts

    subgraph delete_blog_posts ["Delete some blog posts in the blog"]
        delete_posts["Delete the blog posts ⓘ"]
    end

    click delete_posts call note() "
        <b>The blog posts are deleted without a check</b>"

    classDef choice color:#c9a227
```

