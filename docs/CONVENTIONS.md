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
  screenshots/linux/      # baseline rendered in the app image (see CLAUDE.md)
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

## Deploy

PR to `main` → **Gate** (`scripts/gate.sh` in the image) → merge → **Deploy**
triggers the Jenkins job `lucila-olhasso-web-prod`, which builds, reruns the
gate and `docker compose up -d` behind nginx-proxy on port 7003.
