# Kubernetes troubleshooting

Always pass `--context <ctx> -n <ns>`. Evidence before action: deleting or
restarting a pod destroys its previous logs and resets its events.

## Collect first (read-only)

```sh
kubectl get pod <pod> -o wide                      # status, restarts, node
kubectl describe pod <pod>                         # Last State, Reason, Exit Code, Events
kubectl logs <pod> -c <container> --previous       # logs of the crashed container
kubectl get events --sort-by=.lastTimestamp | tail -30
kubectl top pod <pod> --containers                 # usage vs limits
kubectl rollout history deploy/<name>              # did a release just happen?
```

Save what matters (previous logs, describe output) to the ticket or a file before
any delete/restart.

## Read the signal

| Symptom | Look at | Usual cause |
|---|---|---|
| `CrashLoopBackOff`, exit code 1/2 | `logs --previous` | app error, bad config/secret, missing dependency |
| `OOMKilled`, exit code 137 | limits vs `top`, memory graph before the kill | limit too low, leak, traffic spike, one heavy request type |
| Exit 137 without OOMKilled | events, liveness probe | probe killed a slow app; preStop/termination too short |
| `Pending` | `describe` Events | insufficient CPU/memory, node selector/taint, PVC zone, quota |
| `ImagePullBackOff` | Events | tag missing, registry auth, wrong repo |
| Stuck `Terminating` | finalizers, node status | node NotReady, finalizer on PVC/CRD |
| Restarts only at peaks | HPA, `top`, LB latency | under-provisioned; scale or fix the hot path |

Correlate with the last deploy: a crash that starts minutes after a rollout is
the release until proven otherwise -> rollback is the first proposal.

## Fixes and their blast radius

- **"Just delete the pod"** in production: first collect the evidence above, then
  ask. Deleting a pod of a Deployment is a restart, not a fix - say what you expect
  it to change. Never delete a StatefulSet pod, a PVC, or a namespace without the
  owner's explicit approval.
- **Stuck Terminating:** find out why (node down? finalizer?) before
  `--grace-period=0 --force` - forcing it on a StatefulSet can run two copies.
- **OOM:** raise the limit only with data (usage graph, request pattern); also open
  a ticket for the owners if the cause is the application (leak, unbounded request).
- **Probes:** tune timeouts with evidence; do not remove a liveness probe to stop
  restarts - that hides the problem.
- **Rollout restart** (`kubectl rollout restart`) restarts every pod of the
  workload - state the rollout strategy and capacity before doing it in prod.
