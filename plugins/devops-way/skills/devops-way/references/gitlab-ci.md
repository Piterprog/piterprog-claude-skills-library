# GitLab CI

## A failed pipeline

- Open the failed job, find the first error; check `needs`/stage order, the
  runner (tags, executor, image) and whether the job ran on a protected ref.
- Retrying a deploy job is a deploy: ask first for production environments.
- "Job did not run": evaluate `rules:` (first match wins), `workflow:rules`,
  `changes:` paths and whether the pipeline source is push / MR / schedule / tag.

## Writing and changing `.gitlab-ci.yml`

- Some repos are owned by the developers: change their CI only with the owner's
  agreement; propose the diff instead of pushing it.
- Validate before pushing: the project's CI Lint (UI or `glab ci lint`), and test on
  a branch.
- Prefer `rules:` over `only/except`; keep deploy jobs `when: manual` (or protected
  environments with approvals) for production.
- `resource_group: <env>` serializes deploys to the same environment;
  `interruptible: true` for jobs that may be cancelled by a newer pipeline - never
  for deploys.
- Pin `include:` (project + `ref:` tag/SHA) and job images by tag or digest.
- `environment:` with `name`, `url`, and `on_stop` for review apps - keeps a deploy
  history and enables rollback to a previous deployment.

## Variables and secrets

- Secrets as **protected** variables (masked where the value allows it - masking
  rejects multi-line values such as JSON keys; use a protected **File** variable
  for those) or, better, from a secret manager / cloud via OIDC `id_tokens`; never
  in the YAML or in the repository. A secret already committed is compromised:
  rotate it, removing it from the file is not enough.
- Protected variables reach only protected branches/tags - that is the control;
  do not unprotect a variable to make a feature branch work.
- Do not print variables (`env`, `printenv`, `set -x`) in jobs that have secrets.
- `CI_JOB_TOKEN` has the job's scope - restrict the project's job-token allowlist
  rather than using personal tokens.
- Cloud access via OIDC (GCP Workload Identity Federation, AWS role) instead of
  long-lived keys in variables.
