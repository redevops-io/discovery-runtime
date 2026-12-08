# Changelog

The release line is `v0.1.x`. `v0.2.0` is reserved for a coordinated milestone with
`runtime-contracts`.

## 0.1.31 — runtime-contracts v0.3.20

- Version `0.1.31`: pins `runtime-contracts` at the tag `v0.3.20`, which carries the resolution contract (same code as commit
  `5e9d5713`). No source change in `discovery_runtime/` other than `__version__`.

## 0.1.30 — interim runtime-contracts pin (commit 5e9d5713)

- Version `0.1.30`: moves the interim `runtime-contracts` pin to commit `5e9d5713` (the final head Context Runtime pins). No source
  change in `discovery_runtime/` other than `__version__`.

## 0.1.29 — interim runtime-contracts pin (commit 21f8d06b)

- Version `0.1.29`: moves the interim `runtime-contracts` pin to commit `21f8d06b` (the commit Context Runtime #117 pins). No source
  change in `discovery_runtime/` other than `__version__`.

## 0.1.28 — interim runtime-contracts pin (PR #55 commit eb10e31e)

- Version `0.1.28`: moves the interim `runtime-contracts` pin to PR #55 commit `eb10e31e` (the final head). No source change in
  `discovery_runtime/` other than `__version__`.

## 0.1.27 — interim runtime-contracts pin (PR #55 commit deba019c)

- Version `0.1.27`: moves the interim `runtime-contracts` pin to PR #55 commit `deba019c`. No source change in `discovery_runtime/`
  other than `__version__`.

## 0.1.26 — interim runtime-contracts pin (PR #55 commit f13ee4fb)

- Version `0.1.26`: moves the interim `runtime-contracts` pin to PR #55 commit `f13ee4fb`. No source change in `discovery_runtime/`
  other than `__version__`.

## 0.1.25 — interim runtime-contracts pin (PR #55 commit 45522fe1)

- Version `0.1.25`: moves the interim `runtime-contracts` pin to PR #55 commit `45522fe1` (the reviewed head). No source change in
  `discovery_runtime/` other than `__version__`.

## 0.1.24 — interim runtime-contracts pin (PR #55 commit)

- Version `0.1.24`: pins `runtime-contracts` at commit `10e16236` (PR #55, the FactDecision resolution contract; its reported version
  is 0.3.19) so a consumer building against that contract can resolve this package before #55 is tagged. No source change in
  `discovery_runtime/` other than `__version__`. A later release pins the tag that carries #55.

## 0.1.23 — runtime-contracts pin v0.3.18 -> v0.3.19

- Version `0.1.23`: realign `runtime-contracts` pin v0.3.18 -> v0.3.19 (tag object `25a994b9`, commit `d5543a73`), so a consumer that pins
  `runtime-contracts` v0.3.19 can resolve this package. No source change in `discovery_runtime/` other than `__version__`.

## 0.1.22 — runtime-contracts pin v0.3.17 -> v0.3.18

- Version `0.1.22`: realign `runtime-contracts` pin v0.3.17 -> v0.3.18 (commit `fa5f31a1`), so a consumer that pins `runtime-contracts` v0.3.18
  can resolve this package. No source change in `discovery_runtime/` other than `__version__`.

## 0.1.21 — runtime-contracts pin v0.3.14 -> v0.3.17

- Version `0.1.21`: realign `runtime-contracts` pin v0.3.14 -> v0.3.17 (tag object `977f5532`, commit `f465e501`), so a consumer that pins
  `runtime-contracts` v0.3.17 can resolve this package. No source change in `discovery_runtime/` other than `__version__`. v0.1.21 has no tag yet.

## v0.1.19

- Version `0.1.19` (tag to be cut after merge): realign `runtime-contracts` pin v0.3.13 -> v0.3.14. Tags up to
  v0.3.13 commit a stale `build/lib` that pip may install instead of the source; v0.3.14 removes it.
- CI: remove the "Reinstall runtime-contracts from a clean tree" workaround (no longer needed); `fetch-depth: 0`
  is kept for the release-line test.

- CI: add `tests` workflow (pytest on Python 3.12).
- Version `0.1.18` (tag to be cut after merge): `v0.1.17` shipped `discovery_runtime.__version__ = "0.1.16"`, and
  `tests/test_release_line.py` requires each commit after a tag to declare a new version. `v0.1.18` is the first
  tag whose package and `__version__` both agree with its name.
- CI: install `runtime-contracts` v0.3.13 from a tree without its committed `build/` (tags up to v0.3.13 ship a
  stale one that pip installs instead of the source; fixed upstream from v0.3.14).
- Docs: README "Current" version corrected to `v0.1.17` (was `v0.1.13`).

## v0.1.17

- Realign `runtime-contracts` pin v0.3.12 -> v0.3.13.

## Stray tags: v0.3.0 and v0.4.0

These two tags were published in error and are **not releases**. This package had never
tagged a release, so they took numbers off a line that had not been opened. They point at the
same commits as the correct tags and are left in place (not deleted) because a published tag is
immutable and deleting one would break anyone who already pinned it:

- `v0.3.0` == `v0.1.3` (superseded - do not pin)
- `v0.4.0` == `v0.1.4` (superseded - do not pin)

Also do not pin `v0.1.11` (installs as `0.1.10`) or `v0.1.12` (sits on a line that never reached
`master`). Use the latest `v0.1.x` tag.
