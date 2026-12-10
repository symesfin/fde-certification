# Technical Challenge 10 — The final report

> **Open [`use_case/stakeholders.md`](../../use_case/stakeholders.md).** That is
> your distribution list. It has been growing since Week 1 Step 10 for this
> moment.

Write a final report and send it to every stakeholder at your company you have
spoken or worked with during the cohort, from the first scoping conversation to
the deployment-readiness checklist.

<table>
  <tr><td width="110"><strong>Outcome</strong></td>
  <td>A report that was actually sent, to people who actually helped, with a clear ask.</td></tr>
  <tr><td><strong>Due</strong></td>
  <td>End of Week 10.</td></tr>
</table>

---

## The deliverable

**A document, sent.** Drafting it is half the job. Sending it is the challenge.

The full structure is in [Session 20](../sessions/S20_The_Final_Readout.md). The
short version:

1. **Three sentences.** The problem, what you built, the number.
2. **One page on what it does**, with a real worked example.
3. **The numbers**, including what they do not cover.
4. **The cost**, against the human cost of the work it replaces. This is the
   Week 1 napkin math, redone with the numbers you have now.
5. **What it would take to run for real.** Build it from `ecosystem.md`, with a
   realistic timeline, and from the `## Bring it to work` lines in your README.
   Every week you wrote three answers: the data, the model and the approval you
   would swap in. Collect them into one list here.
6. **The risks**, including the Week 6 vulnerability and what you did about it.
7. **A recommendation:** proceed, narrow, or stop.
8. **Handover**, if anyone else might touch it.

---

## Two things that are not optional

**A clear ask, with a named person.** If your reader does not know what you
want from whom, nothing happens next. "I need 30
minutes with the Platform Engineering lead to walk through the deployment path"
is an ask. "Let me know if you have thoughts" is not one.

**Send it to everyone in the log.** That means more than your manager, and more
than engineers. Everyone who helped gets to see what came of it. It also helps the next person
at your company who tries something like this.

---

## Submission

- [ ] The report exists.
- [ ] **It was sent**, to everyone in `use_case/stakeholders.md`.
- [ ] The first page works on its own.
- [ ] Every number has a denominator, and there is an explicit limitations
      section.
- [ ] A recommendation: proceed, narrow, or stop.
- [ ] A clear ask, with a named person.
- [ ] **What it takes to run this**, in three lines a stakeholder can act on:
      the concurrency it holds before latency degrades, how you would find out
      quality had dropped and **how long that would take**, and what you may
      log given your data boundaries. Session 19 measures the first and states
      the lag on the second. A report that only says how good the system is
      leaves "who operates it?" unanswered.
- [ ] `use_case/` is complete: charter, stakeholders, ecosystem, decisions,
      evals, datasheet.

Post the report in the Maven Community, **redacted as needed**, with one
paragraph on what you would do differently. Then go read your classmates'
reports. You have all earned it! 🎓

> **Keep two versions if you need to.** Real internal detail belongs in your
> company's copy. Your public repo gets the shape of the answer, never the
> specifics.

---

## If you get stuck

**"My stakeholder log is nearly empty."** Then this is the week you learn why it
mattered. That is a real lesson too. Send the report to whoever you did talk to.
In your Maven post, write plainly that you built in isolation and what that
cost you. That reflection is worth more than a long distribution list.

**"My project did not work."** Then recommend stopping, and say exactly why:
which cases failed, how close it got, what would close the gap, and what it
cost to find out. **This is a completely legitimate submission.** "We measured
it and it does not clear the bar" is a result.

**"I can't share any of it externally."** Fine. Write the internal version
properly, and post a redacted or fictionalised version for the cohort. Your
peers learn from the structure and the reasoning.

**"It feels like too much for what I built."** It is a five-page document about
ten weeks of work, addressed to people who helped you. That is proportionate.
They gave you their time, and the report shows them what came of it.

---

## One last thing

The three sentences at the top are the hardest part of this document. They are
the same three you have been circling since Week 1: **who has the problem, what
did you build, and how do you know it works?**

If they come easily now, you have earned the certification. Congratulations,
FDE! 🚀
