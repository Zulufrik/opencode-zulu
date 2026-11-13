# OpenCode docs snapshot

`opencode/` is a local, offline mirror of the official OpenCode **V2** docs at
<https://opencode.ai/docs>. It was downloaded as Markdown from the same URLs the
docs site serves (content negotiation with `Accept: text/markdown`).

- `opencode/index.md` — docs home
- `opencode/llms.txt` — official page index, good starting point
- `opencode/<section>.md` and `opencode/<section>/<page>.md` — one file per page

Refresh the snapshot:

```sh
~/.config/opencode/docs/refresh-opencode-docs.sh
```

The `docs` agent (see `../agents/docs.md`) is the designated reader of this
snapshot. Other agents should route OpenCode questions to it instead of
guessing, and prefer the live site when the snapshot looks stale.

The snapshot contains only public documentation, no credentials.
