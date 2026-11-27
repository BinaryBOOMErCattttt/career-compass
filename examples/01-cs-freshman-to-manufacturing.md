# Worked example: from user input to result sheet

[中文版](01-cs-freshman-to-manufacturing.zh.md) | [Back to README (English)](../README.en.md)

> This is a real case, anonymized. Names, cities, and dollar amounts are unchanged in structure but may be blurred in details.
> The point is to show **the shape of the output**, not to give you advice about this hypothetical person.

---

## 1. What the user said (verbatim, trimmed)

```
1. I'm a student, computer science, freshman. My school is a non-211/non-985
   (双非) undergraduate institution and has NO recommendation-for-graduate-school
   (保研) quota.
2. I want a relatively stable job. I think in China the only stable jobs are
   in engineering. I'm a CS student, software dev roles are dying, and I want to
   go into manufacturing — either using what I learn in undergrad, or crossing
   into a related major to qualify.
3. What I have: C++, Python; four full years; I've started a project in the lab on
   a novel robot motion-control combination (theory only — no working build, no paper);
   a supportive family; a house, a car, patient parents, and a willingness to endure hardship.
4. AI changes fast but can't yet intervene in the physical world; business travel is
   brutal, but it is also a moat; intelligence is the main theme of the era, so I
   believe starting from CS is better; a master's may give me a better outcome, so
   I'm working undergrad toward the master's, and the master's toward the job.

Two principles I hold:
  - First principle: wide optionality (选择面广)
  - Second principle: the foundation must be solid enough that AI cannot optimize
    me away; AI here can only be a tool, not a decision-maker
```

**What the skill does NOT do at this point:** give an answer. It first asks what is missing.

### Missing information it asks for

| Missing | Why it matters |
|---|---|
| Which exact school (full name, not "双非") | "双非" covers everything from a strong provincial school to a brand-new third-tier college — the recommendation quotas, recruiting pipelines, and interview treatment all differ |
| Does the school have a 保研 quota? | Only 366 schools nationwide do. Without one, every "get recommended" plan is fiction |
| How many hours per week can you actually give? | "Four full years" does not answer "hours per week" |
| Does your lab advisor have real hardware? | Decides whether action #1 is "take over a module" or "switch labs" |

---

## 2. What it produced

```
─────────────────────────────────
You asked: CS freshman, non-211, no 保研 quota, want to enter manufacturing —
            where should an undergrad put the effort?
─────────────────────────────────
```

### One-line answer

**Don't bet on the algorithm track. Build the electrical foundation.**

### Why — three reasons

**1. Your two principles point away from "robot algorithm."**

You said principle #1 is wide optionality and #2 is "AI can only be a tool." The gross-margin distribution of the industrial-robot supply chain is: **core components 33–37%, complete machines 20–29%, system integration 11–12%** (multiple 2025 annual reports, **industry standard**). Job distribution runs the other way: **application engineers 30%, system integration 20%** — half the roles sit in the lowest-margin segment.

The algorithm track is upstream, has the highest ceiling, but is open only to a few dozen head-unit makers and big tech. And "pure software output, offline-verifiable" is exactly what AI is best at — **the thing you want (AI cannot be the decision-maker) is weakest precisely on the algorithm track.**

What you want (wide option set + AI cannot touch it) lives on **field commissioning + solution design + process judgment**, not on the algorithm side.
(*My inference: derived from margin distribution + role share.*)

**2. Non-211 + no 保研 quota means you get one exam, and the timeline is tighter than you think.**

You said "four full years." But the graduate entrance exam is in the **fall of senior year — 3 years in practice.** With no 保研 quota, the GPA route is closed; you can only compete on the written exam.

Your worry about the threshold is real: a 2026 spring-recruiting report put it bluntly — *"non-211 undergrad resumes are often filtered out at the AI screening stage"* (media report, sample bias). The same report gives the other side: some emerging-track roles have competition ratios below 5:1, and **multiple employers explicitly list "RoboMaster experience preferred"** (multiple job pages, **industry standard**).

For you, competitions are a **credential-equalizer**, not a bonus.

There is also a counterintuitive fact about choosing a target school: **higher-ranked schools are not necessarily more biased against non-211 applicants.** BIT is repeatedly described as "fair interview, first-choice priority, no score suppression, better odds for non-211"; HIT as "non-211 admissions are extremely rare"; NWPU as "harsh interviews" (multiple analyses, **single-source opinions, not distribution**). So in the non-211 scenario, "aim high" is sometimes more rational than "play safe and aim mid."

**3. Your lab's "biomimetic control" work is currently being used wrong.**

You did theory validation — **no working build, no paper, no real hardware.** Doing this as a freshman, the value is not the result; it is that you are already thinking about the problem. **But right now it contributes nothing to your resume.**

The industry has a ready judgment about CS people entering manufacturing: the advantage is not competing on model training, it is *"understanding motors, control, and robot hardware, while being able to use AI tools to solve on-site problems"*; what you need to add is *"kinematics, sensors, control, engineering deployment"* (practitioner analysis, **single-source opinion**).

Whether you can cover those four depends on how many hours per week you can give — **which you have not told me** (see the last section).

### Next 90 days — three actions

☐ **Before 2026-12-20**: talk to your advisor once. **Hand over** the "biomimetic control" idea, and ask one question: "Can I take over some real-hardware module in the lab, even the smallest one?" Two hours per week. The goal is not to convince him — it is **to get the name of one concrete module.**
　Confidence: **industry standard** — newcomers get into labs by taking over a concrete task, not by expressing enthusiasm. Whether your advisor will say yes, I don't know.

☐ **Before 2027-01-15**: look up three numbers. (a) In the last 3 years of admission lists for the control or EE program at your target 211 (BIT / NUAA / HEU / HFUT), **what share of admitted students came from non-211 undergrads** — the lists are public, you can literally count them; (b) where the last 3 years of your school's grad-school admits actually went; (c) ask one working electrical or integration engineer: "how many days a year do you travel?" Total 10 hours, ¥0.
　Confidence: **industry standard** — admission lists beat any forum post.

☐ **Before 2027-02-20**: lock in one competition and join a team. RoboMaster first, electronics design contest second. **Contact 3 teams, join 1**, then 10 hours per week.
　Confidence: **single case** (multiple employers list "competition experience preferred"); "you can get on a team" is **my inference**, and depends on whether your school has one.

**Do the first one first.** What you need now is not "figure out the direction" — it is **to get your hands dirty**. With no 保研 quota, whether you have options in three years depends on whether you leave behind anything **someone else can verify**.

### When to stop

**End of February 2027**: if you joined none of the three teams and your advisor gave you no real-hardware module — that is not "wait a bit longer," that is **switch labs**. The reasoning is direct: you spent a year in that lab, and if you neither got work nor got onto a team, you are a **bystander** there. A bystander who stays three years still has an empty resume.

**Second signal, no fixed date**: if your school's program has produced **zero** grad-school admits in the last three years, the environment itself does not produce outcomes. What you need to reconsider is the target-school tier or the prep method — not "try harder."

### Not yet verified

**1. How many hours per week you actually have.** You said "four full years," but that does not answer "hours per week" — and that decides whether all three actions can run at once. **If you only have 5 hours, cut action #3 and keep the first two.**

**2. Whether your lab advisor has real hardware.** This decides whether action #1 is "take over a module" or "switch labs." One question tonight will tell you.

**3. The non-211 share in your target school's last 3 years of admission lists.** Download them from the graduate school's "admissions" page and count. **If a school has been below 5% for three straight years, cross it off** — not because you can't get in, but because the odds don't justify it.

### Closing line

You were thinking about biomimetic control as a freshman; most of your cohort won't ask "what should I do" until junior year. With no 保研 quota and only one exam to decide everything, that head start is the only thing you have more of than students from famous schools — **it is not talent; it is a chip you can trade for time. Don't waste it on "let me think a bit more."**

---

## 3. What to notice in this example

| What it did | Why it matters |
|---|---|
| **Refused to answer before asking** | Four key facts were missing; answering without them would have been guessing |
| **Challenged the user's own premises** | "Four full years" → actually 3, because the exam is in senior fall |
| **Named the specific conflict** | His two principles point away from the track he was aiming at |
| **Every reason carries his own facts** | Not generic advice — each claim ties back to something he said |
| **Every recommendation carries a confidence label** | "Industry standard" vs "single case" vs "my inference" — the reader can tell how much to trust each line |
| **Stop conditions are observable** | "Joined no teams + no module" is countable; "if it doesn't work out" is not |
| **Unverified items are specific and actionable** | "Does the school have a 保研 quota" can be answered in one search |
| **The closing line gives something back** | It does not repeat the reasons; it reframes something he already has as an asset |

## 4. What a bad output would have looked like

| Bad output | Why it fails |
|---|---|
| "Manufacturing is a good direction, you should prepare early" | No gate checked, no cost named, no stop condition |
| "You should learn PLC first, then kinematics" | Assumes the direction is right without checking whether the door is open |
| "AI won't replace on-site engineers, so you're safe" | Ignores that "safe" depends on which role group, which city, and which tier |
| "Just work hard and you'll be fine" | Not a judgment; a wish |