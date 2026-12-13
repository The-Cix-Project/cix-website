# Cix website

Static, dependency-free marketing site for Cix.

## Develop locally

```sh
python3 tools/dev-server.py
```

Then open <http://127.0.0.1:8080>.

To make it reachable from another machine on the network:

```sh
python3 tools/dev-server.py --host 0.0.0.0 --port 8080
```

Edit `site/routes.json` to change shared navigation. After editing the routes,
`site/style.css` or `site/app.js`, run `python3 scripts/render-navigation.py`.
It updates the navigation and derives asset versions from the shared files.
Run `python3 scripts/check-site.py` to verify the generated HTML.
The deployment updater renders the download and trust pages from the
release manifest when it refreshes the installer.

## Deploy

Serve the `site/` directory as static files with Caddy, nginx, or any static host.
The HTML pages, `style.css`, `app.js`, and `assets/` inside `site/` are required
in production.

## Engineering map and decisions

- Source layout and ownership: [`docs/README.md`](docs/README.md)
- Website ADR index: [`docs/adr/README.md`](docs/adr/README.md)
- Website changelog: [`CHANGELOG.md`](CHANGELOG.md)
- API and diagram alignment: [`docs/API-ALIGNMENT.md`](docs/API-ALIGNMENT.md)
- Production deployment: [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md)
- Launch checklist: [`docs/LAUNCH-CHECKLIST.md`](docs/LAUNCH-CHECKLIST.md)

Durable engineering trade-offs belong in a numbered ADR. Product behaviour remains governed by the Cix repositories; see ADR 0003 for the boundary.

## Source authorities

- Product truth: Cix mission, roadmap, architecture, guides, ADRs, code, and OpenAPI contract.
- Brand truth: `docs/brand/guideline.md` and the canonical SVG assets copied from Cix.
- The terminal mark in `site/assets/brand/cix-terminal.svg` is an SVG export of
  the Cix fastfetch artwork in the OS repository's `docs/brand/assets/cix-logo-ascii.txt`.
- The local Latin variable fonts in `site/assets/fonts/` come from Fontsource
  (`@fontsource-variable/inter` 5.3.2 and `@fontsource-variable/jetbrains-mono` 5.3.1).
  Each font ships with its SIL Open Font Licence.
- The supplied brand reference files remain under `docs/brand/` and are not deployment assets.
