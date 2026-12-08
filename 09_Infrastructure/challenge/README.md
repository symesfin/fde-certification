# Technical Challenge 9 — Map your firm's ecosystem

> **Open [`use_case/ecosystem.md`](../../use_case/ecosystem.md).** Eight answers
> are already in it, from Week 1 Step 10. **You are finishing that file, not
> starting a new one.** Its git history from Week 1 to Week 9 shows the whole
> arc of the work.

Work the deployment-readiness checklist inside your own company. Produce a map
of the infrastructure checkpoints your app has to pass and the people who own
them.

<table>
  <tr><td width="110"><strong>Outcome</strong></td>
  <td>A map somebody at your firm would actually want, and the named contacts behind it.</td></tr>
  <tr><td><strong>Due</strong></td>
  <td>End of Week 9. This one takes calendar time, so start on day one.</td></tr>
</table>

---

## What to produce

### 1. The checklist, answered

Session 18 has thirty questions, and eight are already done. Fill in what you
can.

**"Unknown — asked X on date Y" is a valid answer. A blank is not.** A question
nobody at your firm can answer is a finding about the organisation, and often
more useful than the answer would have been.

### 2. The map

One page. For each checkpoint your app has to pass:

| | |
| --- | --- |
| **What** | The gate: image scanning, architecture review, security sign-off, network exception |
| **Who** | The role that owns it |
| **How long** | Realistic elapsed time, not the SLA on the wiki |
| **What they need** | The artifact or answer that unblocks it |

Don't leave the "how long" column blank. It is what a plan gets built from.

### 3. The contacts

Every person you spoke to goes into
[`use_case/stakeholders.md`](../../use_case/stakeholders.md), by role.

**Week 10's final report goes to these people.** Most of them come from this
week, so the log is part of the deliverable.

---

## How to get the answers

Don't email thirty questions to a distribution list.

1. **Find the one person who knows.** Usually a platform or infrastructure
   engineer. One conversation beats ten emails.
2. **Bring a draft.** Session 17's manifests plus your seven answers. *"Is this
   roughly right?"* gets answered. *"How does deployment work here?"* gets
   postponed.
3. **Ask what usually goes wrong.** It is not on the checklist, and the answer
   names problems the checklist does not.
4. **Ask who else you should talk to.** Every conversation should lead to the
   next one.

---

## Submission

- [ ] `use_case/ecosystem.md` finished: each question answered or marked
      unknown, with who you asked and when.
- [ ] The checkpoint map, including realistic elapsed times.
- [ ] `use_case/stakeholders.md` updated with everyone you spoke to.
- [ ] Session 17's manifests adapted for your app.
- [ ] The egress probe re-run **against the deployment target**, not your laptop:

      ```python
      from helpers.preflight import check_egress
      print(check_egress().verdict())
      ```

      Week 1 asked what *your machine* can reach. This asks what the thing you
      are deploying can reach, and the two answers often differ. For example, a
      container that does not trust your firm's TLS-intercepting certificate
      authority fails on `pip install` with errors that look nothing like a
      certificate problem. Append the output to `use_case/ecosystem.md` next to
      your Week 1 run.
- [ ] `use_case/deployment.md`: the seven answers, in under a page.
- [ ] **Your rollout answer**, in `use_case/decisions.md`: rolling, canary, or
      shadow, and why. If canary, say what share of traffic, which metric
      decides, and **how long it must run before that metric means anything**
      at your request volume. At low volume a canary may not gather enough
      samples in useful time, and shadowing offline may be the better option. Writing that down counts as a finding.

**Strongly recommended**

- [ ] Add authorisation to your Week 3 retrieval, with an eval proving a user
      cannot retrieve what they may not read. This is the highest-value thing in
      the week.
- [ ] A data-flow diagram with every boundary crossing marked. Each mark is a
      question for someone.

> **Never commit real hostnames, IPs, or architecture diagrams.** Describe
> patterns: *"on-prem OpenShift, internal registry, no public egress"* is useful
> to everyone and identifies nobody. If in doubt, leave it out.

---

## If you get stuck

**"Nobody will talk to me."** Ask your manager for one introduction. That is a
reasonable request. Failing that, read architecture wikis,
onboarding docs for platform teams, and internal job postings. Job postings
often describe the stack in detail because they are recruiting for it.

**"I'm not at a company with any of this."** Pick a firm you know or want to
work at and research it properly: engineering blog, conference talks, job
postings, public repos. Then name the role you *would* have asked and the
channel you would have asked in. "Someone in IT" is not an answer. "The
Platform Engineering lead in `#infra-help`" is.

**"The answer is 'you can't deploy that here'."** That is the most valuable
result of the week, so write it up in full. *Why* not? Egress, data
classification, an unapproved base image, no GPU capacity? Each has a different
way around it, and knowing which one you face is the judgement an FDE gets
paid for.

**"Everything is 'it depends'."** Push for a worked example: *"what did the last
team who deployed something like this actually do?"* People find a concrete
question much easier to answer.
