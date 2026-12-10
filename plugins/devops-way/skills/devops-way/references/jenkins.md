# Jenkins

## A failed build

1. Find the first real error, not the last line: `ERROR`, `error:`, `FAILED`,
   `hudson.AbortException`, non-zero exit; note the stage and agent.
2. Agent problems (pod pending, OOMKilled agent container, workspace full, image
   pull) are ours; test/compile failures go to the developers with the log excerpt.
3. Compare with the last green build: commit, base image, plugin update,
   expired credential.
4. **Replay** runs a modified pipeline once without committing - good for
   diagnosis, never a fix. **Rebuild/rerun** of a deploy job is a deploy: ask first
   in production.

## Pipeline code (Jenkinsfile / shared libraries)

- Know where the Jenkinsfile is loaded from: multibranch/tag jobs may load it from
  the default branch while checking out the tag's code - a fix in the Jenkinsfile
  applies to every tag build immediately. Test on a non-production job first.
- CPS (Groovy) gotchas that local tests do not catch: closures with two
  parameters in `collect`/`each` over maps are a known failure on many
  workflow-cps versions (it depends on the installed plugin - treat it as a bug
  until tested on this Jenkins); non-serializable objects across steps need
  `@NonCPS` helpers. Keep logic in simple loops or shell.
- `input` / approval steps are the release gate - do not remove them to speed up.
  A stage-level `input` frees the agent while waiting only when the pipeline uses
  `agent none` at the top; with a pipeline-level agent the pod is held anyway.
- Commit Jenkinsfile changes with a clear message; pushing is the user's call
  unless agreed.

## Credentials

- Use `withCredentials` / `credentials()` bindings; never `echo` a secret, never
  `set -x` around it, never write it to the workspace or archive it as an artifact.
- No Groovy interpolation of secrets: `sh 'curl -H "Authorization: Bearer $TOKEN" ...'`
  (single quotes, the shell expands it) - not `sh "... ${TOKEN}"`, which bakes the
  value into the script Jenkins logs and warns about. Single quotes stop the log /
  script leak, not process-list exposure: the value is still in the command's argv.
  Where `ps` on the agent matters, pass it via a file or stdin
  (`curl -H @header-file`, `--config`, `--password-stdin`).
- Cloud access from Kubernetes agents via Workload Identity / IRSA, not key files.

## Kubernetes agents

- Pod templates: requests/limits sized for the heaviest stage; tolerations and node
  selectors for the build pool; `restartPolicy: Never`.
- Image builds with kaniko: registry cache for layers, `--cache=true`; check cache
  growth periodically.
- A scanner stage (e.g. Trivy) runs before push; findings go to owners - do not
  delete the stage to make a build pass.

## Configuration and upgrades

- Job configuration as code (Jenkinsfile, JCasC) beats UI edits. If a job's
  `config.xml` must be changed via REST, fetch it, diff the change, post it back,
  and keep the previous version.
- Upgrades: backup `JENKINS_HOME` (or a volume snapshot) first, upgrade on LTS,
  update plugins in the same window, remove unused plugins, read the changelog for
  Java requirements. Verify a sample of jobs after the upgrade.
- Script approvals and sandbox exceptions widen what pipelines can do - approve
  only what you understand.
