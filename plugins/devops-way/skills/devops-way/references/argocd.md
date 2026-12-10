# Argo CD

Git is the source of truth. A change made with `kubectl` on an auto-synced app is
reverted by self-heal; a change made in the Argo CD UI is lost on the next sync.
Change Git, let Argo CD apply it.

## Read the state first

```sh
argocd app get <app>                 # Sync status, Health, last sync revision, conditions
argocd app diff <app>                # what a sync would change right now
argocd app history <app>             # deployed revisions (rollback targets)
argocd app resources <app> --orphaned
```

| Sync / Health | Meaning | First step |
|---|---|---|
| OutOfSync / Healthy | Git differs from live (new commit or drift) | `app diff`; drift from manual edits -> fix in Git or `ignoreDifferences` with a reason |
| Synced / Degraded | applied, workload unhealthy | troubleshoot the workload (`k8s-troubleshooting.md`), not Argo CD |
| Synced / Progressing for long | rollout waiting, hook running, PVC pending | `app get` conditions, hook Job logs |
| Unknown / ComparisonError | render failed (Helm/Kustomize error, repo access) | `app get` message; render locally with the same versions |
| OutOfSync forever after sync | field mutated by a controller/webhook | `ignoreDifferences` for that field (documented), not disabling self-heal |

## Sync safely

- `app diff` before a manual sync: a sync applies everything that drifted, not
  only your change.
- **Prune** deletes live resources missing from Git. List them first
  (`app diff`, `--orphaned`); never prune PVCs, CRDs or namespaces without the
  owner. Prefer `Prune=false` / `Delete=false` annotations on stateful resources.
- Sync waves and hooks run in order: a failed PreSync hook (migration Job) blocks
  the sync - read the Job logs before retrying.
- `--force` (replace) recreates resources - treat it as a delete + create.
- "Hard refresh" only re-reads Git/manifests; it is safe and changes nothing live.

## Rollback

- GitOps way: `git revert` the bad commit -> Argo CD syncs the previous state.
  This keeps Git and the cluster consistent.
- With automated **prune**, the revert also deletes every resource the bad commit
  added. Check `git show --stat <commit>` / `argocd app diff` after the revert
  commit and before it syncs; stop if a stateful resource (PVC, DB, queue) would go.
- Find out why it is Degraded (app conditions, pod events, previous logs) before
  or while rolling back - after the revert the evidence is gone.
- `argocd app rollback <app> <id>` is refused while automated sync is on; turning
  auto-sync off to roll back means Git now disagrees with the cluster - record it
  and turn it back on after the revert lands.
- Argo Rollouts apps: use `kubectl argo rollouts abort/undo` (`argo-rollouts.md`).

## Do not

- Disable auto-sync or self-heal to "fix" something without telling the owners -
  it hides drift.
- `kubectl edit` a resource managed by an auto-synced app and expect it to stay.
- Put plaintext secrets in Git for Argo CD: use External Secrets / Sealed Secrets /
  CSI with a secret manager.
- Delete an Application with the cascade finalizer unless you mean to delete all
  its resources (`argocd app delete --cascade=false` keeps them).

## Projects, RBAC, upgrades

- AppProjects restrict source repos, destinations and resource kinds: least
  privilege per team; no `*` destinations for app teams.
- Upgrading across majors (2.x -> 3.x): read the upgrade notes for every minor in
  between. 3.0 changed RBAC defaults - `update`/`delete` no longer cover an app's
  managed resources (`update/*`, `delete/*` needed) and logs need an explicit
  `logs, get` policy. Upgrade a non-production instance first; keep the Argo CD
  CLI used in pipelines in step with the server.
