# Lucila Olhasso

One-page site to book a sail with Lucila Olhasso: the on-board rulebook, the
star chart and a WhatsApp booking ticket. Live at <https://lucilaolhasso.com.ar>.

Flask, plain CSS and JavaScript, self-hosted fonts. No database.

## Run it

```
make install   # virtualenv, dependencies, Firefox for the browser tests
make dev       # local server on a random port
make test-fast # everything except the browser tests
make coverage  # the same suite with coverage (100% of app/ is required)
make gate      # what the pipeline runs
```

## Ship it

Open a pull request to `main` and wait for the **Gate** check. Merging is the
deploy: Jenkins on the Pi picks up `main` within a couple of minutes, builds
the image, runs the gate again and brings the site up. The **Deploy** check
turns green once the live site reports the merged commit at `/health`.

Details, including how the visual baselines are updated, are in
[docs/CONVENTIONS.md](docs/CONVENTIONS.md).

## Configuration

| Variable          | Purpose                                 |
|-------------------|-----------------------------------------|
| `WHATSAPP_NUMBER` | Booking number, any format; digits kept |
| `SECRET_KEY`      | Flask secret                            |
