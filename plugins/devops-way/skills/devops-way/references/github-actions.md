# GitHub Actions

## A failed workflow

- `gh run list`, `gh run view <id> --log-failed`: the first real error and the step.
- Re-running a deploy workflow is a deploy: ask first for production.
- "Workflow did not trigger": check `on:` filters (branches, paths, tags), whether
  the workflow file exists on the default branch for that event, and
  `if:` conditions.

## Writing and changing workflows

- **Least privilege token:** set `permissions:` at the top (start from
  `contents: read`) and raise per job only where needed.
- **Pin third-party actions by full commit SHA** (with a version comment); tags can
  be moved. First-party `actions/*` by major tag is a common, accepted compromise.
- **Script injection:** never put untrusted `${{ github.event.* }}` (PR title,
  branch name, issue body) directly in `run:`; pass it via `env:` and quote it.
- **`pull_request_target` and `workflow_run`** run with secrets in the base repo
  context (the workflow file comes from the base branch) - never check out and
  execute PR code in them. Safe split: an unprivileged `pull_request` workflow
  builds and uploads an artifact; a privileged `workflow_run` workflow checks
  `github.event.workflow_run.event == 'pull_request'`, downloads the artifact to
  `runner.temp` and treats its contents (including any PR number) as untrusted data.
- `concurrency:` group per environment for deploys (`cancel-in-progress: false`
  for deploys, `true` for CI).
- **Environments** with required reviewers and branch rules for production; secrets
  scoped to the environment.
- Lint with `actionlint`; test on a branch / fork first.

## Secrets and cloud access

- Repository/environment secrets; GitHub masks them in logs, but transformations
  (base64, splitting) defeat masking - do not print derived values.
- **OIDC** to the cloud (`permissions: id-token: write`; GCP Workload Identity
  Federation / AWS role) instead of JSON keys or access keys in secrets. Restrict
  the trust to repo + branch/environment.
- Self-hosted runners on public repos execute untrusted PR code - do not use them
  there.
