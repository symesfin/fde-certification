<div align="center">
  <img src="https://github.com/AI-Maker-Space/LLM-Dev-101/assets/37101144/d1343317-fa2f-41e1-8af1-1dbb18399719" width="200" alt="AI Makerspace logo" />
  <h1>Week 10 — Production</h1>
  <p><strong>🏭 Getting the AI inside the company</strong></p>
</div>

---

## 🎯 What you'll be able to do

Catch the failure that throws no error, run the first five minutes of an
incident, and send a report your stakeholders act on, even when the right
recommendation is "do not ship this."

---

## 🔗 Quicklinks

| # | 📓 Material | What you'll build | ⏺️ Recording | 🖼️ Slides |
| --- | --- | --- | --- | --- |
| S19 | [`Observability_and_Incident_Response`](./sessions/S19_Observability_and_Incident_Response.py) | Trace your assistant with **Arize Phoenix**, catch a quality drop no other metric sees, load-test your endpoint, and hide what traces shouldn't keep. | Coming soon | Coming soon |
| S20 | [`The_Final_Readout`](./sessions/S20_The_Final_Readout.md) | **No notebook.** The report template: who reads it, what goes on page one, scoping and pricing, and the mistakes that get reports ignored. | Coming soon | Coming soon |

| 📝 Technical Challenge | 📁 Feedback |
| --- | --- |
| [**TC10 — Send the final report to your stakeholders**](./challenge/README.md) | Coming soon |

---

## 📖 Overview

This is the last week! Your app works, you have measured it, and you know where
it would run. Two jobs are left. Keep it running once people depend on it. Then
tell the people who helped you what came of it.

**Session 19 is about finding out when it breaks.** A normal outage announces
itself: a page errors, a graph drops, someone gets paged. An AI system's worst
failure is different. It keeps answering, and the answers get worse. Speed,
cost and error rate all look fine.

We follow Ingrid, a platform engineer at an insurer, as she hands her claims
assistant to the on-call team. We record every request as a trace, a timeline
of each step the request took, in Arize Phoenix. Phoenix is an open-source tool
for storing and viewing traces, and it runs inside the notebook. Then we
simulate a week where a quarter of the answer quality disappears. Every
standard metric misses it. Only a quality score on live traffic catches it, and
even that takes a day to notice. We also load-test your own endpoint to find
how many users it can serve at once before everyone starts waiting. Last, we
look at what a trace keeps by default about your users and your credentials.

**Session 20 is the final readout.** There is no notebook. It is a template and
a critique for the report you send: who reads it, what goes on the first page,
how to scope and price the next step, and the mistakes that get reports
ignored.

**The challenge** is that report, sent. It goes to everyone in
`use_case/stakeholders.md`, the people who have answered your questions since
Week 1. Its plan for running the app for real comes from
`use_case/ecosystem.md` and the swap lines you wrote in every week's Share
step. It ends with a recommendation (proceed, narrow, or stop) and a clear ask
of a named person. "We measured it and it does not clear the bar" counts as a
strong answer.

One use case, ten weeks, no restarts. This is the week it lands on a real desk
at your company!

The big idea this week: **you cannot prevent every failure, so know how fast
you would find out, and say that number out loud.**

---

## 🔑 Required accounts, keys, and setup

**S19 runs Arize Phoenix inside the notebook.** Its packages
(`arize-phoenix`, `arize-phoenix-otel`, `openinference-instrumentation-litellm`)
come from the notebook header under `--sandbox`, or from the root environment
with `make setup-week W=10`:

```bash
make nb F=10_Production/sessions/S19_Observability_and_Incident_Response.py
```

- **Ports.** Phoenix listens on `localhost` only: 6006 for the UI, 4317 for
  gRPC. If either is taken (another Phoenix, a local OpenTelemetry
  collector), set `PHOENIX_PORT` and `PHOENIX_GRPC_PORT` in `.env`.
- **If the Setup cell says Phoenix did not start in time**, run it as its own
  process instead: `uv run phoenix serve` in a second terminal from the repo
  root, leave it running, re-run the cell. The cell attaches to it (same
  ports, same UI). Phoenix gives its in-notebook server five seconds to come
  up, and a first start on Windows can take longer. This is also how it runs
  in production, so nothing changes downstream.
- **Storage.** Its database lives in a temporary directory that is deleted
  when the notebook stops. Nothing you trace is kept.
- **Telemetry.** A standalone `phoenix serve` UI loads a usage pixel from
  `scarf.sh` unless `PHOENIX_TELEMETRY_ENABLED=false`. The in-notebook app
  does not load it (both checked on 21.0.0).
- **`week10` cannot share an environment with `week2`.** They need different
  major versions of `mcp`. `make setup-week W=10` handles that. Do not add
  both groups by hand.
- **The model.** Tasks 1 and 3 need none. The Sesh and Tasks 2, 4 and 5 send a
  few short requests to your `LLM_MODEL`, each behind a button.

S20 needs no environment.

> **Point the load test at something you are allowed to load.** It is a real
> load generator aimed at whatever `LLM_API_BASE` you have configured. Against
> shared or production infrastructure, arrange it with the owners first. It is
> capped at ~45 short requests for that reason.

**Phoenix's own UI is the console.** In production Phoenix
runs as `phoenix serve`, outside any notebook. A notebook was your eval harness
in Week 4 and your model-swap referee in Week 8. Here it is an operations
console!

**TC10 needs `use_case/stakeholders.md`.** It is the report's distribution
list. It has been growing since Week 1 Step 10 for this moment.

### Before the sessions

- **Find out what your firm's observability platform keeps, and for how
  long.** Request bodies or not, and the retention period. It is a two-minute
  question that can have a big answer, and S19 Task 5 is much sharper against a
  real one.
- **Look at a real trace** in any tracing UI, yours or a demo. Notice how the
  parent-child tree answers "which part was slow" in a way a list of timings
  can't.
- **Write down how you would find out today if your system's quality dropped
  25%.** Knowing that before S19 is what makes the fourth metric, eval score on live
  traffic, land.
- **Write the three sentences first:** the problem, what you built, the
  number. Do it before the template and before your notes. Time yourself. If
  it takes more than ten minutes, that is the finding, and S20 is where you fix
  it.
- **Assemble your numbers with their denominators.** Eval scores, on how many
  examples, of what kind, against what baseline. Have them in front of you
  before you start drafting.
- **Re-read `use_case/stakeholders.md` and count the rows.** If it is nearly
  empty, that is a real finding. Building alone has a cost, and naming it is
  worth more than a long distribution list.
- **Decide your recommendation before you write:** proceed, narrow, or stop.
  Writing toward a conclusion you haven't chosen produces a report that argues
  with itself.

---

## 📚 Recommended reading

- [Google SRE Book: Monitoring Distributed Systems](https://sre.google/sre-book/monitoring-distributed-systems/) — the four golden signals, and why yours needs a fifth
- [OpenTelemetry: Traces](https://opentelemetry.io/docs/concepts/signals/traces/) — what your `span` grows into
- [Google SRE Book: Postmortem Culture](https://sre.google/sre-book/postmortem-culture/) — blameless postmortems, which Session 20's report structure borrows from
- [Observability: A Manifesto](https://www.honeycomb.io/blog/observability-a-manifesto) — the case for event-based observability with many distinct attribute values over pre-aggregated metrics, and what that means for your span attributes
- [How Is ChatGPT's Behavior Changing over Time?](https://arxiv.org/abs/2307.09009) — Chen, Zaharia & Zou, 2023: a hosted model's behaviour changed with no deploy on the user's side, which is why "the vendor swapped the model" is an incident you plan for
- Amazon's narrative-memo culture — search for the 2017 Amazon shareholder letter. It describes the six-page memo and why slides were banned from the meetings that matter. It is why your report is a document, not a deck
- [AI Agents That Matter](https://arxiv.org/abs/2407.01502) — on numbers that don't survive scrutiny. Check your own claims against it before you send
- [The Pyramid Principle](https://www.barbaraminto.com/) — Barbara Minto: conclusion first, then support. The general version of "three sentences at the top"
- [Datasheets for Datasets](https://arxiv.org/abs/1803.09010) — the limitations habit, applied to data. Section 3 of your report applies it to your results

---

## 🏗️ Build | 🚢 Ship | 📤 Share

### 🏗️ Build
Tracing, the four metrics that matter, and a detector for the failure that
throws no error.

### 🚢 Ship
Instrument your app so you would know it had degraded before a user told you.
Then write the final report to every stakeholder you have worked with since
Week 1: what you built, what it measures, and what it costs to run. See
[`challenge/README.md`](./challenge/README.md).

### 📤 Share
Send that report to those stakeholders. Show them how you would catch a
silent quality drop, and how long it would take!

---

## 📊 What the notebooks measure

Notebooks ship without outputs, so this is where the numbers live for anyone
reading on GitHub.

### A silent regression, and every metric that misses it

S19 simulates a week of traffic with a quality regression starting on day 5:

| | Days 1–4 | Days 5–7 | Separates? |
| --- | --- | --- | :---: |
| p95 latency | steady | steady | ✗ |
| Cost per request | steady | steady | ✗ |
| Refusal rate | ~4%, **±40% noise** | ~4% | ✗ — too noisy to tell |
| **Eval score** | **0.86** | **0.62** | ✅ — every bad day outside the good range |

**A quarter of the quality is gone, and a standard monitoring stack sees
nothing.** Only the eval score moves. A standard stack doesn't have that signal, because
it needs your Week 4 harness running all the time against a sample of production
traffic.

**Watch the refusal-rate row too.** Charted against its own baseline it swings
~40% across days when nothing is happening. A 4% rate is a handful of events,
and a handful of events is noisy. **A metric that moves 40% on a quiet day
cannot detect a 20% regression.** So the session charts these normalised, and
the column that matters is "separates", not "moved".

**Drift detection is fifteen lines.** Compare a rolling window against the
baseline mean and alert past 2.5 standard deviations. You cannot score every
request. You can score a sample and watch it move.

**The detector has a lag, and you have to state it.** The regression starts on
day 5. The detector fires on day 6, because a three-day window needs three
degraded days to average. Shorter windows notice sooner and fire on noise.
Longer ones ignore noise and let a real regression run. "We would notice a
20-point quality drop within about two days" is an operational commitment. "We
monitor quality" is not one.

### What a trace records, and what it misses

**The instrumentation records the model you asked for, not the one that
answered.** S19's LiteLLM instrumentation stores the requested model in
`llm.model_name` and nothing about the response's model. Against a local server
the two differ only by LiteLLM's routing prefix (asked for
`openai/unsloth/Qwen3-4B-GGUF`, the response said `unsloth/Qwen3-4B-GGUF`).
Against a hosted alias, the provider controls the response string, and it is
not in the trace. One `set_attribute("gen_ai.response.model", ...)` on the
request span closes the gap. Record only the request, and you can never prove
"the vendor changed the model under us."

**It records the reasoning tokens your server reports.** The same
instrumentation reported **0 reasoning tokens** for a one-sentence answer that
cost 537 output tokens, most of them thinking (Qwen3-4B, thinking on, a
separate run).

**A default trace is a copy of everything you sent, so logging is a
data-retention decision.** S19 records one claims
call twice. With the instrumentor's defaults the span holds the claimant's name
and policy number, and the model's answer. In `llm.invocation_parameters` it
also holds **a gateway key passed as an `extra_headers` value, in plain text**.
With `TraceConfig(hide_inputs=True, hide_outputs=True,
hide_llm_invocation_parameters=True)` the same call keeps its token count (167
both ways), model name and latency, and none of the three.

**`from litellm import completion` is never traced.** The instrumentor patches
the function on the module. A name imported before that points at the
unpatched one. The first draft of S19 did exactly that: three calls, no error,
no model spans, and a metrics table that divided by zero.

**Use the names everyone else uses.** S19 maps OpenInference names (what the
instrumentation writes) onto OpenTelemetry's GenAI conventions:
`gen_ai.operation.name`, `gen_ai.request.model`, `gen_ai.usage.input_tokens`.
Now tools you did not
write can read your traces, including `gen_ai.response.model` and
`gen_ai.usage.reasoning.output_tokens` from above. The GenAI conventions have
**moved to their own repository** and are still changing: `gen_ai.system` is
already replaced by `gen_ai.provider.name`. Expect one migration. It is still
cheaper than inventing your own names.

### Load: throughput flattens, latency does not

S19 runs a real load test against your configured endpoint, traces every
request, and reads latency back from Phoenix. A reference run used a 35B model
on `llama.cpp` with four parallel slots, and a capped request so concurrency is
the only variable:

| Concurrency | req/s | Δ throughput | p50 | Δ latency |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 0.99 | — | 0.99 s | — |
| 2 | 1.24 | +25% | 1.58 s | +60% |
| 4 | 1.47 | +19% | 2.71 s | +71% |
| 8 | **1.52** | **+3%** | **5.24 s** | **+93%** |

Going from four to eight callers bought **3% more throughput for 93% more
latency**, and **nothing failed at any level.** The server degraded by
queueing, not refusing. The error rate stayed perfect while the experience got
five times worse. It is the same lesson as the silent regression, from a second
direction, and it is why the playbook says *rate limit before you scale*.

The same shape from S19's own traced run, latency read back from Phoenix:
Qwen3-4B (Q4_K_M, thinking off) on one Unsloth server, 64-token cap, one run.

| Concurrency | req/s | p50 | p95 |
| ---: | ---: | ---: | ---: |
| 1 | 0.44 | 2.49 s | 2.50 s |
| 2 | 0.68 | 2.75 s | 3.10 s |
| 4 | 0.95 | 3.36 s | 5.53 s |
| 8 | **0.90** | **7.81 s** | **10.07 s** |

Going from four to eight callers bought nothing (0.95 → 0.90 req/s) and more
than doubled the median wait, again with zero failures. On a server other
people are using, the sweep can come out non-monotonic because their traffic is
in your queue. Run it against an endpoint only you are loading.

### The four metrics, and what each one is for

| Metric | Answers | Note |
| --- | --- | --- |
| p50 / p95 latency | Is it fast? | Always report p95. The mean hides the experience |
| Cost per request | Can we afford it? | Per request, not per month |
| Refusal / error rate | Is it working? | Cheap, and catches the loud failures |
| **Eval score on live traffic** | **Is it still right?** | The only one that catches silent regression |

### 🚨 The first five minutes of any incident

1. **Is it still happening?**
2. **What changed?** Your deploy, their model, the corpus, the traffic. Check
   in that order, because it is usually you.
3. **Stop the bleeding.** Roll back, rate limit, disable a feature. **Do this
   before you understand it.**
4. *Then* investigate.

Do step 3 before you know why. Understanding can wait. Stopping cannot.

### Terms you'll meet

You do not need to know any of these in advance. This is what each one means
in one sentence, and where it comes up.

| Idea | The one-sentence version | Where it bites |
| --- | --- | --- |
| **Span** | A timed unit of work, with a name, a status, and attributes | S19 Task 1 |
| **Trace** | Spans linked by parent id into a tree for one request | S19 Task 1. The parent id is what makes it useful |
| **Semantic conventions** | Agreed attribute names, so tools you did not write can read your traces | S19 Task 2 |
| **Percentile latency** | p50 is the typical wait; p95 is what your unhappy users experience | S19 Task 3. Always report p95 |
| **Silent regression** | Quality falls with no error, no exception, and no alert | S19 Task 3, the point of the session |
| **Drift detection** | Comparing a recent window against an established baseline | S19 Task 3 |
| **Detection lag** | How long a window-based detector waits before it can fire. Short windows alert on noise; long ones let regressions run | S19 Task 3 |
| **Saturation** | The concurrency past which throughput stops rising and only latency does | S19 Task 4 |
| **Redaction** | Logging the shape of a request without its content | S19 Task 5 |
| **Mixed audience** | Several readers with different questions, each reading to a different depth | S20, Who this goes to |
| **First page stands alone** | Most people will not read past it, so write it for them | S20, Who this goes to |
| **Denominator** | A percentage without *out of how many, of what* is not a number | S20 §3 |
| **Limitations as credibility** | Naming what you did not measure is what makes the rest believable | S20 §3 |
| **Unit economics** | Cost per request at your volume, against the human cost of the work it replaces | S20 §4 |
| **Scoping by outcome** | "Get it to 95% and into the CRM" can be scoped. "Add features" can't | S20, Scoping and pricing |
| **Pricing the uncertainty** | Say which parts are predictable and which are not. People accept a range, not a surprise | S20, Scoping and pricing |
| **Clear ask** | A named person and a specific request | S20 §7 |

---

## 🧭 Where this connects

**What the market calls this.** Job descriptions rarely use a syllabus's words.
This week is advertised as **AI
observability**, and also as **SRE for LLM systems**. Postings name SLOs for
model serving, observability "across the token path", and detecting model
degradation in production automatically.

**Week 1's Step 10** asked where this would deploy. **Week 9** finished that
file. **This week** you report back to the person who answered.

**Week 1's stakeholder log** started with one name. **This week** it is the
distribution list.

**Week 1's charter** named a problem and a measurable success. **This week** you
say whether you hit it. "We measured it and it does not clear the bar" is a
legitimate recommendation, and it takes more credibility to make than the
alternatives.

**Week 4's harness** measured quality. **This week** it gates deploys and
detects drift.

One use case, ten weeks, no restarts. This is what it was for!
