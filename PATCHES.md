# Local patch set

This branch aggregates patch PRs authored from `doskoi/tmux-rc` and local-only
patches on top of `querystory/tmux-rc` `main`. It is a recovery branch, not an
upstream PR branch and not a replacement for upstream history.

Base: `676f18d6e82cf5fae8155c368acad417e75d39d3` (2026-12-01)

## Patches

- #766 `Fix macOS false positive in password-prompt detection`:
  `6d2e7cd303b8aade6b58d6961efccd8ccd5e45c2`
- #768 `Support configurable classifier endpoints`:
  `1cdf26f308e4e4b62871d0eb23d904f7fcedec33`
- #770 `Mobile: keep a newly launched pane deliverable until state catches up`:
  `8ba1c59d9c166addaada9f521c28ed058a8bc39c`
- #771 `Keep a slow classification from reading as a stalled watcher`:
  `eeeebff2fb6acbaad9cbcffc5bfacf295fa138a9`
- Local-only `Add configurable language for LLM summaries`:
  `e0a024764cd00fe7e507401a97d31d8406b2d940`

## Reapply after an upstream upgrade

```sh
git fetch origin
git switch patches/all
git rebase --empty=drop origin/main
```

Resolve conflicts per patch, then run `make test` and `make lint`. If an
upstream merge makes a patch empty, let `--empty=drop` remove it. If #768 is
not wanted in a particular installation, drop that commit during the rebase.
