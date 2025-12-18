# Updating Blog Posts with Your New Author Profile

## Updated authors.yml

Your `blog/authors.yml` file has been updated with your profile:

```yaml
sadaf:
  name: Sadaf
  title: AI & Computing Enthusiast | GIAIC Graduate
  url: https://www.linkedin.com/in
  image_url: https://png.pngtree.com/png-clipart/20240826/original/pngtree-muslim-girl-wearing-hijg-image_15857505.png
  page: true
  socials:
    linkedin: https://www.linkedin.com/in
    github: https://github.com
```

## How to Update Existing Blog Posts

To update existing blog posts to use your author profile, change the front matter in each `.md` or `.mdx` file from:

```yaml
---
# Example with old authors
authors: [slorber, yangshun]
---
```

To:

```yaml
---
# Using your new author profile
authors: [sadaf]
---
```

## Multiple Authors

If you want to have multiple authors on a post (perhaps including yourself and others in the future), you can list them like this:

```yaml
---
authors: [sadaf, another-author-id]
---
```

## Creating New Blog Posts

For any new blog posts, use this template:

```yaml
---
slug: your-post-slug
title: Your Blog Post Title
authors: [sadaf]
tags: [tag1, tag2, tag3]
---

# Your Blog Post Title

Write your content here...
```

## Sample Front Matter Options

You can enhance your blog post metadata with additional options:

```yaml
---
slug: your-post-slug
title: Your Blog Post Title
authors: [sadaf]
tags: [technology, tutorial, javascript]
description: A brief description of your post for SEO
image: /img/blog-post-image.jpg  # Social media preview image
hide_table_of_contents: false
draft: false
---

Your content goes here...
```

## Notes

1. The `authors` field accepts either a single author ID in string format (`author-id`) or multiple authors in an array format (`[author1, author2]`)
2. The IDs used in the `authors` field must match the keys defined in your `authors.yml` file
3. Remember to update the social links in `authors.yml` with your complete profile URLs when they become available