# API/UI inventory

Reviewed against Cix source commit `54872d4f` on 2026-12-14.

This repository is a static orientation and proof layer. It does not implement a
Cix API client, proxy API responses, or duplicate OpenAPI schemas. The deployed
pages contain human-facing route labels and links to the source contract; the
actual Cix dashboard lives in the Cix repository.

## Runtime ownership

| Surface | Owns | Does not own |
| --- | --- | --- |
| `site/app.js` | Mobile menu, sitemap filtering, terminal replay and verification command copying | Cix resources, API requests, authentication, or endpoint schemas |
| `tools/update-release.sh` | Release manifest, key ID and comment checks, optional full ISO verification and static download details | Release selection and signing policy. production `release.json` is refreshed by the deployment updater |
| `site/release.json` | Checked-in fallback and production-generated version, artefact names, checksums, active and retired release-key filenames | Artefact bytes or signature verification |
| Cix source repository | OpenAPI, API behaviour, dashboard, CLI, tests, roadmap, and ADRs | Website presentation |

## API references

The [Cix OpenAPI contract](https://github.com/The-Cix-Project/cix/blob/master/docs/api/openapi.yaml)
owns route names, verbs, permissions and MCP exposure. Check references in the
following pages directly against the contract for the installer tag and the
reviewed Cix revision. Keep version-specific behaviour labelled.

| Page | What to verify |
| --- | --- |
| [API](../site/api.html) | Configuration comparison and apply, LDAP partial edits, deployment commits, storage permissions and scrub progress |
| [Agents](../site/agents.html) | Each named tool has `x-cix-mcp: tool` and its required permissions match the workflow |
| [Trust](../site/trust.html) | Credential and owner restrictions in the daemon, in addition to the operation permission |
| [Operate](../site/operate.html) | Root filesystem comparison, restart behaviour, source sync failures and deployment preconditions |
| [Resources](../site/resources.html) | Disk discovery, storage roles, Btrfs counters, scrub modes and volume options |
| [Services](../site/services.html) | Directory, DNS, DHCP, time, logs and certificate resources |
| [Build](../site/build.html) | Boot identity and package installation semantics |

The [engineering records](../site/proof.html) and the homepage terminal retain
their original build context. The replay is a static transcript. It makes no
requests to a Cix host.

## Release checks

The updater renders installer details into the download and trust pages at
deployment. Check the served HTML against `release.json` and the site commit
against `build.json`. The browser does not fetch a manifest to fill in the pages.
