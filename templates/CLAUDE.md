# Team facts for Claude Code

<!--
Copy this file to the root of each infrastructure repository as CLAUDE.md and
fill it in. The skills in this library (devops-way, terraform-way) describe HOW
to work; this file tells Claude WHERE things are and WHAT your team's rules are.
Keep it short and factual. No secrets, passwords, tokens or keys here - only
names and locations. Delete sections you do not need.
-->

## Environments

| Env | Kube context | Namespaces | Cloud project / account | Production? |
|---|---|---|---|---|
| dev | `<context>` | `<ns>` | `<project>` | no |
| stage | `<context>` | `<ns>` | `<project>` | no |
| prod | `<context>` | `<ns>` | `<project>` | **yes** - read-only unless the user confirms the exact action |

Anything not listed here: ask before touching it.

## How changes reach each environment

- Applications: `<Argo CD apps / Helm via Jenkins / GitLab CI / GitHub Actions>`,
  approval: `<who / which gate>`.
- Infrastructure (Terraform): roots `<paths>`, state in `<backend>`, applied by
  `<pipeline or person>`.
- The pipeline definition is loaded from `<branch>` (e.g. Jenkinsfile always from
  `main`, even for tag builds).

## Git and tickets

- Branch policy: `<e.g. commit straight to main in this repo | feature branch + MR>`.
- Who pushes: `<Claude commits locally, the user pushes>`.
- Commit format: `<TICKET>: <ENV> - <what> (<why>)`.
- Tickets: `<Jira project key / tracker URL>`; progress comments in `<language>`.
- Repository files and comments in `<language>`.

## Ownership

| Area | Owner | Notes |
|---|---|---|
| Clusters, node pools, ingress, CI/CD, Terraform | `<infra team>` | ours |
| Application code and app configs | `<dev team / person>` | report with evidence, do not patch |
| Security findings in app dependencies | `<dev team>` | urgent ticket if public-facing |

## Secrets

- Stored in `<Secret Manager / Vault / CSI driver / CI variables>`.
- Workloads get cloud access via `<Workload Identity / IRSA>`; no key files.

## Observability

- Logs: `<tool / URL>`; metrics and dashboards: `<Grafana URL>`; alerts go to
  `<channel>`; traces: `<tool>`.
- Production databases: read-only user `<name>`, reachable via `<VPN / proxy>`.

## Do not touch

- `<services that are deprecated / owned by other teams / frozen>`
- `<files that belong to developers, e.g. app CI config>`
