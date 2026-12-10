# Helm

Always `--kube-context <ctx> -n <ns>`. Know the current revision before changing it.

## Before an upgrade

```sh
helm status <release>
helm history <release> --max 5                     # current revision = rollback target
helm get values <release> -o yaml > current-values.yaml   # what is really deployed
helm diff upgrade <release> <chart> --version <v> -f <values> # helm-diff plugin
```

No `helm diff` plugin: `helm template` old and new and diff the rendered manifests.
Show the diff summary (which kinds change, any deletions) before upgrading.

## Values: the classic trap

- `--reuse-values` reuses the last release's values but **ignores new defaults
  added in a newer chart version** - an upgrade can silently miss required values.
- For a chart version bump prefer a reviewed values file (`-f values.yaml`), or
  `--reset-then-reuse-values` (chart defaults + last release values + overrides).
- For a values-only change on the same chart version, `--reuse-values` with a
  small `--set` is acceptable - say so explicitly.
- Never let chart defaults replace production values unnoticed: the diff is the proof.

## Upgrade

```sh
helm upgrade <release> <chart> --version <v> -f values.yaml --wait --timeout 10m \
  --rollback-on-failure          # Helm 4; on Helm 3 use --atomic
```

Pin `--version`. One release at a time in production; dev/stage first.

## Rollback

```sh
helm rollback <release> <revision> --wait
```

Rollback restores manifests, not data: database migrations or deleted PVCs do not
come back. Say so when the release included a migration.

## Uninstall

Production `helm uninstall` only when the user asked for exactly that release;
check `helm get manifest` for PVCs / CRDs and what will be lost first.
