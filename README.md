# Heman Skills

**The coding loop only.** Repo: https://github.com/hadhwaryu/heman-skills

For reviews, RCA, docs, career, office, and community specialist installs, use **[heman-agent-skills](https://github.com/hadhwaryu/heman-agent-skills)** — keep that toolkit separate so the agent is not choosing between two menus for the same job.

## What lives here

1. **Always-on craft** — Karpathy (`rules/karpathy-guidelines.mdc` → `~/.cursor/rules/`).
2. **One coding orchestrator** — `heman-dev` (+ `spec` + `ship`). Chat, Park/Promote, Hygiene, wait-words, Craft (thin slices, tests, doubt, security floor, done bar).
3. **Loop references** — `references/` checklists the Craft section may cite (DoD, testing, security). Not a second skill catalog.

**Not here:** review/RCA/career skills, Addy/Matt specialist packs, `plan-and-loop`. Those stay in heman-agent-skills (and must not replace `heman-dev` on onboarded repos).

## Install (loop only)

```bash
ROOT="$HOME/Desktop/Heman_Projects/heman-skills/skills"
for s in heman-dev spec ship; do
  ln -sfn "$ROOT/$s" "$HOME/.cursor/skills/$s"
  ln -sfn "$ROOT/$s" "$HOME/.claude/skills/$s"
done

mkdir -p "$HOME/.cursor/rules"
ln -sfn "$HOME/Desktop/Heman_Projects/heman-skills/rules/karpathy-guidelines.mdc" \
  "$HOME/.cursor/rules/karpathy-guidelines.mdc"
```

Install the toolkit separately via heman-agent-skills `./install.sh` when you want those jobs.

## heman-dev flow

```
chat / ask / explain     →  answer only (no branch, no park, no edits, no git)

new Agent window / coding intent, lane unclear
        →  hygiene → wip/<timestamp> (Park) → you name the lane → Promote

hotfix + few sentences  →  hygiene → fix/<slug> → Craft patch → Done bar → ship → merge

feature + few sentences →  hygiene → feat/<slug> → sharpen if vague → interview → proposed spec
        →  "specs approved"  →  plan (each task has Done when)
        →  "plan approved" / "let's build"  →  Craft
        →  Done bar → ship → merge
```

Hygiene **reports** dirty/behind; it does not auto-clean. Say `sync main` for the clean/pull/prune ritual (also drops empty local `wip/*`).

**Promote:** rename `wip/…` → named branch if it has this job’s commits; else create from `main` and delete empty `wip/*`.

## Status words

| Waiting | You say |
|---|---|
| just talking | `chat` / `ask` / `explain` (or a plain question) |
| parked on `wip/…` | `hotfix` / `feature` / `update` / `cleanup` |
| tree dirty / behind | `sync main` |
| after proposed spec | `specs approved` (writes the plan) |
| after plan | `plan approved` or `let's build` (starts build) |
| after build / hotfix | `ship` |
| after PR | **`merge`** (aliases: `continue`, `merge it`, `land it`) |
| anytime | `where are we` |

## Split at a glance

| Need | Repo |
|---|---|
| Ship code with gates | **heman-skills** (`heman-dev`) |
| Review / RCA / exec / career / office / community depth | **heman-agent-skills** |

Related: `onboard-repo`, `security-audit` (Claude).
