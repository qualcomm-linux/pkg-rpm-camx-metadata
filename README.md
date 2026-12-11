<!--
Copyright (c) Qualcomm Technologies, Inc. and/or its subsidiaries.
SPDX-License-Identifier: BSD-3-Clause
-->
# Package branch — CentOS 10 Stream (`c10s`)

**This is the branch you work on.** It holds your package's spec file and
`sources` pointer, plus the CI workflows that build and publish them.

Following the Fedora/CentOS **dist-git** convention, each distro stream gets its
own branch, and the packaging files live at the branch root:

| Branch | Stream | Contents |
|---|---|---|
| `main` | — | Template docs, onboarding guide, community files. Nothing is built here. |
| **`c10s`** | CentOS 10 Stream | **This branch.** Your spec + `sources` + workflows. |

Full onboarding guide, configuration reference, and troubleshooting live on
[`main`](../../tree/main) — see its `README.md` and `docs/workflows.md`.

---

## Layout

```
mypackage.spec.example   # rename to <your-component>.spec
sources.example          # rename to sources
.github/workflows/       # build-on-pr.yml, pkg-release.yml
```

The two starter files carry a `.example` suffix on purpose. The build expects
**exactly one** `*.spec` at the root, so the suffix keeps the skeleton invisible
to CI until you rename it — otherwise a fresh repo's first PR would fail with
`Multiple spec files`.

---

## Updating the version

Two edits, every time:

1. Bump `Version:` in the spec (and the `Source0:` URL if its path changed).
2. Recompute the checksum:
   ```bash
   sha512sum --tag <your-component>-<newversion>.tar.gz > sources
   ```

Commit both, open a PR, merge, then run **Release**. The first release fetches
the new upstream tarball, verifies it, and caches it back automatically.
