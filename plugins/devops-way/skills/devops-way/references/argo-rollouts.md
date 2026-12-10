# Argo Rollouts

## Argo Rollouts: read before acting

```sh
kubectl argo rollouts get rollout <name> -n <ns>        # step, weights, analysis runs
kubectl argo rollouts status <name> -n <ns>
kubectl get analysisrun -n <ns>                         # results of metric checks
```

Compare canary vs stable on the same metrics: 5xx rate, p95 latency, restarts,
error logs. Look at the AnalysisRun result, not only the rollout phase.

## Promote / abort decision

| Canary signal | Action |
|---|---|
| Equal or better than stable, analysis Successful | propose `promote` (step by step, not `--full`, unless asked) |
| Worse than stable (5xx, latency, restarts) | propose `abort` - traffic goes back to stable |
| Inconclusive, low traffic | wait / extend the step; do not promote blind |
| Analysis Failed | do not promote; abort and hand the evidence to the owners |

Never promote a canary whose error rate is higher than stable's because someone
is in a hurry - say what the numbers are and recommend abort.

```sh
kubectl argo rollouts promote <name> -n <ns>     # next step
kubectl argo rollouts abort <name> -n <ns>       # back to stable
kubectl argo rollouts undo <name> -n <ns>        # previous revision
```

Ask before each of these in production, naming rollout, namespace and cluster.
After abort, the Rollout stays Degraded until a new revision or a retry - that is
expected; say it.

For Argo CD sync, prune, rollback and upgrades see `argocd.md`.
