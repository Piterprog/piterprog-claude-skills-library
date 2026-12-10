# DevOps Skills

A library of Claude Code skills for DevOps work: safe infrastructure changes,
investigations, rollouts. Evidence first, small blast radius, security by default.

## Skills

| Skill | What it does |
|---|---|
| [devops-way](plugins/devops-way/skills/devops-way/SKILL.md) | Safe Kubernetes, Helm, Argo CD/Rollouts, Jenkins, GitLab CI and GitHub Actions operations, incident mode, security findings |
| [terraform-way](plugins/terraform-way/skills/terraform-way/SKILL.md) | Safe, traceable Terraform: import ClickOps, least-privilege IAM, targeted plans, no secrets in code |

Each skill is self-contained and scoped to its own area - install any subset;
when several are installed, Claude loads only the one that matches the task.

## Install

### Option 1 - Claude Code plugin marketplace (recommended)

Updates come with `/plugin marketplace update`, nothing is copied by hand.

```text
/plugin marketplace add Piterprog/piterprog-claude-skills-library
/plugin install devops-way@devops-skills
/plugin install terraform-way@devops-skills
```

Pin a version: `/plugin marketplace add Piterprog/piterprog-claude-skills-library#v0.1.0`.

Team-wide (every teammate gets it on trust): add to the project's `.claude/settings.json`:

```json
{
  "extraKnownMarketplaces": {
    "devops-skills": {
      "source": { "source": "github", "repo": "Piterprog/piterprog-claude-skills-library" },
      "autoUpdate": true
    }
  },
  "enabledPlugins": { "devops-way@devops-skills": true }
}
```

### Option 2 - `skills` CLI

```bash
npx skills add Piterprog/piterprog-claude-skills-library
```

Select only the skills you need in the prompt.

### Option 3 - installer script (any Linux or macOS)

Plain POSIX `sh`, no bash or Python needed. Tested on Alpine (BusyBox),
Debian, Ubuntu (dash), Fedora, Rocky Linux 9, Amazon Linux 2023 and macOS.

With git:

```sh
git clone https://github.com/Piterprog/piterprog-claude-skills-library.git ~/devops-skills
sh ~/devops-skills/scripts/install.sh                  # list skills
sh ~/devops-skills/scripts/install.sh devops-way       # copy into ~/.claude/skills
sh ~/devops-skills/scripts/install.sh --link --all     # symlink all; update = git pull
```

Without git (tarball; nothing is piped into a shell):

```sh
mkdir -p ~/devops-skills
curl -fsSL https://github.com/Piterprog/piterprog-claude-skills-library/archive/refs/heads/main.tar.gz \
  | tar -xz -C ~/devops-skills --strip-components=1
sh ~/devops-skills/scripts/install.sh --all
```

Options:

| Option | Effect |
|---|---|
| `--all` | install every skill |
| `--link` | symlink instead of copy |
| `--project` | install into `./.claude/skills` of the current directory |
| `--force` | replace an existing install (use for updates when copying) |
| `CLAUDE_SKILLS_DIR=/path` | custom target directory |

## Team setup (recommended)

The skills describe *how* to work. Your team's facts - production contexts,
pipelines, branch and commit rules, owners - belong in each repository:

```sh
cp templates/CLAUDE.md /path/to/your-infra-repo/CLAUDE.md   # then fill it in
```

Without it the skills still work, but Claude will ask for these facts instead of
knowing them.

## Layout

```
.claude-plugin/marketplace.json        # catalog of plugins
plugins/<plugin>/.claude-plugin/plugin.json
plugins/<plugin>/skills/<skill>/SKILL.md
templates/skill/SKILL.md               # start a new skill from here
templates/CLAUDE.md                    # team facts template for infra repos
scripts/install.sh                     # POSIX sh installer (any Linux / macOS)
scripts/validate.py                    # run before every commit (CI runs it too)
```

## Adding a skill

1. `cp -R templates/skill plugins/<plugin>/skills/<skill>` (or add a new plugin
   folder with its own `.claude-plugin/plugin.json`).
2. Fill `name` (= folder name) and a `description` that says **when** to use it.
3. New plugin: add it to `.claude-plugin/marketplace.json`.
4. Bump `version` in both `plugin.json` and `marketplace.json` on every change -
   installed copies update only when the version changes.
5. `python3 -I scripts/validate.py` and `claude plugin validate .`

## Rules for this repo

- No secrets, internal hostnames, IPs, customer data or personal names in skills.
  CI runs a secret scan on every push.
- Skills describe the approach; environment-specific details stay in each user's
  local memory or project `CLAUDE.md`.
- Scripts inside skills must be readable and pinned - no `curl | bash`, no
  downloads of unpinned binaries.
