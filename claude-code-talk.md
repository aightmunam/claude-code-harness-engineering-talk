---
title: "Shipping with Claude Code"
sub_title: "The harness, habits, and hacks I wish I'd built on day one"
author: Munam Mubashir
---

<!-- jump_to_middle -->

# Shipping with Claude Code

*~30 min. For folks who already live in Claude Code. Interrupt me whenever.*


<!-- end_slide -->

## The skeptical phase

What I used to believe (and honestly, some of it was right):

<!-- pause -->

- Autocomplete on steroids → plausibly wrong code
<!-- pause -->
- It would confidently call methods on packages it had hallucinated into existence
<!-- pause -->
- Reviewing bad output cost more than just typing the thing
<!-- pause -->
- I'd lose the **mental model** of my own codebase
<!-- pause -->
- "Vibe coding" was producing demo-ware, not software

![image:width:30%](gifs/bad-feeling.gif)


<!-- end_slide -->

## What changed

Two things shifted: the tool, and my **workflow around** the tool.

<!-- column_layout: [1, 1] -->

<!-- column: 0 -->

**The tool got better**
- Long-context models
- Plan mode
- Subagents, hooks, skills
- MCP ecosystem

<!-- column: 1 -->

**My practice got better**
- Stopped asking for code, started asking for plans
- Invested in CLAUDE.md
- Stopped trusting; started verifying
- Learned to push back on the agent

<!-- reset_layout -->


<!-- end_slide -->

## Where I am now

<!-- font_size: 2 -->

> **70%+** of the code I ship starts in a Claude Code session.

The human work moved up: architecture, code review, taste, and **building the harness** that makes AI effective in this codebase.


<!-- end_slide -->

## The four extension points

<!-- column_layout: [1, 1] -->

<!-- column: 0 -->

**CLAUDE.md** *(policy)*
Always-loaded instructions. Tiny, universal.

**Skills** *(reusable routines)*
A prompt + resources Claude loads **on demand**.

<!-- column: 1 -->

**Subagents** *(isolated workers)*
Fresh context, one job, returns a result.

**Hooks** *(deterministic control)*
Shell scripts on lifecycle events. Not AI, just guardrails.

<!-- reset_layout -->

<!-- pause -->

**Rule of thumb:** policy in CLAUDE.md, execution in Skills, isolation in Subagents, enforcement in Hooks.

*Source: [alexop.dev on Claude Code's Full Stack](https://alexop.dev/posts/understanding-claude-code-full-stack/)*


<!-- end_slide -->

## Back pressure is the job

Every tool in this talk is a way to push back on an agent that would otherwise run past you.

- **CLAUDE.md, Skills, Plan mode** → *feedforward* (prevent before it happens)
- **Hooks, tests, reviews** → *feedback* (automated catch & correct)
- **You, steering mid-session** → *feedback* too, but paid in your attention instead of automation

<!-- pause -->

**How to spend it well:**

- **Make the linter do it.** Syntax, style, imports, layer boundaries: encoded beats prose. Tools like `import-linter` pay for themselves.
- **Types and tests are your unattended reviewers.** Schema validators, type checkers, and failing tests catch whole bug families before you look at the diff.
- **Every repeated *"please don't do that again"* is a missing rule.** Lint, type, test, or hook: pick the one that fits.
- **An encoded rule runs every time. A prose rule runs when Claude remembers to.**

<!-- pause -->

> Passive acceptance produces bad code. Active *but well-aimed* steering produces good.

*Sources: [Huntley](https://ghuntley.com/pressure/), [Fowler](https://martinfowler.com/articles/harness-engineering.html)*


<!-- end_slide -->

## CLAUDE.md

<!-- font_size: 3 -->

The highest-leverage file
in your repo.


<!-- end_slide -->

## Bad CLAUDE.mds in the wild

The patterns you'll spot across teams:

🚩 **Files over 900 lines / 30KB.**
Always loaded. Claude re-reads the whole thing on every prompt.

🚩 **`(CRITICAL)` and `(IMPORTANT)` sprinkled inline for emphasis.**
When everything is critical, nothing is.

🚩 **Links to specific PRs as "reference examples".**
They rot in weeks. Reference the pattern, not the artifact.

🚩 **Five-plus code blocks teaching one concept.**
That's a doc, not a rule. It doesn't belong in your always-loaded file.

<!-- pause -->

**And when the team has fully given up, you get this:**

```markdown
# My Project Rules
- Use 4-space indentation (PEP 8)
- Always use type hints
- Prefer f-strings over `.format()`
- Use snake_case for variables
- Group imports: stdlib, third-party, local
- ... (47 more lines)
- Also: be helpful, be concise, don't hallucinate, please stop apologizing
```

Every line is a linter's job.



<!-- end_slide -->

## The data is lukewarm. Here's why I still write one.

Feb 2026 ETH Zurich study: [arXiv 2602.11988](https://arxiv.org/html/2602.11988). 138 instances, 12 repos, 4 agents.

| Context file source | Success rate     | Token cost   |
|---------------------|------------------|--------------|
| **Auto-generated**  | −0.5% to −2%     | +20% to +23% |
| **Hand-written**    | +4% (AGENTbench) | up to +19%   |

Hand-written beat auto-generated in **every agent tested**.

![image:width:25%](gifs/obi-wan-chosen-one.gif)

<!-- pause -->

**So why keep one?**

**1.** The "don't bother" case is built on auto-generated. Hand-written tells a different story.

**2.** Benchmarks measure single-task success. CLAUDE.md is for team-wide consistency, non-obvious rules, and stopping *"please don't do that again"*.

**3.** It's the only always-on channel. Skills load on demand. Hooks don't teach patterns. Subagents are isolated.

<!-- pause -->

> **The fix is in the file, not abandoning it.** Keep it small. Hand-written. Defer depth to docs.


<!-- end_slide -->

## Our CLAUDE.md

```markdown
# device-config-service

FastAPI service that devices call to fetch their
configuration and report state (Python 3.13, FastAPI, async
SQLAlchemy, Postgres).

## Commands
Run everything through `just`. Prefix manual Python calls
with `poetry run`.
- `just test` runs pytest with `--maxfail=1`
- `just lint` runs all pre-commit hooks

After any code change, run `just lint` and `just test`.

## Don't
- Don't modify older API versions for any reason. New work
  goes in the latest version only. Backports require
  explicit approval.
- Don't use `git commit --no-verify` to bypass pre-commit.
- Don't introduce sync DB calls.
- Don't run a linter's job. Ruff owns style/formatting.
```

**WHAT** it is, **HOW** to work in it, **DON'T**s that are load-bearing. No style rules. About 20 lines of prose.


<!-- end_slide -->

## Progressive disclosure via `<important if>`

**The trick that keeps CLAUDE.md small: load depth on demand, not on every prompt.**

The rest of the file is **conditional**:

```markdown
<important if="you are writing async code, working with DB
               sessions, or using asyncio.gather">
## Async
Never share an AsyncSession across asyncio.gather() tasks.
Read `docs/ASYNC_CONVENTIONS.md` for patterns.
</important>
```

<!-- pause -->

Deep material lives in `docs/`, loaded **only when the trigger matches**:

```
CLAUDE.md              # ~70 lines, always loaded
docs/
├── CODE_CONVENTIONS.md       # for new routes/services
├── API_CONVENTIONS.md        # for endpoint work
├── ASYNC_CONVENTIONS.md      # for asyncio/DB
├── TEST_CONVENTIONS.md       # for tests
└── GIT_CONVENTIONS.md        # for commits/PRs
```

A session writing tests doesn't pay for the async doc. And vice versa.


<!-- end_slide -->

## Hooks, in one sentence

> Shell commands the harness runs at lifecycle events. Not the model. Deterministic.

<!-- pause -->

**Every hook in a mature setup has a war story** (curated from 700+ autonomous hours):

| Hook | Scar tissue |
|---|---|
| `destructive-guard` | `rm -rf` wiped a user dir |
| `branch-guard` | Force-push to main destroyed a day of work |
| `error-gate` | Claude pushed to prod with errors still unresolved |
| `secret-guard` | `git add .` staged a `.env` |
| `syntax-check` | Broken JSON discovered 10+ steps later |
| `assertion-guard` | Claude confidently "fixed" a test by deleting the assertion |

> Don't write hooks speculatively. **Write them from postmortems.**


<!-- end_slide -->

## Two safety hooks I run on day one

**Block destructive shell commands** (`PreToolUse:Bash`):

```bash
# hook receives {tool_input: {command: ...}} as JSON on stdin
jq -r '.tool_input.command' | grep -qE \
  'rm -rf /|DROP TABLE|git push.*--force.*main|git reset --hard' \
  && { echo 'BLOCKED: destructive op' >&2; exit 2; } || exit 0
```

<!-- pause -->

**Scan for secrets** before they hit disk (`PreToolUse:Edit|Write`):

```bash
PATTERNS=(
  'AKIA[0-9A-Z]{16}'          # AWS access key
  'ghp_[a-zA-Z0-9]{36}'       # GitHub PAT
  'sk_live_[a-zA-Z0-9]{24,}'  # Stripe
  'mongodb(\+srv)?://[^ ]+'   # Mongo URI
)
# grep + exit 2 if any match
```

Both use the same trick: `exit 2` stops the tool, and whatever you print to stderr gets handed back to Claude as a message. No dialog. Just *no*.

![image:width:30%](gifs/hadoken.gif)

*Sources: [Hooks Guide](https://code.claude.com/docs/en/hooks-guide); [aitmpl.com on secret scanning](https://www.aitmpl.com/blog/security-hooks-secrets/)*


<!-- end_slide -->

## The hook I never turn off (but probably should)

A `Notification` hook that plays a rock song matched to Claude's state:

```bash
#!/bin/bash
# ~/.claude/hooks/dj.sh
MSG=$(jq -r '.message // empty')
MUSIC="$HOME/Music/claude-dj"

case "$MSG" in
  *permission*|*approval*) afplay "$MUSIC/should-i-stay.m4a" ;;   # The Clash
  *error*|*failed*)        afplay "$MUSIC/highway-to-hell.m4a" ;; # AC/DC
  *complete*|*done*)       afplay "$MUSIC/champions.m4a" ;;       # Queen
  *)                       afplay "$MUSIC/default-ding.m4a" ;;
esac &
```

Claude stalls → your laptop plays *"Should I Stay or Should I Go"*. You'll never miss an idle session again.

> Also, your coworkers will hate you.

![image:width:30%](gifs/headbang.gif)


<!-- end_slide -->

## Workflow hooks: force the habits you keep skipping

- **End-of-turn quality gate.** A `Stop` hook that runs `pytest` and blocks if anything fails. Claude can't declare victory over a red test suite. See [the claudefast guide](https://claudefa.st/blog/tools/hooks/stop-hook-task-enforcement).
- **TDD enforcement.** A `tdd-guard` hook blocks implementation code when there's no failing test. If you've ever watched Claude write the implementation before the test, this is the fix.
- **Break infinite loops.** A `PreToolUse:Bash` hook that tracks recent commands and blocks when the same one fires 5 times in 10 calls.

> These are harness-level habits. You don't have to *remember* to run them.


<!-- end_slide -->

## Workflow: transparent token-saving proxy

`PreToolUse:Bash` rewrites every shell command through a token-optimizing proxy (`rtk`):

```json
{
  "hooks": {
    "PreToolUse": [{
      "matcher": "Bash",
      "hooks": [{
        "type": "command",
        "command": "~/.claude/hooks/rtk-rewrite.sh"
      }]
    }]
  }
}
```

Claude sees compact summaries instead of raw output. **Zero prompting overhead. Zero behavior change.**

<!-- pause -->

**The payoff (`rtk gain` across 608 commands):**

```
Total commands:    608
Tokens saved:      845.8K (79.5%)
Efficiency meter: ███████████████████░░░░░ 79.5%

Top wins by tokens saved:
  rtk ps -ax ...     179.7K   (98.6% per call)
  rtk curl ...       101.3K   (97.1% per call)
  rtk ps -ef ...      76.7K   (98.3% per call)
  rtk read            32.8K   (12.5% avg, 57 calls)

Even the small ones add up:
  rtk grep              ~50% per call
  rtk ls -la            ~75% per call
```

> **79% fewer tokens** in aggregate across 608 shell calls. **846K saved.** For free.

Your ratio will depend on command mix: a `ps -ax`-heavy session saves more than one dominated by `git status`. Either way, a rewriter is one of the best hooks you can add. Costs nothing to run.

*Tool: [rtk (Rust Token Killer)](https://github.com/rtk-ai/rtk)*


<!-- end_slide -->

## Skills live in SKILL.md files

Every skill is a folder with a `SKILL.md`:

```markdown
---
name: review-api-contract
description: Review an OpenAPI diff for breaking changes. Use when the user changes
  files under openapi-specs/ or asks about API compatibility.
allowed-tools: Read, Grep, Bash(git diff:*)
---

# Review API contract

1. Compare `openapi-specs/**` against `main` using `git diff`.
2. Classify each change as additive, breaking, or ambiguous.
3. For breaking changes, check controller clients for impact.
4. Output a markdown table with the verdict.
```

Claude **auto-discovers** the skill via its description. You stop pasting the same prompt.

<!-- pause -->

> **Jan 2026 update:** commands and skills merged. Old `.claude/commands/*.md` still works. New work goes in `.claude/skills/*/SKILL.md` for frontmatter, `allowed-tools`, and auto-invocation.

*Sources: [code.claude.com/docs/en/skills](https://code.claude.com/docs/en/skills); [Anthropic changelog on skills/commands merge](https://github.com/anthropics/claude-code/issues/17578)*


<!-- end_slide -->

## Subagents keep your context clean

```markdown
---
name: codebase-locator
description: Finds files/dirs for a feature. Use for open-ended "where is X" questions.
tools: Glob, Grep, LS
---

You are a file-location specialist. You do not read file contents.
Return a markdown report of paths grouped by purpose.
```

A subagent searches 50 files, returns 10 lines, and forgets everything. Three in parallel beat one searching three times.

> **Skills vs subagents:** skills are procedures Claude follows in *your* context. Subagents are skills that get their *own* context window and return a result.

<!-- pause -->

The real win is **context control**. Above ~40% utilization, models start **hallucinating and forgetting the task**. A subagent burns its own context on the search so your main session stays clean. Tactical tools when yours fills up: `/compact` summarizes and continues; `/clear` hard-resets; start new sessions for unrelated work.

*Sources: [Claude Code docs](https://code.claude.com/docs/en/sub-agents); [HumanLayer: Advanced Context Engineering](https://github.com/humanlayer/advanced-context-engineering-for-coding-agents)*


<!-- end_slide -->

## Plan mode

**Plan mode** (`Shift+Tab` to toggle): Claude researches and writes a plan. Read-only: it cannot edit, run tests, or touch the filesystem until you approve.

<!-- pause -->

Doesn't matter if the plan came from plan mode, a subagent, or a Skill like `/create_plan`. **The one rule:**

> **Every non-trivial change goes through a plan you actually read before any code is written.**

<!-- pause -->

- **10 minutes on a 200-line plan beats 2 hours on 2,000 lines of code.** Bad lines cascade downstream; catching them here is 10× cheaper than in the diff.
- **You're reviewing intent, not syntax.** *What and why*, not *how each line reads*.


<!-- end_slide -->

## The loop: Research → Plan → Execute → Validate

```
  ┌──────────────┐   ┌────────────┐   ┌─────────────┐   ┌──────────────┐
  │  RESEARCH    │ → │   PLAN     │ → │  EXECUTE    │ → │   VALIDATE   │
  │              │   │            │   │             │   │              │
  │ map the code │   │ write the  │   │ implement   │   │ review the   │
  │ facts only   │   │ steps down │   │ from plan   │   │ diff, iterate│
  │ no opinions  │   │ no edits   │   │ edits here  │   │ PR comments  │
  └──────────────┘   └────────────┘   └─────────────┘   └──────────────┘
        ↓                  ↓                 ↓                  ↓
   research/*.md       plans/*.md       commits + PR       reviews/*.md
```

Each step produces a **durable artifact**. The filesystem is the memory.

<!-- pause -->

### The loop in practice

Shipped last week: `feat: add structured logging foundation (#128)`. Every `/command` below is a Skill I defined, same `SKILL.md` pattern from two slides ago, nothing built-in.

<!-- column_layout: [1, 1] -->

<!-- column: 0 -->

**Step 1: `/research_codebase`**
→ `research/2026-04-13-current-logging-setup.md`

**Step 2: `/create_plan`** (reads the research)
→ `plans/2026-04-13-system-wide-logging.md`

<!-- column: 1 -->

**Step 3: `/implement_plan`** (reads the plan)
→ commits on branch, opens PR #128.

**Step 4: `/validate_plan` + PR review**
→ `reviews/2026-04-14-add-logging-foundation.md`

<!-- reset_layout -->

> Total human keystrokes: four slash commands. Total human judgement: all of it.

![image:width:30%](gifs/jordan-shrug.gif)

<!-- end_slide -->

## `thoughts/` is where state lives

Real structure from this repo:

```
thoughts/
├── shared/           → ~/thoughts/repos/device-config-service/shared
│   ├── research/     # "how does X currently work?"
│   ├── plans/        # "how do we change it?"
│   └── reviews/      # "what was wrong with the PR?"
├── munammubashir/    # personal notes, same repo
├── global/           # cross-repo notes
└── searchable/       # hard links for grep-ability
```

Not committed. Symlinked to a separate repo that syncs across machines. Every session can read every past plan, research doc, and review.

**Context is ephemeral. `thoughts/` is durable.**

<!-- pause -->

**Two shell shortcuts that make the archive usable:**

- **`th <query>`**: fzf over filenames, preview with `glow`. *"Find the plan."*
- **`ths <query>`**: ripgrep full-text search with line-level preview. *"Every mention of X, ever."*

Without these, the archive rots. With them, old plans become the first place I look.

*Tool: `humanlayer thoughts sync` · pattern from [humanlayer/humanlayer](https://github.com/humanlayer/humanlayer)*

<!-- end_slide -->

## `/insights`: let Claude analyze how you use Claude

Run it. Claude reads your recent sessions, scores them with Haiku, and writes an HTML report to `~/.claude/usage-data/report.html`. All local. All private.

<!-- pause -->

**Here's what mine said last week** (2,615 messages, 142 sessions, 397 commits, 6 weeks):

> **What's working:** a disciplined research → plan → implement workflow. Multi-file migrations with hundreds of tests staying green.

> **What's hindering:** scope misreads (endpoints when I asked for a service). **38 "wrong approach" catches.** Pre-commit failures, gitleaks false positives, stash conflicts.

![image:width:30%](gifs/cooper-crying.gif)

> **Quick wins it suggested:** auto-run pre-commit *before* Claude commits. Make a `/v1-v2-versioning` skill for the recurring scope drift.

<!-- pause -->

It's a mirror for how you actually use Claude. Run it monthly. Feed the findings back into your harness.

<!-- end_slide -->

## Output styles

`~/.claude/output-styles/*.md` overrides Claude's default response style. Switch via `/config` → Output style (or set `"outputStyle": "<name>"` in `settings.json`).

<!-- column_layout: [1, 1] -->

<!-- column: 0 -->

**The useful one I actually use:**

```markdown
---
name: terse-reviewer
description: Strips pleasantries
  and prose. Bullet points only.
---

Respond in bullet points. No
preamble, no recap, no "great
question." Lead with the verdict;
follow with at most three reasons.
Code blocks unchanged.
```

Pairs well with code review and
PR-comment loops.

<!-- column: 1 -->

**The fun one I keep around:**

```markdown
---
name: yoda
description: Speaks like Yoda, Claude does.
---

Like Yoda from Star Wars, you speak.
Invert the sentence order, you must.
"Ready to commit, the code is."
"Failing, your tests are." Wise,
terse, and slightly amused you sound.
Break character for code blocks, you
do not.
```

> Useful, this is not. Fun, it is.

<!-- reset_layout -->

![image:width:30%](gifs/yoda.gif)

<!-- end_slide -->

## If you do nothing else, do these four

1. **Trim your CLAUDE.md.** Kill the linter rules, kill the PR links. Keep it hand-written and short.
2. **Write hooks from postmortems, not from blog posts.** Whatever broke last quarter is your first hook.
3. **Catch it upstream, not in review.** A type or a lint rule beats a human flagging it every PR. Spend your attention where it pays.
4. **Let the data tell you what's broken.** Run `/insights`. Promote the patterns you see.

<!-- end_slide -->

## What I got wrong

- I measured my **CLAUDE.md by line count.** Wrong metric. Every line was tax I paid on every prompt.
- I treated **skepticism as a stable position.** It's not. The tools keep moving; my defaults had to too.
- I optimized for **writing great prompts.** Wrong skill. The skill is **back pressure** on the agent's output.
- I treated **the model as the product.** It's not. The **harness** is. The model just powers it.

*I will still make you rewrite your CLAUDE.md. Not sorry.*

![image:width:30%](gifs/no-god-please.gif)


<!-- end_slide -->

## What I'm chewing on right now

*Live experiments. Grab me after if any of these overlap with yours.*

- **Pi** (coding agent): build the harness any way you want. Lets me prototype orchestration patterns Claude Code isn't opinionated about.
- **Obsidian** to complement my `thoughts/` and ripgrep search setup.
- **Karpathy's LLM Wiki.** A personal knowledge base an LLM can query over.
- **The Ralph method.** Looping an agent until done, no human in the loop. Either the future, a cost-center disaster, or both.

<!-- end_slide -->

## Sources

- [presenterm](https://github.com/mfontanini/presenterm), the tool this deck uses
- [Claude Code Best Practices](https://code.claude.com/docs/en/best-practices)
- [HumanLayer: Writing a good CLAUDE.md](https://www.humanlayer.dev/blog/writing-a-good-claude-md)
- [HumanLayer: Skill issue, harness engineering for coding agents](https://www.humanlayer.dev/blog/skill-issue-harness-engineering-for-coding-agents)
- [ETH Zurich: Evaluating AGENTS.md (arXiv 2602.11988)](https://arxiv.org/html/2602.11988)
- [Arize: CLAUDE.md best practices](https://arize.com/blog/claude-md-best-practices-learned-from-optimizing-claude-code-with-prompt-learning/)
- **Hooks:** [Official guide](https://code.claude.com/docs/en/hooks-guide) · [Anthropic blog](https://claude.com/blog/how-to-configure-hooks)
- **Hook repos to steal from:** [yurukusa/claude-code-hooks](https://github.com/yurukusa/claude-code-hooks) · [disler/hooks-mastery](https://github.com/disler/claude-code-hooks-mastery) · [disler/multi-agent-observability](https://github.com/disler/claude-code-hooks-multi-agent-observability) · [diet103/infrastructure-showcase](https://github.com/diet103/claude-code-infrastructure-showcase)
- **Workflow hooks:** [Stop-hook task enforcement](https://claudefa.st/blog/tools/hooks/stop-hook-task-enforcement) · [alexop.dev on forcing TDD](https://alexop.dev/posts/custom-tdd-workflow-claude-code-vue/) · [nizos/tdd-guard](https://github.com/nizos/tdd-guard) · [GitButler hooks](https://docs.gitbutler.com/features/ai-integration/claude-code-hooks)
- **Security hooks:** [aitmpl.com on secret scanning](https://www.aitmpl.com/blog/security-hooks-secrets/) · [mintmcp/agent-security](https://github.com/mintmcp/agent-security)
- [Skills](https://code.claude.com/docs/en/skills) · [Subagents](https://code.claude.com/docs/en/sub-agents) · [HumanLayer: Advanced Context Engineering](https://github.com/humanlayer/advanced-context-engineering-for-coding-agents)
- [/insights deep dive (zolkos)](https://www.zolkos.com/2026/02/03/deep-dive-how-claude-codes-insights-command-works.html) · [Nate Meyvis on /insights](https://www.natemeyvis.com/claude-codes-insights/)
- [awesome-claude-code](https://github.com/hesreallyhim/awesome-claude-code)
- [Understanding Claude Code's Full Stack (alexop.dev)](https://alexop.dev/posts/understanding-claude-code-full-stack/)
- **Back pressure & harness engineering**: [ghuntley.com/pressure](https://ghuntley.com/pressure/) · [Fowler: Harness engineering](https://martinfowler.com/articles/harness-engineering.html) · [SSW: back pressure for agents](https://www.ssw.com.au/rules/utilize-back-pressure-for-agents)

<!-- end_slide -->

<!-- jump_to_middle -->

# Questions?

Find me after. Especially if you disagree. Even better if you have a hook I haven't seen.
