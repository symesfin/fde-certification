# Session 20 — The final readout

No notebook. The deliverable this week is a document and a conversation, so
this session is a template and a critique.

**Ten weeks ago you asked someone where an app like yours would run. This is
what you send them.**

---

## Who this goes to

Everyone in `use_case/stakeholders.md`. You have been adding to that file since
Week 1 Step 10, and this report is what it was for.

They are not one audience:

| Reader | Wants | Will read |
| --- | --- | --- |
| **The person with the problem** | Did this help me? | The first page |
| **Your manager** | Was this worth ten weeks? | The first page and the cost table |
| **The platform team** | What are you about to ask us for? | The infrastructure section |
| **Security / risk** | What did you do about the obvious risks? | The guardrails and data sections |
| **An exec** | Should we do more of this? | The first paragraph, possibly the first sentence |

Make the first page work on its own. Most people will not read past it.

---

## The structure

### 1. The headline — three sentences

The problem, what you built, and the number. In that order, with no
architecture.

> Our support engineers spend 25+ hours a week assembling incident context by
> hand from four internal systems. We built a tool that produces a one-page
> brief from those systems in under ten seconds. On 60 back-tested incidents it
> matched an engineer-written brief 84% of the time.

An exec can act on those three sentences. If you can't write yours, go back to
your charter and start from the problem it names.

### 2. What it does — one page, with a picture

One screenshot or one worked example. Real input, real output.

Skip the architecture diagram. Box-and-arrow diagrams pull the questions
toward the boxes and away from the outcome.

### 3. The numbers

| | |
| --- | --- |
| What you measured | Your Week 4 harness |
| On what data | The denominator, and where it came from |
| Against what baseline | What it beats |
| **What it does not cover** | **The section that earns trust** |

That last row decides whether people believe the report. Compare any score
with this: *"This is 60 back-tested cases from Q2. It says nothing about volume
spikes or about systems onboarded after June."* The second one is stronger,
because it shows the reader you know where the edges are.

### 4. What it costs

Model cost per request, at your volume, per year. Add infrastructure, if you
know it from Week 9.

Then the comparison that matters: **the human cost of the work it replaces.**
That ratio is the whole business case! Week 1's
challenge had you do this on a napkin. Do it again with real numbers.

### 5. What it would take to run for real

Pull this from `use_case/ecosystem.md` and Week 9's map:

- Where it would run
- What it needs (the seven answers)
- Which checkpoints it must pass, who owns them, **how long they realistically
  take**
- What is still unknown

**Include the timeline.** Anyone deciding whether to proceed can plan around
"Six to eight weeks, mostly waiting on the architecture review".

### 6. The risks, and what you did about each

Not a generic AI-risk section. Yours:

- The vulnerability you found in Week 6, and the fix.
- What happens when it is wrong, and who catches it.
- What it must never do, and how that is enforced. That means an `if`
  statement, not a prompt.
- What you may and may not log, from Week 9.

### 7. What you recommend

Pick one of three, and say it plainly:

1. **Proceed.** Here is what I need and from whom.
2. **Proceed with a narrower scope.** Here is the part that works.
3. **Stop.** Here is what I learned and what it cost to learn it.

> **Option 3 is a legitimate recommendation, and it takes more credibility than
> the others.** "We built it, measured it, and it does not clear the bar for
> these specific reasons" is a valuable result.

### 8. Handover

If anyone else might touch this, include the repo, the eval harness and how to
run it, the decisions log, and the known gaps. `use_case/decisions.md` already
covers most of this.

---

## Scoping and pricing, briefly

Someone will ask "what would it take to do this properly?" Have an answer.

**Scope by outcome, not by feature.** "Get the brief to 95% and into the CRM"
can be scoped. "Add more features" can't.

**Three sizes, always:**

| | |
| --- | --- |
| **Smallest useful** | What one person could ship in a month |
| **The obvious version** | What you would actually recommend |
| **The everything version** | So the middle one looks sensible, and so you find out what they actually want when they react |

**Price the uncertainty, not the work.** The retrieval is predictable. The
integration with the 2003 system is not. Say which parts are which. People
accept a range far more readily than a surprise.

---

## Common failures

| | |
| --- | --- |
| **Leading with the architecture** | Nobody funds a vector database |
| **A score with no denominator** | "94% accurate" on what, out of how many? |
| **No limitations section** | Reads as either naive or evasive |
| **Only the happy path** | The one failure you show makes the successes credible |
| **No ask** | If the reader does not know what you want, nothing happens |
| **Sent to engineers only** | The people in `stakeholders.md` gave you their time. Send it |

---

## Before you send it

- [ ] The first page works alone.
- [ ] Every number has a denominator.
- [ ] The limitations section is specific to your system.
- [ ] There is a clear ask, with a named person.
- [ ] Everyone in `use_case/stakeholders.md` is on the distribution.
- [ ] **Nothing confidential.** Real internal detail is fine in *your firm's*
      copy and must never reach your public repo. Keep two versions if you need
      to.
- [ ] You thanked the people who helped. You will need them again.
