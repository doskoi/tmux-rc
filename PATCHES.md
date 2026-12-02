# Local patch set

`patches/all` is the recovery and rebuild branch for the local tmux-rc
patches. It aggregates the patch PRs authored from `doskoi/tmux-rc` and
local-only changes on top of `querystory/tmux-rc` `main`.

This is not an upstream PR branch. Never push it to `origin` or use it to
rewrite upstream history.

Base: `676f18d6e82cf5fae8155c368acad417e75d39d3` (2026-12-01). This is the
last upstream commit the branch was assembled on; update it after each rebase.

## Patches

- #766 `Fix macOS false positive in password-prompt detection`:
  `6d2e7cd303b8aade6b58d6961efccd8ccd5e45c2`
- #768 `Support configurable classifier endpoints`:
  `1cdf26f308e4e4b62871d0eb23d904f7fcedec33`
- #770 `Mobile: keep a newly launched pane deliverable until state catches up`:
  `8ba1c59d9c166addaada9f521c28ed058a8bc39c`
- #771 `Keep a slow classification from reading as a stalled watcher`:
  `eeeebff2fb6acbaad9cbcffc5bfacf295fa138a9`
- #774 `Add a configurable language for LLM summaries`:
  `da01f205d646e0a8b018ca890787e464b31ca20f`

## Reapply after an upstream upgrade

Work in a dedicated worktree, not the primary upstream checkout. In this
setup the worktree is `/Users/sj/projects/tmux-rc-wt/patches-all`.

```sh
cd /Users/sj/projects/tmux-rc-wt/patches-all
git fetch origin
git switch patches/all
git rebase --empty=drop origin/main
```

- `--empty=drop` removes a patch that upstream has already merged.
- Resolve conflicts one commit at a time: edit the files, `git add <files>`,
  then `git rebase --continue`. Use `git rebase --abort` to restore the
  pre-rebase branch.
- Keep one commit per PR or local patch; do not squash the set into one commit.
- If upstream merged a PR with changes, the commit may not become empty.
  Keep only the residual local change and record it here.
- To skip a patch on this installation, drop that commit during the rebase.
  Do not edit unrelated upstream code to make a patch fit.
- After a successful rebase, replace the `Base:` line with the new
  `git rev-parse origin/main` value.

## Verify

```sh
git status --short --branch
git log --oneline --reverse origin/main..HEAD
git diff --check
make test
make lint
```

The log should contain one commit for each entry under Patches; #770 and #774
each contain several commits. Some baseline tests fail on a clean
`origin/main` on this macOS host (Bash 3.2 heredoc handling and APFS/tmux
timing). Compare against that baseline before attributing a failure to a
patch.

## Install and restart

The live service runs the `tmux-rc` uv tool through
`~/.local/bin/tmux-rc-run` and loads `~/.config/tmux-rc/tmux-rc.env`.

```sh
uv tool install --force /Users/sj/projects/tmux-rc-wt/patches-all
launchctl kickstart -k "gui/$(id -u)/com.sj.tmux-rc"
curl --noproxy '*' --fail --silent --show-error http://127.0.0.1:18030/api/version
```

The installed package is under
`~/.local/share/uv/tools/tmux-rc/lib/python3.14/site-packages/openbus`.
The classifier overlay and its privacy/configuration notes are in
`~/.config/tmux-rc/patches/Magpie.md`.
