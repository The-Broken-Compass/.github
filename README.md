# .github

Shared workflows, templates and community health files for The Broken Compass.

| Path | What it is |
|---|---|
| `.github/workflows/addon-release.yml` | Reusable: package an addon with [BigWigsMods/packager](https://github.com/BigWigsMods/packager) and upload it to CurseForge and a GitHub release. |
| `.github/workflows/addon-check.yml` | Reusable: luacheck, TOC lint, BOM and line ending check. |
| `workflow-templates/` | Starter workflows that call the two above. Org repos get them under Actions, New workflow. |
| `scripts/toc_lint.py`, `scripts/text_lint.py` | The lint scripts `addon-check.yml` runs. Stdlib Python, so they run locally too: `py scripts/toc_lint.py path/to/addon`. |
| `luacheck/wow.luacheckrc` | The luacheck config used when an addon has no `.luacheckrc`. Copy it into the addon as a starting point. |
| `profile/README.md` | The org profile page. |
| `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, `SUPPORT.md`, `.github/ISSUE_TEMPLATE/`, `.github/pull_request_template.md` | Defaults for every org repo that does not have its own. |

## Release workflow

`addon-release.yml` runs the packager once, for one CurseForge project. An addon that ships to several projects (Campfire Tales has one for Retail and one for Forever) calls it from a matrix, one entry per project.

### Inputs

| Input | Type | Default | What it does |
|---|---|---|---|
| `curse-id` | string | `''` | CurseForge project id, passed as `-p`. Empty: nothing is uploaded to CurseForge (the CurseForge token is not handed to the packager). |
| `game-version` | string | `''` | Passed as `-g`. A game type (`retail`/`mainline`, `forever`/`camelot`, `classic`, ...) takes that type's Interface value from the TOC files; a version (`12.1.7`, `1.60.1`) or comma list of versions overrides detection. Empty: the packager works it out from the TOC files. |
| `github-release` | boolean | `true` | Create or update the GitHub release for the tag and attach the zip. When `false` the GitHub token is not handed to the packager, so it skips the release. |
| `args` | string | `''` | Extra packager flags, added after the ones above. |

### Secret

| Secret | Required | What it is |
|---|---|---|
| `CF_API_KEY` | no | CurseForge API token. Set as an org secret; pass it through from the caller. Only used when `curse-id` is set. |

The caller's job needs `permissions: contents: write` for the GitHub release.

### Example caller

```yaml
name: release

on:
  push:
    tags: ['v*']

permissions:
  contents: read

jobs:
  release:
    name: release (${{ matrix.flavor }})
    strategy:
      fail-fast: false
      matrix:
        include:
          - flavor: retail
            curse-id: '1856950'
            github-release: true
          - flavor: forever
            curse-id: '1856653'
            github-release: false
    permissions:
      contents: write
    uses: The-Broken-Compass/.github/.github/workflows/addon-release.yml@main
    with:
      curse-id: ${{ matrix.curse-id }}
      game-version: ${{ matrix.flavor }}
      github-release: ${{ matrix.github-release }}
    secrets:
      CF_API_KEY: ${{ secrets.CF_API_KEY }}
```

Set `github-release: true` on one matrix entry only. The entries run in parallel and the packager creates the release if it does not exist yet, so two of them would race to create it.

With `-g forever` the packager only takes Forever Interface values (`16xxx`) from the TOC files and adds `-forever` to the zip name; with `-g retail` it takes the retail ones. So for an addon with one TOC per client (`MyAddon_Mainline.toc`, `MyAddon_Camelot.toc`) or one TOC with `## Interface: 120107, 16001`, each project gets the zip tagged with its own game version.

Tags decide the CurseForge release type: `v1.2.0` is a release, `v1.2.0-beta.1` a beta, `v1.2.0-alpha.1` an alpha.

## Check workflow

`addon-check.yml` takes no required inputs:

```yaml
jobs:
  checks:
    uses: The-Broken-Compass/.github/.github/workflows/addon-check.yml@main
```

Optional inputs: `shared-ref` (which ref of this repo to take the scripts and default luacheck config from, default `main`) and `lua-version` (default `5.1`, the version the game embeds).

- **luacheck** uses the addon's `.luacheckrc` if it has one, else `luacheck/wow.luacheckrc`. Errors, including syntax errors, fail the job; warnings are reported as annotations but do not fail it yet. The job reads luacheck's exit code (1 is warnings only, 2 and up is errors or a failed run) rather than using `continue-on-error`, which would also let a file that does not parse through.
- **TOC lint** checks that every file each TOC lists exists (and the files those XML files include), that every `.lua` file is listed somewhere unless `.pkgmeta` ignores it, and that Interface values are numbers. Paths under `.pkgmeta` externals are skipped, since the packager fetches them at build time.
- **Text lint** fails on a UTF-8 BOM or mixed line endings in text files.

## Pinning

Third-party actions are pinned to a full commit SHA with the version in a comment, and Dependabot bumps them weekly. The org's own reusable workflows are called at `@main`.
