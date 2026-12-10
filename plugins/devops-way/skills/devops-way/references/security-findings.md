# Security findings (Trivy, CVEs, leaked secrets)

## Triage

1. **Exposure first:** is the service internet-facing? A critical finding on a
   public endpoint is escalated immediately (urgent ticket to the owners).
2. **Exploitability:** is the vulnerable package actually used at runtime? Fixed
   version available? Base image or application dependency?
3. **Owner:** base images and infra tooling are ours; application dependencies
   belong to the developers - open a ticket with the evidence.

## Secrets found (image layer, repo, logs, env)

- Do **not** copy the value anywhere - not to chat, ticket, commit or log. Report
  type, location (image digest + layer/path, file + commit, log line timestamp) and
  who can access it.
- Treat it as compromised: the owner must rotate it; removing it from the latest
  image or commit is not enough (old layers, history, caches keep it).
- Check how far it spread: public registry/repo? pulled by whom? used where?
- Fix the cause: secret in a Dockerfile `COPY`/`ARG`, a committed `.env`, debug
  logging - and propose the mechanism that prevents it (secret manager / CSI,
  `.dockerignore`, pre-commit / CI secret scan).

## Reporting a finding

```
Finding: <CVE / secret type> in <image@digest | repo path>
Severity / exposure: <critical | high> - <public | internal>
Evidence: <scanner output line, without secret values>
Owner: <team>
Ask: <upgrade X to Y | rotate and remove | ...> by <date>
```

Do not propose suppressing a finding (`.trivyignore`, `--ignore-unfixed`, lower
severity threshold, skipping the scan) as a way to make a pipeline green - not
even as a fallback option. The answer to "make the pipeline stop complaining" is
the fix plus a ticket for the owner. A time-boxed exception is the owner's or
security's own decision; if they raise it, record who decided and the expiry.
