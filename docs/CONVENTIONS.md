# Lucila Olhasso — Project Conventions

Same stack and pipeline as `kailua-sailing-web`, cut down to a one-page site.

## Layout

```
app/
  __init__.py       # exposes app = create_app()
  factory.py        # app factory, config from the environment
  routes.py         # register_routes(app); requirements list and WhatsApp link
  templates/        # Jinja2: base, index, 404
  static/css|js|img # img/ holds the photos once they arrive
  static/fonts      # self-hosted Cormorant Garamond and Jost (OFL), so every
                    # renderer draws the same type
tests/
  test_http_endpoints.py  # every route through the test client
  test_responsive.py      # every page x viewport: overflow + visual baseline
  visual.py               # baseline comparison, copied from Kailua
  screenshots/linux/      # baseline rendered in the app image (see below)
scripts/gate.sh           # what the Gate workflow and Jenkins both run
```

## Code

- Python 3.12, type hints everywhere, PEP 8 at 100 columns (`make lint`).
- Coverage of `app/` is 100% with branches, enforced by `.coveragerc` inside
  the gate.
- Frontend: CSS custom properties, IntersectionObserver reveals, no JS
  frameworks. Breakpoints 1024 / 768 / 480 px.

## Motion

- Anything that loops animates `transform` or `opacity` only, and sits in a
  `[data-live]` section so it pauses while off screen.
- An entrance is a keyframe animation started by `.is-visible`; the element's
  base style is its final state. So a page without JavaScript, a visitor with
  reduced motion and the visual gate (which strips animations) all see the
  finished page.
- Scroll-linked effects use CSS scroll timelines behind `@supports`; there is
  no scroll listener.
- `tests/visual.py` marks every `.reveal` visible before a shot, because a
  full-page screenshot never scrolls.

## Configuration

| Variable          | Purpose                                  |
|-------------------|------------------------------------------|
| `WHATSAPP_NUMBER` | Booking number, any format; digits kept  |
| `SECRET_KEY`      | Flask secret                             |

## Writing

- Code, comments and `.md` files are in English; the site's copy is Spanish.
- Comments explain *why*, not *what*. None in anything a visitor can read:
  the templates and everything under `app/static/`.
- Commit messages carry no tool or co-author trailers. Never `git push --force`.
- Plans live in `/plans/` (gitignored), never in `docs/`.

## Shipping to production

1. Work on a branch and open a pull request to `main`.
2. The **Gate** workflow runs `scripts/gate.sh` in the app image. GitHub Free
   does not enforce checks, so never merge on a red or pending Gate.
3. Merging is the deploy. Jenkins on the Pi (job `lucila-olhasso-web-prod`)
   polls `main` every two minutes, builds the image, runs the gate again and
   `docker compose up -d` behind nginx-proxy on port 7003. The **Deploy**
   workflow deploys nothing: it waits until `/health` on the live site reports
   the merged commit. Green means production is serving it; red means nothing
   shipped and the site still runs the previous image.
4. Never deploy by hand on the Pi. If the pipeline is broken, fix the
   pipeline. It holds no secrets: the repository is public and Jenkins pulls.

## Visual baselines

The gate compares every page against `tests/screenshots/linux/`, which only
the app image can render. Do not commit a render made with a local browser.

- With docker: `make screenshots-ci`.
- Without docker: push the UI change; a red Gate uploads the new renders as
  the `renders-that-differ` artifact. If the change is intended, push a commit
  whose message contains `UPDATE_SCREENSHOTS`. That run rewrites only the
  shots that moved, re-checks them and commits them to the branch as
  `github-actions[bot]`. Pull before pushing again.
