# API and architecture alignment

This website is a client of Cix documentation, not an API specification. Before changing an endpoint, resource name, or control-plane claim, check the Cix repository’s current OpenAPI contract and API guide:

- [OpenAPI](https://github.com/The-Cix-Project/cix/blob/master/docs/api/openapi.yaml)
- [API guide](https://github.com/The-Cix-Project/cix/blob/master/docs/api/README.md)
- [Architecture source](https://github.com/The-Cix-Project/cix/blob/master/docs/architecture/architecture.md)
- [Website API/UI inventory](API-UI-INVENTORY.md)

The reproduced workflow remains captured from Cix commit `4d5f4ffa167520f0e4a64825b4c6c9a5a28942c7` (2026-09-01 20:07:21 +01:00). The November 24 review at Cix commit `cf235cbf` covered the unified cix-root control-plane image, sibling package/output convergence with per-job upgrade state, shared recipe builds across outputs, rolling runtime dependencies with pin preservation, provider ABI holds and consumer rebuild authoring, helper-child storage and artefact-cache snapshots with explicit probing state, the MCP gateway with REST parity and parked-work responses, app-password identity-write protection, partition-aware disk management, build identity/slot reporting, and same-kernel in-place control-plane handover with A/B fallback. The source repositories also publish the GPL-3.0-or-later licence, DCO contribution guide, and Cix trademark policy.

The engineering notes include a historical workflow using `GET /v1/system/site` and `PUT /v1/system/site`; its captured source revision is documented on [proof.html](../site/proof.html). The website’s local overview is deliberately a summary and remains linked to the canonical diagram and layer explanation.

## Maintenance rule

When the Cix API or architecture changes, update the website only after checking the source revision and the [API/UI inventory](API-UI-INVENTORY.md), then record the website change in `CHANGELOG.md`. Do not duplicate endpoint schemas here. The static checker verifies local references; the public-cutover checklist verifies external links and downloads.

The November 24 review also covers ISC dhcpd failover and relays, pre-start LDAP credentials, CA key-usage repair, adopted volumes, persistent install queues, retained deployment secrets, serial roll groups, external host time sources, firmware acquisition, and image-derived root delivery. These statements describe reviewed source; they do not assert a freshly measured live-host release.

The November 30 review covers Cix through `7f4a4d30`. Deployment reads, commits and applies use the deployments resource. The review also covers ordered image rolls and required readiness probes, certificate aliases, USB mode switching, installer seed outputs, build slot retention and the kernel configuration for KVM and vhost. Kernel configuration was checked in source. Installer and guest compatibility were not retested.


## 13 December 2026

Reviewed Cix from `7f4a4d30` through [`4dbca2e4`](https://github.com/The-Cix-Project/cix/commit/4dbca2e44b18cc7de548f725de0e54633c733cc8).
Checked route labels and tool exposure against the contract at that revision
and installer tag `0.2.57-776`. Changing images during a deployment reapply
requires `0.2.57-777`. The engineering notes attribute the test and the
handover to the project record.

The older blanket restriction on app passwords in the upstream MCP guide
predates ADRs 0410–0413. For credential checks use `hostauth.c` and the identity
and owner checks in `daemon/src/main.c`. For tool availability use the
operation’s `x-cix-mcp` value. The two checks answer different questions.

The container default is defined by `CONTAINERDEF_ROOTFS_DEFAULT` in
`daemon/include/containerdef.h`. ADR 0421 distinguishes the changes report
(769), staging history indicator (770) and ephemeral default (771).

## 14 December 2026

Reviewed the 11 commits after `340a616c` through
[`54872d4f`](https://github.com/The-Cix-Project/cix/commit/54872d4ff31370ca20f96133491e50661eb44826).
Checked the website’s route and MCP references against the contracts for
0.3.0-1 through 0.3.0-4. The signed 0.3.0-1 installer predates the Btrfs
counters in 0.3.0-2, scrub operations in 0.3.0-3 and deployment name and sync
fixes in 0.3.0-4. Keep these release boundaries visible.

The project recorded a completed scrub on an empty backup disk. It did
not exercise a handover during that scrub. The pause and resume behaviour
is documented in [ADR 0424](https://github.com/The-Cix-Project/cix/blob/master/docs/adr/0424-a-btrfs-scrub-pauses-for-a-switch-and-resumes-after-it.md).
The 45-container handover and deployment sync results come from separate
project records in roadmap parts 402 and 403.
