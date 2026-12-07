# Contributing

Thanks for helping out. This applies to every repo in The Broken Compass unless the repo has its own CONTRIBUTING.md.

## Commits and pull requests

- Work on a branch, never straight on `main` or `beta`.
- Open a pull request into `beta`. `main` only takes merges from `beta` once a beta has been tested. Keep it to one change; if it needs two commit types to describe it, it is probably two pull requests.
- Pull requests are squash merged, so the PR title becomes the commit on `main`. It has to be a valid [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) header:

  ```
  <type>[(scope)][!]: <description>
  ```

  Lowercase, imperative ("add", "fix", not "added"), no full stop, under about 60 characters. For example `fix(journal): keep entries after /reload`.

| Type | Use for |
|---|---|
| `feat` | something new a player can see or use |
| `fix` | a bug a player can hit |
| `perf` | faster or lighter, same behaviour |
| `refactor` | code moved or reworked, no behaviour change |
| `docs` | README, comments, docs only |
| `style` | formatting only |
| `test` | tests only |
| `build` | packaging, TOC, `.pkgmeta` |
| `ci` | GitHub Actions |
| `chore` | anything else that does not change the addon |
| `revert` | reverting an earlier commit |

A breaking change gets a `!` before the colon (`feat(sync)!: change the share format`) and a `BREAKING CHANGE:` line in the PR description saying what players have to do. For an addon that usually means saved variables are reset or changed with no migration, a slash command was removed, or another addon is now required.

Checks run on every pull request: luacheck (syntax errors fail, warnings are only reported for now), a TOC lint and a check for byte order marks and mixed line endings. Please keep them green.

## Branches and releases

| Branch | What lands there | What ships from it |
|---|---|---|
| `beta` | every feature and fix PR | `vX.Y.Z-beta.N` tags, as CurseForge beta files |
| `main` | a `beta` → `main` PR once a beta has been tested | `vX.Y.Z` tags, as CurseForge releases |

Releases are built by the `release` workflow from a git tag. Do not bump version numbers by hand: put `## Version: @project-version@` in the TOC and the packager fills in the tag. Only org owners push tags.

**Beta**

1. Merge the PRs you want testers to try into `beta` and make sure the checks pass.
2. Tag the tip of `beta` with the next beta number and push it:

   ```sh
   git switch beta && git pull
   git tag v1.4.0-beta.1
   git push origin v1.4.0-beta.1
   ```

3. CurseForge gets a beta file. Players only see it if they set the addon to beta in the CurseForge app.

**Release**

1. Open a PR from `beta` into `main` and merge it with a merge commit (not squash), so the beta tags stay in `main`'s history.
2. Tag `main` and push it: `git tag v1.4.0 && git push origin v1.4.0`.
3. The workflow uploads one file to the addon's CurseForge project, tagged for every client its TOCs list, and makes a GitHub release.
4. If anything was fixed on `main` directly, merge `main` back into `beta`.

The tag decides the release type on CurseForge:

| Tag | CurseForge file type |
|---|---|
| `v1.4.0` | release |
| `v1.4.0-beta.1` | beta |
| `v1.4.0-alpha.1` | alpha |

The changelog is built from the commits since the previous tag, which is another reason the PR titles matter.

## Testing in both clients

We ship for two clients and they do not share an API in every corner, so test in each one the addon supports before asking for review, and say which in the PR.

| Client | AddOns folder |
|---|---|
| Retail (Midnight) | `World of Warcraft\_retail_\Interface\AddOns` |
| WoW: Forever | `World of Warcraft\_forever_\Interface\AddOns` |

- Link or copy your working copy into the AddOns folder under the addon's folder name (the TOC file name without `.toc`). A directory junction (`mklink /J`) saves copying after every change.
- Turn on Lua errors with `/console scriptErrors 1`, or better, install BugGrabber and BugSack.
- `/reload` after each change. A new or renamed file needs a full client restart, as do TOC changes.
- If the addon talks to TRP3 or another addon, test with it loaded and without it.
- For anything that sends addon messages, test with a second character in a group or guild.

## Lua style

- Four spaces, no tabs.
- No new globals. Use the addon namespace (`local addonName, ns = ...`) and `local` for everything else. Saved variables and slash commands are the exceptions.
- Keep each file listed in the TOC. The TOC lint fails if a `.lua` file is not loaded anywhere, unless `.pkgmeta` ignores it.
- Guard API that only exists in one client (`if C_Something then`) rather than splitting files, unless the difference is large.
- Save files as UTF-8 without a byte order mark, one kind of line ending per file.
- If luacheck warns about a global the game provides, add it to the repo's `.luacheckrc` instead of turning the warning off.
