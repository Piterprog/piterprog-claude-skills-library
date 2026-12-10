# CI/CD pipelines - common rules

Tool-specific playbooks: `jenkins.md`, `gitlab-ci.md`, `github-actions.md`.

## A failed build or deploy (any CI)

1. Find the first real error, not the last line; note stage/job and runner/agent.
2. Classify: code/test failure (developers), infrastructure failure (runner/agent,
   registry, credentials, quota - ours), flaky (rerun once, then report as flaky).
3. Compare with the last green run: commit, base image, tool/plugin versions,
   credential expiry.
4. Rerun only when the cause is understood or clearly transient. A rerun of a
   deploy job is a deploy - ask first in production.

## Changing any pipeline

- Find where the definition is really loaded from (default branch vs the ref
  being built, included templates, shared libraries).
- Test on a non-production branch/job first; lint where the tool offers it.
- Credentials only from the CI's secret store or OIDC; never echo them.
- Do not remove a security step (scan, signing, approval gate) to make a run pass.
- Deploy jobs: serialized per environment, manual/approved for production,
  with the previous version known for rollback.
- Commit locally with a clear message; pushing is the user's call unless agreed.
