# career-compass

[中文](README.md) | **English**

**Just for fun.** A personal, experimental career-planning judgment framework. Not professional advice, and no guarantee that its conclusions are correct.

---

## What it produces, in 30 seconds

**The user says:**

> CS freshman, non-211 undergrad, no recommendation-for-grad-school (保研) quota, wants to enter manufacturing. First principle: wide optionality. Second principle: AI can only be a tool, never the decision-maker.

**What it does first — it does not answer. It asks for four missing facts:**

| Missing | Why it must be asked first |
|---|---|
| Full school name (not "non-211") | "Non-211" ranges from a strong provincial school to a brand-new third-tier college — recommendation quotas, recruiting pipelines, and interview treatment all differ |
| Does the school have a 保研 quota | Only 366 schools nationwide do. Without one, every "get recommended" plan is fiction |
| Hours per week actually available | "Four full years" does not answer "hours per week" |
| Does the lab advisor have real hardware | Decides whether action #1 is "take over a module" or "switch labs" |

**Then it outputs:**

> **Don't bet on the algorithm track. Build the electrical foundation.**
>
> Industrial-robot supply chain gross margins: core components 33–37%, complete machines 20–29%, system integration 11–12%.
> Job distribution runs the other way: application engineers 30%, system integration 20% — **half the roles sit in the lowest-margin segment.**
> What you want (wide options + AI cannot touch it) lives on field commissioning and process judgment, not on the algorithm side.
>
> **90-day action #1**: talk to your advisor once. **Hand over** the "biomimetic control" idea,
> and ask one question: "Can I take over some real-hardware module, even the smallest one?"
>
> **When to stop**: joined none of three teams + no module from the advisor → switch labs.
> Because a year in that lab with neither work nor a team makes you a **bystander**.

**Full worked example** (user's own words, every reason, confidence labels, and what a bad output looks like):
[examples/01-cs-freshman-to-manufacturing.md](examples/01-cs-freshman-to-manufacturing.md)

---
## What it solves

When a user says "I want to change careers," "is this industry still viable," or "where should I go," most tools either offer a comforting "the future is bright" or simply say "it depends."

This skill takes a third path: **lay out the evidence, the boundaries, and the cost of being wrong — and let the user decide.**

It does not predict industry trends. It does not output "this field will be up 23% by 2030." What it answers is: **which gate do you need to pass, is that gate still open, how many steps short are you, and what do you have left if it closes.**

## What it does not do

- **No precise-number forecasts** ("23% growth by 2030," "salary will reach X")
- **No decision made for you** (money vs. leisure is your call)
- **No guarantee of correctness** — it exposes the reasoning chain so that wrong links become visible
- **No built-in industry conclusions** — only the judgment method itself, which does not expire when models change

## Core structure: the double gate

User input
  - Gate 1: Industry and role (is the door still there?)
     - Proceduralization (is this task a process or a judgment?)
     - AI substitution (anything deliverable offline gets eaten)
     - Role consolidation (merged, or just carved away?)
     - Life-cycle stage (expanding, mature, or contracting?)
  - Gate 2: The person (can you pass this door?)
     - Entry requirements (degree, license, portfolio)
     - Leverage (what can you borrow?)
     - Capital (how long can you last, can you go full-time?)
     - Drive and emotional cost
     - Geography and family constraints
  - Result sheet: one-line answer + three reasons + three 90-day actions + stop signals + unverified list

## Diagrams

Two Mermaid diagrams are included:

- **Double-gate structure** [diagrams/01-double-gate-structure.md](diagrams/01-double-gate-structure.md) — the full judgment flow from user input to result sheet, including the five-dimension inference sub-flow
- **Multi-agent collaboration flow** [diagrams/02-multi-agent-flow.md](diagrams/02-multi-agent-flow.md) — five divergence entry points, cross-comparison, three critique rounds, and synthesis

## Why multi-agent

A single agent gives one angle. Five agents given five fixed, non-overlapping entry points produce more distinct insights, and three critique rounds catch mistakes the producer cannot see.

**Empirical result from testing:** 5 divergence agents produced **0 error catches**; 3 critique rounds produced **10 catches, 2 of which changed the final tier.**

So if you must cut cost: **cut divergence first, never cut critique.**

## Directory structure

```
career-compass/
├── SKILL.md              Main rules: 24 principles, questioning style, result-sheet format
├── README.md             Chinese README
├── README.en.md          This file
├── LICENSE               MIT
├── diagrams/             Two Mermaid diagrams
├── examples/             Worked example (anonymized, CN + EN)
└── references/
    ├── criteria.md       19 judgment criteria (single source of truth)
    ├── data-sources.md   Five-dimension framework + data discipline + sample tiers
    ├── verdict-axis.md   Q0 adjudication (proceduralization / accountability / hybrid)
    ├── i3-protocol.md    I3 AI-substitution five-question protocol
    ├── maintainer.md     Maintenance rules + 27 rounds of validation records
    ├── taxonomy.md       Role taxonomy (secondary class + role group)
    ├── trend.md          Trend inference: sourcing, four shapes, three-part form
    ├── cross-industry.md Cross-industry capability conversion
    ├── anti-patterns.md  Common misjudgments
    ├── asset-ledger.md   Asset ledger (A/B/C classes)
    ├── experiment-card.md Single-experiment record card
    └── audit.js          Automated audit script (12 check groups)
```

## Installation

**This is a standard skill directory. Drop it into your skills path.**

```
# Windows
xcopy /E /I career-compass %USERPROFILE%\.dsh\skills\career-compass

# macOS / Linux
cp -r career-compass ~/.dsh/skills/
```

After that it appears in the skill list of a new session. **No restart needed, but the current session may not see it — open a new one.**

## Usage

**Trigger conditions (any one is enough):**

- The user wants to write or review a career plan
- The user wants to know whether a direction is worth investing in
- The user wants to assess career-change feasibility and entry requirements
- The user asks "is this industry still viable"
- The user wants to diagnose "why am I going in circles"

**Do not trigger:**

- Resume writing (use resume-builder)
- Pure technical Q&A
- Pure emotional venting (the user needs empathy, not judgment)

## Validation status

21 criteria, all tested against real cases:

| Level | Count |
|---|---|
| Thoroughly validated (multiple rounds + re-runs) | 10 |
| Validated + re-verified after fix | 11 |
| Never validated | 0 |

Structural audit: `node references/audit.js` → 12 check groups, currently **0 issues**.

## Known limitations

**Read this before you decide to use it.**

1. **Validation has been a "test → fix → retest" loop.** A complete end-to-end delivery was run only once (a synthesis test that surfaced 7 information-loss issues, since fixed).
2. **Some result sheets are older versions** — the nurse, product-manager, and new-graduate examples still use early formats and may contain since-corrected errors.
3. **"Looks professional but unfitted" items may remain.** Percentage thresholds have been removed, but semantic-level pseudo-precision cannot be detected by script.
4. **The multi-agent protocol was derived empirically but tested on only 2 cases.** Coverage is limited.
5. **Monthly, industry-level trend data and precise geographic distribution are not available.** See *Community contributions* below.

## Community contributions

This project has a hard data boundary that no amount of code can solve. **Help is genuinely needed here.**

### 1. Monthly / high-frequency industry trend data

**What is missing:** consecutive monthly job-posting counts per role group. Job platforms do not publish historical snapshots, and no service provides the series. Currently the framework can only use two data points (year-over-year) plus industry reports.

**What would help:**
- A recorded monthly series of posting counts for a specific role group (with the platform, query string, and date recorded)
- Historical JD snapshots (same role, at least 12 months apart)
- Any archival source that preserves job-posting counts over time

**How to submit:** open an issue titled `[data] role-group + city + time range`, or PR a CSV/Markdown file under `references/data/`.

### 2. Geographic and industry distribution data

**What is missing:** precise distribution of a role group across cities and sub-industries. Industry reports give top-10 rankings but rarely the full distribution, and never at the role-group granularity this framework needs.

**What would help:**
- Posting counts per city for a specific role group (top 20 cities minimum)
- Sub-industry breakdown (which segments actually hire this role)
- Regional salary bands with sample sizes

### 3. Judgment corrections

**What is missing:** every criterion in `criteria.md` was derived from a limited number of real cases. Tiers that look correct may fail on cases outside the test set.

**What would help:**
- A case where a criterion produces an absurd result — include the input, the expected tier, and the reasoning
- A documented fork between two independent executors on the same case
- A criterion that is always `unverified` because its evidence is unobtainable

**Format:** issues tagged `[case]` with a filled-in `references/experiment-card.md`.

### 4. Rule and flow changes

**What is missing:** the questioning flow, tier definitions, and synthesis rules were all built iteratively and may still contain ambiguities.

**What would help:**
- A rule that contradicts another rule
- A tier boundary that two people read differently
- A synthesis step that loses information

**Before you submit:** run `node references/audit.js` and confirm it passes. If your change breaks it, say so in the PR.

### 5. Agent-friendly maintenance docs

`references/maintainer.md` is written for agents, not humans. It contains:

- Full records of 27 validation rounds (what was tested, what forked, what was fixed)
- Six-item post-change checklist
- Backup discipline (why you must not sync before verifying)
- The audit script's 12 check groups and what each one catches

If you are an agent asked to maintain this repo, **read maintainer.md first.** It tells you which mistakes were already made so you do not repeat them.

### What does NOT need contribution

- **Industry conclusions** — this framework deliberately contains none
- **Prompt tweaks to make the tone friendlier** — tone rules are deliberate (see `SKILL.md` 第一守则·五)
- **More criteria** — 21 is already at the edge of what can be validated. Adding criteria without cases makes it worse, not better.

## License

MIT. See LICENSE.

## Acknowledgement

**Just for fun.**

Every revision in this repo came from a real conversation where the user said "this is wrong" or "this sentence is off." Each of those corrections became a patch in `maintainer.md`.

It is not a product. It bears no liability. It is not professional advice. **Before making a major decision with it, go verify the items on its own unverified list.**