# Corpus: the Kubernetes documentation

The documents Sourcebook answers questions from, starting in Week 3.

- **Source:** https://github.com/kubernetes/website, folder `content/en/docs`
- **License:** CC BY 4.0, © The Kubernetes Authors. It allows reuse with credit:
  this file is the credit.
- **Downloaded:** 2026-11-15, at commit `8a342c5`
- **Documents:** 1,726 Markdown files in `data/kubernetes-docs/`.
  Everything that wasn't Markdown is left out.

## Access groups, made up for Week 6

The 153 documents under `data/kubernetes-docs/reference/setup-tools/` carry
`acl: ["finance"]`. That is 8.9% of the corpus. Every other document is `"public"`.

The group is invented. Nothing in those pages is private: Week 6 needs some
documents that not every caller may read, to test that retrieval checks.
