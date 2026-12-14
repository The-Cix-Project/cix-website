# Changelog

All notable website changes are recorded here in reverse chronological order. Dates and commit identifiers are taken from Git history; this file describes the website repository, not the Cix product release stream.

## [Unreleased]

- Reviewed Cix through `54872d4f`. Added versioned guidance on Btrfs counters, scrubs, MCP permissions and Git sync failures. Linked the recorded 45-container handover and refreshed the static download details from the verified 0.3.0-1 installer.

- Corrected the installer verification command and public key after the November signing key rotation. Added signature metadata checks and an optional full ISO verification step.

- Updated project status for the Cix 0.3 beta series. Installer details continue to follow signed media on Cix Cache.

- Reviewed 113 Cix commits from `7f4a4d30` through `4dbca2e4`. Updated the agent, trust and API guides for owner-only deployments, directory delegation, configuration review and current commands and routes.
- Added restart checks, disk recovery, DNS aliases and reverse lookup selection, LDAP login rules, package installation guarantees and image-change evidence. Refreshed the installer fallback to signed build 776 and labelled the deployment image change introduced in 777.

- Added AI agents on Cix, covering typed host tools, role-scoped access, audit records and first connection through the native MCP gateway.

- Reviewed Cix from `cf235cbf` through `7f4a4d30`. Updated the operator, API, service, hardware, build and first-use guides for site-owned deployment repositories, ordered image rolls, required readiness probes, certificate aliases, USB mode switching, kernel device support and complete package seeds.

- Rewrote the product overview around installing and operating Cix OS. The technical guides describe workload behaviour and compatibility, with dated host runs available in Engineering notes.

- Made the release 697 handover the lead product proof, linked its build failures and the two recorded DNS permission cases, and documented the measured USB radio firmware path.

- Revised the technical guides, installation, trust, proof and contributor pages against Cix `cf235cbf`. Corrected upgrade recovery and console behaviour, linked measured results to the relevant guides, and aligned navigation, sitemap fallbacks and missing-page recovery across all 17 pages.

- Replaced the homepage terminal animation with a recorded MCP permission check. Brought workload continuity and self-hosted OS builds forward, and linked project status to the measured runs at Cix revision `cf235cbf`.

- Reviewed Cix through `cf235cbf`: replaced obsolete DHCP slicing and host time-source descriptions; documented failover, relays, pre-start LDAP identity, root CA repair, retained deployment secrets, install queues, roll groups, adopted volumes, firmware acquisition, and image-derived root delivery.

- Reviewed Cix through `80415e27`: documented rolling runtime dependencies and pin boundaries, shared recipe builds, output path transfers, expanded build composition, and corrected console prompts. Source provenance no longer implies a fresh live-host verification.

- Clarified native AI-agent access through MCP, directory identities, group permissions, and credential restrictions; removed the stale tool count and corrected the example’s permission scope.
- Fixed mobile hero widening during terminal animation: the single-column grid and its children can shrink to the viewport while terminal output scrolls inside its own panel.
- Reviewed Cix through `e8039ead`: clarified that output-led and resumed package jobs carry their own upgrade state, preventing stale manifests and mixed-version path ownership.
- Refreshed the public capability pages against Cix `b7bf0bbf` / live `0.2.57-673`: documented the unified cix-root image, sibling output convergence, helper-snapshot storage probing, non-blocking cache reads, and explicit probing state.
- Refreshed the public capability pages against Cix `d8ff811a` / live `0.2.57-664`: documented same-kernel in-place control-plane handover, running-container continuity, and fallback behaviour while keeping kernel-changing updates reboot-based.
- Refreshed the public capability pages against Cix `4dc304d1` / live `0.2.57-659`: made native MCP, role-scoped automation, app-password limits, auditability, output-owned builds, partition-aware storage, and build identity visible.
- Added `LICENSE` and `TRADEMARK.md` (2026-10-23, the owner's decision). The website is all rights reserved: its text, code, screenshots, diagrams, icons and brand assets are not licensed for reuse. `TRADEMARK.md` is the Cix repository's marks policy, including what counts as an official Cix artefact.
- Cix is now GPL-3.0-or-later (Cix ADR-0352, 2026-10-23): the homepage terminal's banner line, the contribute page's description and DCO paragraph, and the API alignment notes name GPL-3.0-or-later instead of Apache-2.0. The Licence link already points at the Cix repository's `LICENSE`, which now holds the GPLv3 text.
- Refreshed the product alignment against Cix `3a7d5fda` / live `v2.57.238`: documented the separate flat `cix-recipes` corpus, CPDL package builds executed by CBS with new shell publication refused and legacy shell compatibility, JSON image recipes, credential-regression protection, safe archive extraction, compiler-runtime preservation, and Cix-host floor tests gating releases, corrected the build-system boundary, refreshed status provenance, and updated the homepage host identity.
- Added a real `/download` HTTP redirect to the current signed installer ISO; the production updater refreshes its Caddy target whenever the cache publishes a newer release.
- Added a visible Alpha stamp to Get Cix and made the production updater refresh `release.json` from Cix Cache’s signed latest-ISO selector, including the ISO and detached-signature hashes. The public cache is now `https://cache.cix.world`; the site remains explicit that Cix is an early release.
- Refreshed the public site against live Cix `v2.57.185` / source `f4392c86`: updated the host capture, current kernel-policy result, status provenance, configuration and management-address references, and corrected the boot-manager description.
- Repointed source, documentation, cache-repository, licence, contribution, brand-policy, and website history links to the public GitHub mirrors under `The-Cix-Project`; staging cache service URLs remain unchanged.
- Replaced retired marketing language and honesty-signalling headings with mechanism-led wording, and added a checker guard for the brand avoid-list (issues #35 and #36).
- Replaced the illustrative homepage terminal with a verbatim capture from `192.168.15.95` on 2026-09-12: `cixctl health`, `cixctl boot`, and `cixctl kernel-policy show` (issue #38).
- Clarified LDAP security posture for issue #34: LDAPS and the daemon’s own TLS bind are available but opt-in; plaintext remains the honest default, and listener changes use explicit sequenced restarts.
- Published the source-side ownership foundation for cutover: Apache-2.0 under Omar Sakka’s copyright, DCO-based contributions, and a separate Cix trademark policy; added Licence, Contribute, and Brand policy links to the homepage footer.
- Documented the API/UI ownership boundary and endpoint inventory for the static site, and made release-manifest failures visible in browser diagnostics while retaining safe download fallbacks (issue #19).
- Added the missing PKI managed-service section and homepage route: documented the two-tier CA, pre-start certificate delivery, encrypted export/import, and reset redelivery against the seven `/v1/pki/*` API paths (issue #33).
- Aligned the service, API, and resource pages with Cix `5faa2e6c`: documented managed LDAP/LDAPS listeners and sequenced restarts, staged certificate redelivery after CA reset, and corrected the storage resource route to `/v1/storage-roles`.
- Removed the duplicated capability table from the project status page; it now routes to the Cix roadmap, keeps the curated boundaries and evidence routes, and stamps the revision its boundaries were reviewed against. Recorded as ADR 0020, superseding ADR 0005 (issues #32, #31).
- Moved the homepage `<title>`, meta description, and Open Graph description to the brand guidelines' category language, and kept the plain-English definition in the hero; recorded the split as ADR 0019 (issue #37).
- Settled on British `-ise` spelling across the site, the changelog, and the website ADRs, and added a check that enforces it; `docs/brand/` is excluded as a verbatim transcription of the owner's document.
- Completed the British spelling pass across prose: `behaviour`, `artefact`, and `enrolment`. CSS values (`center`) and HTML attributes are code and stay as they are.
- Moved the published installer to `2.55.16` and published `cix-release-2026-09.pub`, the key that signs release media from 2026-09-06 onward; `cix-release.pub` stays deployed so earlier ISOs remain verifiable, and Get Cix now explains the rotation.
- Fixed the rendered verification command, which emitted a literal `\n` instead of a shell line continuation and therefore did not run when pasted.
- Centralised the release key in `release.json` and added a check that every key it names is deployed, so an advertised key can no longer be missing or stale.
- Corrected the homepage storage resource to `/v1/storage-roles`; `/v1/diskroles` is not a declared path in the Cix OpenAPI contract.
- Restored the sentence dropped from the brand guideline transcription, which is now byte-identical to the owner's document in the Cix repository.
- Pointed the Get Cix static fallbacks at the current staging cache host instead of a stale address.
- Updated the product status and build path through Cix `eb9d2479`: documented on-box Cix Build System compilation with zstd/libarchive and the now-exercised minisign release-signature selftest, while keeping CBS daemon integration an explicit open boundary.
- Simplified the primary header to orientation pages; kept Operate, API, Build, Resources, and Sitemap discoverable through contextual links and the footer.
- Reconciled the sitemap with all 14 deployed HTML pages, including Home, Download Cix, Product proof, and the 404 utility page.
- Added a dynamic, old-school `sitemap.html` generated from the shared page map in `app.js`, and made that map the persistent footer discovery path.
- Centralised the primary navigation in `site/app.js` so every page exposes the same page order and active state; added a checker guard for missing shared-nav targets.
- Added `resources.html`, a practical resource and hardware overview covering workloads, networks, storage, volumes, device grants, isolation, and current verification boundaries.
- Added `build.html`, a source-to-host supply-chain overview covering recipes, isolated builds, verified cache artefacts, self-hosting, kernel/rootfs/ISO assembly, and delivery references.
- Added `api.html`, an engineer-facing entry point for the REST/OpenAPI boundary, client relationship, read/write model, authentication, and integration limits.
- Added `operate.html`, an operator-facing path covering deployments, the shared pipeline, readiness, consoles, rolling-rootfs freshness, persistent volumes, approval gates, and current security boundaries.
- Reflected Cix through `5c3b277d`: added the unified package/image/deployment/host pipeline, deployment image-readiness waits, explicit publish/roll/deploy gates, attributable audit records, and rolling-rootfs freshness to the status, architecture, and supply-chain copy. The reproduced proof capture remains pinned to its original source revision.

## 2026-09-03

- `c9d48d0` Replaced the architecture overview with a presentation-ready, ownership-accurate map of API intent, host state, source/cache artefacts, Linux primitives, providers, workloads, and the verified A/B host; updated its page caption and accessible alternative.

- Approved “Systems, directly.” as the Cix master tagline and documented its required product lockup (issue #25).

## 2026-09-02

- `c5cff99` Aligned every Get Cix section to the shared page gutters.
- `4603187` Moved deployable pages/assets into `site/`, and the development server into `tools/`; updated checks and deployment paths.
- `04b4b7d` Reconciled the architectural decision timeline, changelog, diagram, and API references.
- `ce5ce0a` Documented source ownership and website ADRs.
- `364a173` Aligned the Get Cix install section with page gutters.
- `95aca1e` Fixed architecture overview aspect ratio and SVG text rendering.
- `26b8326` Added production Caddy deployment and security guidance.
- `22668ea` Added page-specific Open Graph and Twitter metadata.
- `354c7c3` Added static quality checks, Gitea Actions CI, and launch checklist.
- `31b9725` Added first-use manuals path to Get Cix.
- `690b50a` Added a readable architecture overview beside the canonical diagram.
- `b3c2020` Clarified Secure Boot support and added restrained human-purpose copy.
- `f0f0b49` Improved keyboard navigation and focus visibility.

## 2026-09-01

- `94a562c` Added reproduced CLI, REST, and dashboard product proof.
- `cc76564` Added homepage evaluator journeys.
- `a54d94b` Added the verified prebuilt installer and Cix Cache path.
- `7e493f3` Calibrated public project status claims.
- `43c3657` Explained the managed service/container boundary.
- `10cd04f` Clarified Linux identity and systems capabilities.
- `fd316fd` Established the mature product story and technical evidence pages.
- `5f4f898` Created the initial Cix website.
