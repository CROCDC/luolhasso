# Lucila Olhasso web — rules for every session

These hold for local and cloud sessions alike. A cloud session (claude.ai/code)
does not see the owner's machine-wide instructions, so the ones that matter
here are repeated. Project conventions live in `docs/CONVENTIONS.md`; this repo copies the stack, coverage and pipeline of `kailua-sailing-web`.

## Talking and writing

- Talk to the owner in Spanish. Code, comments and `.md` files are English.
- Comments explain *why*, not *what*, and match the density of the file they
  are in. No comments at all in `.html` or `.css` files.

## Commits and pull requests

- No AI attribution anywhere: no `Co-Authored-By`, no `Claude-Session:`, no
  "Generated with", no mention of Claude or Anthropic in the message or a PR
  body. `.claude/settings.json` turns the harness's own trailers off and a
  PreToolUse hook denies a `git commit` that carries one.
- Never `git push --force`.
- Plans are never committed. Keep them in `/plans/` (gitignored), not in
  `docs/`.

## Shipping to production

1. Work on a branch and open a pull request to `main`.
2. The **Gate** workflow runs `scripts/gate.sh` in the app image. Wait for it.
   GitHub Free does not enforce checks, so **never merge on a red or pending
   Gate**.
3. Merging runs **Deploy**, which triggers Jenkins and waits for it (~25 min).
   Green means the Pi deployed; red means nothing shipped and the site still
   runs the previous image. Report which, plainly.
4. Never deploy by hand. If the pipeline is broken, fix the pipeline.

## Visual baselines without docker

The gate compares every page against `tests/screenshots/linux/`, which only the
app image can render. A session without docker must not imitate it with a local
browser and commit the result.

- Push the UI change. A red Gate uploads the new renders as the
  `renders-that-differ` artifact: look at them.
- If the change is intended, push a commit whose message contains
  `UPDATE_SCREENSHOTS` (`git commit --allow-empty -m "UPDATE_SCREENSHOTS: <why>"`).
  That run rewrites only the shots that moved, re-checks them, commits them to
  the branch as `github-actions[bot]` and marks that commit green. Pull before
  pushing again. If its re-check fails, nothing is committed and the artifact
  holds both renders of the page that came out two ways.
- `tests/screenshots/darwin/` can only be rendered on the owner's Mac. Leave it
  untouched; the owner's next `make screenshots` catches it up.
