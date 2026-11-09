# pkg-rpm-camx-metadata

RPM package repository for the Qualcomm Linux **camx-metadata** library.

This repository packages the camx-metadata camera metadata management library
for Qualcomm Linux. Your spec file and a small `sources` pointer go on a
per-stream branch (`c10s`); the shipped GitHub Actions workflows build the RPM
on every PR and publish it to Artifactory on demand. All build/release logic
lives in the shared [`qualcomm-linux/qcom-rpm-utils`](https://github.com/qualcomm-linux/qcom-rpm-utils)
repo — the workflows here are thin callers.

This repository is based on https://github.com/qualcomm-linux/pkg-rmp-template repository

> [!IMPORTANT]
> **The packaging files are on the `c10s` branch, not on `main`.**
>
> This repo uses one branch per distro stream: `main` holds the docs, and
> **`c10s`** holds the spec file and `sources` you edit.
>
> Clone the repo and switch to the `c10s` branch to access the packaging files:
> ```bash
> git clone https://github.com/qualcomm-linux/pkg-rpm-camx-metadata.git
> cd pkg-rpm-camx-metadata
> git checkout c10s
> ```

---

## What you get

| Workflow | Trigger | Purpose |
|---|---|---|
| [`build-on-pr.yml`](.github/workflows/build-on-pr.yml) | Pull request | Build the RPM(s) so reviewers confirm the package still builds. Read-only — never publishes. |
| [`pkg-release.yml`](.github/workflows/pkg-release.yml) | Manual (`workflow_dispatch`) | Build **and** publish the RPM(s) to Artifactory, behind an approval gate. |

Both delegate to reusable workflows in `qcom-rpm-utils`, which run `rpmbuild`
inside the prebuilt `rpm-builder` container image for the runner's host
architecture.

---

## Branch model

This repository follows the Fedora/CentOS **dist-git** convention: **one branch per
distro stream**, with the packaging files at that branch's root.

| Branch | Role | Contents |
|---|---|---|
| `main` | Docs home. **Nothing is built here.** | This README, [docs/](docs/), community files, workflows. |
| `c10s` | **CentOS 10 Stream package branch — where you work.** | `camx-metadata.spec` + `sources` at the root, plus the workflows. |

Future streams get their own branch (`c11s`, …) off the same model, so one repo
can carry a package for several distro versions without branching history.

---

## Quick start

### 1. Clone the repository

Clone the repository and switch to the package branch:

```bash
git clone https://github.com/qualcomm-linux/pkg-rpm-camx-metadata.git
cd pkg-rpm-camx-metadata
git checkout c10s
```

### 2. Configure the repository (one-time)

Set these up once, after creating the repo. Anything requiring org-level
permissions (runner-pool and GHCR access) must be requested from your
organization admin — a repo owner cannot grant them alone.

**Runners.** The build and publish jobs run on the shared AWS ephemeral ARM64
runner pool (`runs-on: [self-hosted, platform-prd-u2404-arm64-large-od-ephem]`),
which has Docker available. That label is set inside the reusable workflows, so
your repo must be granted access to that pool — **ask Jagannadha Pinnamaraju or Sannepalli Dimpu Sree Maheswari to enable
the repo for the AWS runner pool** — or the jobs will queue forever waiting for a
runner.

**GHCR registry access.** The build pulls the prebuilt `rpm-builder` image from
GHCR (`ghcr.io/qualcomm-linux/rpm-builder:centos10`). Both caller workflows
already grant `packages: read` (keep it if you edit them), but the repo must
also be **authorized on the `rpm-builder` package itself** — This should be added by default. If not, ask your org admin
to add the repo to that package's access list.

**Environment.**

| Name | Kind | Purpose |
|---|---|---|
| `pkg-release-approval` | **Environment** | Approval gate for publishing — add required reviewers. |

**Branch protection.** Protect the package branch `c10s` (and any future stream
branch): require pull requests before merging, require the build status check to
pass, and block force-pushes and deletions.

**Additional settings.** Enable **"Automatically delete head branches"** so
merged PR branches are cleaned up.

### 3. Package files on the `c10s` branch

The package files are already configured on the `c10s` branch:

```
camx-metadata.spec   # RPM spec file
sources              # checksum + filename of the source tarball
```

- **`camx-metadata.spec`** — the RPM spec for camx-metadata. The `Source0:` URL
  points to the upstream GitHub release tarball.
- **`sources`** — contains the SHA512 checksum of the source tarball in
  `sha512sum --tag` (dist-git) format. To update for a new version:
  ```bash
  sha512sum --tag camx-metadata-<newversion>.tar.gz > sources
  ```

### 4. Open a PR

Commit the spec + `sources` and open a PR **against `c10s`**. The `build-on-pr`
workflow fetches the tarball (from the cache, or from the spec's `Source` URL on
a cache miss), verifies its checksum, and builds the RPM(s). Download the built
RPMs from the run's **Artifacts**; the package list is in the run **Summary**.

### 5. Release (publish to Artifactory)

After merge, go to **Actions → pkg-release → Run workflow** and select the `c10s`
branch:
- Choose the **`publish-target`**: `staging` (the default) or `prod`.
- A reviewer approves the `pkg-release-approval` gate.
- Once approved, the RPM(s) are published to the selected Artifactory target.

---

## Updating the package version

This is the everyday workflow — **two edits on `c10s`, no tarball in git**:

1. Bump `Version:` in `camx-metadata.spec` (and the `Source0:` URL if its path changed).
2. Recompute the checksum for the new tarball:
   ```bash
   sha512sum --tag camx-metadata-<newversion>.tar.gz > sources
   ```
3. Commit the spec + `sources`, open a PR (build verifies it), merge, then run
   **Release**. The first release fetches the new upstream tarball, verifies it,
   and caches it back to Artifactory automatically.

---

## How sources are resolved (cache → upstream → cache-back)

The dist-git **lookaside cache** model: git stores only the checksum; the tarball
lives in Artifactory, content-addressed by that checksum.

1. The build computes the cache path from the `sources` entry
   and checks whether the tarball is already cached.
2. **Cache hit** → download from the cache. **Cache miss** → download from the
   spec's `Source` URL.
3. The checksum is verified against `sources` (mismatch fails the build).
4. On **release**, a tarball fetched from upstream is cached back so future
   builds are hits.

Published layout in Artifactory (defaults):
```
qualcomm-rpm-repo/centos/10/os/aarch64/libcamx-metadata-<ver>.aarch64.rpm
qualcomm-rpm-repo/centos/10/os/aarch64/libcamx-metadata-devel-<ver>.aarch64.rpm
qualcomm-rpm-repo/centos/10/os/SRPMS/camx-metadata-<ver>.src.rpm
```

RPMs are published under `centos/10/os/` split by architecture: arch-specific
binary RPMs land in `aarch64/`, and source RPMs in `SRPMS/`. Artifactory's YUM
indexer writes the `repodata/` under each arch directory.

---

## Required configuration summary

| Name | Kind | Required | Purpose |
|---|---|---|---|
| `RPM_ARTIFACTORY_ACCESS_TOKEN` | Secret | Release only | Artifactory token used to publish the RPM(s) to staging. |
| `PROD_RPM_ARTIFACTORY_ACCESS_TOKEN` | Secret | Release only | Artifactory token used to publish the RPM(s) to prod. |
| `pkg-release-approval` | Environment | Release only | Approval gate before publishing. |
| Runner pool access | — | Yes | Build/publish run on `[self-hosted, platform-prd-u2404-arm64-large-od-ephem]`. |
| `rpm-builder` GHCR access | — | Yes | Repo must be authorized to pull `ghcr.io/qualcomm-linux/rpm-builder`. |

_Need token or `rpm-builder` access? Contact your org admin._

---

## License

Distributed under the **BSD 3-Clause License**. See [`LICENSE.txt`](LICENSE.txt)
for the full text.
