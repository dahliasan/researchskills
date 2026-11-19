# Citation primitives — tool map

Use this when choosing APIs/MCP tools. Prefer the left column when available.

## Find relevant citations

| Need | Prefer | Fallback |
|------|--------|----------|
| “Papers like this claim” in *my* library | ZotSeek `search` (`hybrid`/`semantic`) | `zotero_semantic_search` |
| More like a known item | ZotSeek `find_similar` | semantic query with title+abstract terms |
| Exact author / title / DOI | `zotero_search_items` or BBT citekey | SQLite DOI index (read-only) |
| Prior “use in intro” curation | Zotero tags / collections | — |
| Nothing good in library | `discover-papers` (OpenAlex) | Crossref / scite search |
| Add missing DOI to library | `zotero_add_by_doi` | `zotero_add_by_url` (weaker for reports) |

### Query design

- Encode: **process + system/taxon + purpose** (e.g. “tracking data bias species distribution models marine”).
- Avoid mega-queries; run several short ones.
- After hits: curate keep / maybe / skip against the claim and nearby already-used keys.

## Verify existing citations

| Need | Prefer | Fallback |
|------|--------|----------|
| Resolve cite → item | DOI in Zotero / BBT key | Crossref / OpenAlex |
| Full-text support | PaperKit verified passages, or the accessible PDF | Zotero full text / ZotSeek passages; inspect scite excerpts in context |
| How others cite this paper | scite Smart Citations / tallies | — |
| Year/author sanity | metadata `date` + creators | publisher page |

Use the verdict definitions in [fact-check](../SKILL.md#verification-process).

## Recover from a lookup or passage miss

1. Reuse the DOI, PaperKit ID, or Zotero item key already returned for the
   source. If a guessed citekey or filename misses, look up the DOI or exact
   title before concluding the library lacks the item.
2. If the paper is indexed but ranked passages miss the claim, open the
   section map and read the relevant pages. Search published wording and
   variants of the values separately. A range in the manuscript may be
   reported as two values in the source. Use the abstract to locate the result
   and inspect the linked figure or table when the denominator is unclear.
3. If indexed text is incomplete, use the publisher's full HTML or PDF, or
   ask PaperKit to acquire the paper by DOI. Read only the relevant pages or
   excerpts when the whole file is too large for the model. State which source
   and sections were available and which retrieval routes failed.

## Summarise studies

| Need | Prefer | Fallback |
|------|--------|----------|
| Bibliographic facts | `zotero_get_item_metadata` | Crossref |
| Claim-tied reading | ZotSeek passages / PDF pages | scite `term` excerpts on DOI |
| Quick orientation | Abstract only — **label as abstract-only** | — |

## Backend smoke checks

```bash
# Zotero local API / ZotSeek family
curl -sS -o /dev/null -w '%{http_code}\n' http://127.0.0.1:23119/

# ZotSeek MCP (if plugin enabled)
curl -sS -o /dev/null -w '%{http_code}\n' http://127.0.0.1:23119/zotseek/mcp
```

If Zotero runs on another machine, tunnel `23119` first (see `zotseek` / `zotero-private`).

## What not to use these tools for

| Task | Wrong tool | Right skill |
|------|------------|-------------|
| Rewrite intro argument | fact-check alone | `manuscript-writing` |
| DOCX live fields | fact-check alone | `manuscript-markdown` |
| Systematic review corpus | fact-check alone | `literature-review` |
| Install Zotero MCP | fact-check | `zotero`, then its MCP setup reference |
