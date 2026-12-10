# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "marimo==0.23.16",
#     "python-dotenv>=1.2",
#     "numpy>=2.0",
#     "litellm>=1.90",
#     "arize-phoenix>=21.0",
#     "arize-phoenix-otel>=0.17",
#     "openinference-instrumentation-litellm>=0.1.52",
# ]
# ///

import marimo

__generated_with = "0.23.16"
app = marimo.App(
    width="medium",
    app_title="Observability and Incident Response",
)


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Observability & Incident Response

    ## 👋 Introduction

    By the end of this session your assistant is traced end to end with
    **Arize Phoenix**, an open-source trace store and UI that runs inside this
    notebook.

    - Every request becomes a tree of **spans** (timed steps).
    - Every model call becomes a span, with its tokens and model name filled
      in by the instrumentation.
    - The four metrics that matter for an LLM application are read back out
      of what Phoenix stored.

    Then we do the parts a trace store does not do for you. We detect the failure that
    throws no error, measure where your endpoint stops getting faster, and
    decide what you may log.

    **You will be able to:**

    - trace a request with OpenTelemetry spans and read the tree back from Phoenix
    - instrument every LiteLLM call in one line, and read what the instrumentation records and what it misses
    - compute p50/p95 latency, tokens per request, error rate and refusal rate from stored spans
    - detect a silent quality regression, and state the detection lag out loud
    - load-test your own endpoint and find the concurrency where it saturates
    - run the first five minutes of an AI-specific incident
    - decide what a trace may contain, and enforce it with `TraceConfig`

    **Key concepts you will see in code:** `px.launch_app`, `phoenix.otel.register`,
    `LiteLLMInstrumentor`, `tracer.start_as_current_span`, `using_session`,
    `phoenix.client.Client`, `TraceConfig`, and a fifteen-line drift detector.

    **Where you end up:** a trace store gives you three of the four metrics
    for free. The fourth is whether the answers are still right, and it is
    the only one that catches the failure that throws no error. You also
    find out that the library's default trace keeps a copy of every prompt,
    every answer, and every header you sent.

    > **You cannot prevent everything.** So the question is **how fast you
    > find out**. For AI systems that is hard, because the worst failure
    > throws no error at all.

    ## 💼 Business Case Study

    Ingrid is a platform engineer at Halden Mutual, a regional insurer. Eight
    months ago she shipped the claims-policy assistant: claims handlers ask
    which clause covers a case, and it answers from the policy library. Six
    hundred handlers use it. In March, a claims team lead mentioned in a
    quarterly review that *"the assistant has been getting things wrong for a
    while."* Her handlers had already gone back to searching the policy PDFs.
    Ingrid went looking and found that a refresh of the policy library six weeks
    earlier had dropped the latest endorsements. Uptime, latency and error rate
    had been green the entire time.

    Now the assistant is moving onto the platform team's on-call rotation, and
    the handover review is next week. Two people will read Ingrid's monitoring
    plan, and they want different things:

    | | The platform on-call lead | The claims operations director |
    | --- | --- | --- |
    | **Wants** | Alerts that mean something, and a first move for each | To know it is still right before her handlers do |
    | **Fears** | Being paged at 3 a.m. for something nobody can act on | Another six weeks of wrong answers nobody saw |
    | **Will veto** | An alert with no runbook, or a load nobody measured | A monitoring plan with no quality signal in it |
    | **Reads first** | p95, the load table, the incident table | The eval-score row, and the detection lag |

    The review's question is the one this notebook answers: *"How would we
    find out it was wrong, how fast, and what do we do in the first five
    minutes?"*

    A normal outage announces itself. Something returns a 500, a graph drops,
    a pager goes off. An AI system's worst failure is different: **it keeps
    answering, and the answers get worse.** No exception, no error rate, no
    latency spike. Unless you measure quality, the first sign is users who have stopped
    trusting it. Everything in this session is about catching it sooner.

    ## 📜 Table of Contents

    - 🏗️ By the End of the Sesh
    - ✅ Task 1: A span, with OpenTelemetry
    - ✅ Task 2: The names everyone else uses
    - ✅ Task 3: The four metrics, and the silent regression
    - 🧑‍🤝‍🧑 Discuss: your four metrics and your detection lag
    - ✅ Task 4: Load, and the number you cannot guess
    - 🧑‍🤝‍🧑 Discuss: where your endpoint saturates
    - ✅ Task 5: The AI-specific incidents, and what you may log
    - 🧑‍🤝‍🧑 Discuss: your first moves and your logging rule
    - 🏭 What we Built vs. What's in Production
    - 👋 Conclusion
    - 📖 Official Documentation

    **Estimated time:** 45–55 minutes

    ---
    ## 🧑‍💻 Setup

    Tasks 1 and 3 need no model. Tasks 2, 4 and 5, and the Sesh, each send a
    few short requests to your configured `LLM_MODEL`, behind a button.
    """)
    return


@app.cell
def _(mo):
    import sys
    import time
    import uuid
    from datetime import datetime
    from pathlib import Path

    import numpy as np
    import litellm

    sys.path.insert(0, str(Path(mo.notebook_dir()).parent.parent))
    from helpers import nb, ui

    CFG = nb.bootstrap()
    print(f"✅ {CFG}")
    return CFG, datetime, litellm, np, time, ui, uuid


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Phoenix runs **inside this notebook**, on `localhost` only. Its database
    lives in a temporary directory that disappears when the notebook stops, so
    nothing you trace here is kept. It listens on port 6006 for the UI and
    4317 for gRPC. If either is taken on your machine, set `PHOENIX_PORT` and
    `PHOENIX_GRPC_PORT` in `.env` and re-run. If Phoenix is already running on
    this machine (for example `uv run phoenix serve` in a terminal, which is how
    it runs in production), the cell attaches to it instead of starting another.

    The cell below does three lines of real work:

    1. Start Phoenix.
    2. Point OpenTelemetry at it with `register`.
    3. Patch LiteLLM so every `litellm.completion()` call becomes a span.

    > **Call it as `litellm.completion`, never `from litellm import completion`.**
    > The instrumentor patches the function *on the module*. A name imported
    > before that line still points at the unpatched function. Every call
    > through it runs fine and is never traced. You get no error, no span, and
    > a metrics table with nothing in it. The first draft of this notebook did
    > exactly that.
    """)
    return


@app.cell
def _(CFG, mo):
    import os
    import tempfile

    # Before the import: Phoenix creates its working directory as it loads.
    os.environ.setdefault("PHOENIX_WORKING_DIR", tempfile.mkdtemp(prefix="phoenix-"))

    import phoenix as px
    from openinference.instrumentation import TraceConfig, using_session
    from openinference.instrumentation.litellm import LiteLLMInstrumentor
    from phoenix.client import Client
    from phoenix.otel import register

    def _phoenix():
        # this kernel's Phoenix, else one already running (`uv run phoenix serve`), else start one
        import urllib.request
        from types import SimpleNamespace
        if (live := px.active_session()) is not None:
            return live
        url = (os.environ.get("PHOENIX_COLLECTOR_ENDPOINT")
               or f"http://127.0.0.1:{os.environ.get('PHOENIX_PORT', '6006')}").rstrip("/")
        try:
            urllib.request.urlopen(f"{url}/arize_phoenix_version", timeout=2)
            return SimpleNamespace(url=url, external=True)   # attach; only .url is used below
        except Exception:
            pass
        try:
            return px.launch_app(use_temp_dir=True)
        except RuntimeError:   # Phoenix gives itself 5 s to boot; slow Windows first starts miss it
            return None

    phoenix_app = _phoenix()
    mo.stop(phoenix_app is None, mo.md(
        "**Phoenix did not start in time.** Run it as its own process in a terminal from the repo"
        " root, `uv run phoenix serve`, leave it running, and re-run this cell: it attaches to"
        " `http://127.0.0.1:6006`. If a port is taken, set `PHOENIX_PORT` and `PHOENIX_GRPC_PORT`"
        " in `.env`."))

    PROJECT = "claims-assistant"
    tracer_provider = register(endpoint=f"{phoenix_app.url.rstrip('/')}/v1/traces",
                               project_name=PROJECT, batch=True, verbose=False)
    LiteLLMInstrumentor().instrument(tracer_provider=tracer_provider)
    tracer = tracer_provider.get_tracer("claims-assistant")
    phoenix_client = Client(base_url=phoenix_app.url)
    print(f"✅ Phoenix at {phoenix_app.url} — tracing every model call to {CFG.llm_model}")
    return (
        LiteLLMInstrumentor,
        PROJECT,
        TraceConfig,
        phoenix_app,
        phoenix_client,
        tracer,
        tracer_provider,
        using_session,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Every run in this notebook is tagged with its own `session.id` through
    `using_session`, so reading it back gets exactly that run's spans, however
    many times you press a button. `read_spans` asks Phoenix for them;
    `four_metrics` turns them into the numbers the on-call lead reads first.
    """)
    return


@app.cell
def _(PROJECT, datetime, np, phoenix_client, time, tracer_provider):
    REFUSAL_MARKERS = ("i can't", "i cannot", "i'm unable", "i am unable", "i'm not able")

    def read_spans(run_id: str, expected: int) -> list[dict]:
        """Every span Phoenix stored for this run, once at least `expected` have arrived."""
        tracer_provider.force_flush()
        stored = []
        for attempt in range(40):
            try:
                stored = phoenix_client.spans.get_spans(
                    project_identifier=PROJECT, attributes={"session.id": run_id}, limit=1000)
            except Exception:  # a 404 until the project's first span has landed
                stored = []
            if len(stored) >= expected:
                break
            time.sleep(0.25)
        return stored

    def duration_ms(stored_span: dict) -> float:
        started = datetime.fromisoformat(stored_span["start_time"])
        ended = datetime.fromisoformat(stored_span["end_time"])
        return (ended - started).total_seconds() * 1000

    def four_metrics(stored: list[dict]) -> dict:
        """Latency, cost, refusals and quality, from nothing but stored spans."""
        requests = [stored_span for stored_span in stored if stored_span["parent_id"] is None]
        calls = [stored_span for stored_span in stored if stored_span["span_kind"] == "LLM"]
        latencies = [duration_ms(request) for request in requests]
        answers = [str(call["attributes"].get("output.value", "")).lower() for call in calls]
        return {
            "requests": len(requests),
            "p50 ms": int(np.percentile(latencies, 50)),
            "p95 ms": int(np.percentile(latencies, 95)),
            "tokens / request": round(sum(call["attributes"].get("llm.token_count.total", 0)
                                          for call in calls) / len(requests)),
            "errors": sum(request["status_code"] == "ERROR" for request in requests),
            "refusal rate": f"{sum(any(marker in answer for marker in REFUSAL_MARKERS) for answer in answers) / max(len(answers), 1):.0%}",
            "eval score": "— nobody scored these",
        }

    return duration_ms, four_metrics, read_spans


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## 🏗️ By the End of the Sesh

    This is the whole job. Phoenix is started and LiteLLM is instrumented
    (the cells above). Below, three real questions go through the assistant,
    each wrapped in a request span. The table is read back from Phoenix, not
    timed by hand. Open the Phoenix link and click a trace to see the tree!
    Each task below unrolls one part of it.
    """)
    return


@app.cell
def _(mo):
    sesh_button = mo.ui.run_button(label="Send three traced questions")
    sesh_button
    return (sesh_button,)


@app.cell
def _(
    CFG,
    four_metrics,
    litellm,
    mo,
    phoenix_app,
    read_spans,
    sesh_button,
    tracer,
    ui,
    using_session,
    uuid,
):
    mo.stop(not sesh_button.value, mo.md("*Press to send three questions through the traced assistant.*"))

    sesh_run = f"sesh-{uuid.uuid4().hex[:8]}"
    with using_session(sesh_run):
        for sesh_question in ["Which clause covers hail damage to a carport?",
                              "Who approves a claim over 50,000?",
                              "What is the first-contact SLA for a new claim?"]:
            with tracer.start_as_current_span("request", attributes={"user.id": "a.patel"}):
                litellm.completion(**CFG.without_server_tools(CFG.kwargs()), timeout=600,
                           messages=[{"role": "system", "content": "Answer claims handlers in two sentences."},
                                     {"role": "user", "content": sesh_question}])

    ui.table([four_metrics(read_spans(sesh_run, expected=6))],
             title=f"Three requests, read back from Phoenix — the trees are at {phoenix_app.url}")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## ✅ Task 1: A span, with OpenTelemetry

    Tracing sounds like a product you buy. A span is a record with a start
    time, an end time, and a parent. **OpenTelemetry** is the standard way to
    write one, so any backend can read it. Phoenix is one such backend.
    """)
    return


@app.cell(hide_code=True)
def _(ui):
    ui.diagram("S19_Observability_and_Incident_Response_task1")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The request below is instrumented the way you would instrument yours. It
    calls no model (the work is `time.sleep`), so it runs anywhere. We send
    three requests: a normal one, one with slow retrieval, and one whose
    generation fails.
    """)
    return


@app.cell
def _(duration_ms, read_spans, time, tracer, ui, using_session, uuid):
    def handle_request(question: str, *, slow_retrieval=False, fail=False):
        """A request, instrumented the way you would instrument yours."""
        with tracer.start_as_current_span("request", attributes={"user.id": "a.patel", "question_len": len(question)}):
            with tracer.start_as_current_span("retrieve", attributes={"k": 5}) as retrieve_span:
                time.sleep(0.12 if not slow_retrieval else 0.45)
                retrieve_span.set_attribute("hits", 5)
            with tracer.start_as_current_span("generate", attributes={"model": "gpt-4.1-mini"}) as generate_span:
                time.sleep(0.30)
                if fail:
                    raise RuntimeError("upstream 503")
                generate_span.set_attribute("tokens_in", 1200)
                generate_span.set_attribute("tokens_out", 180)
            with tracer.start_as_current_span("guardrail"):
                time.sleep(0.002)
        return "answer"

    spans_run = f"spans-{uuid.uuid4().hex[:8]}"
    with using_session(spans_run):
        handle_request("which clause covers hail damage")
        handle_request("who approves a claim over 50k", slow_retrieval=True)
        try:
            handle_request("what is the first-contact SLA", fail=True)
        except RuntimeError:
            pass

    task1_spans = sorted(read_spans(spans_run, expected=11), key=lambda stored_span: stored_span["start_time"])
    span_names = {stored_span["context"]["span_id"]: stored_span["name"] for stored_span in task1_spans}
    HIDDEN = {"session.id", "openinference.span.kind"}
    ui.table(
        [{"span": stored_span["name"],
          "parent": span_names.get(stored_span["parent_id"], "—"),
          "ms": round(duration_ms(stored_span)),
          "status": stored_span["status_code"],
          "events": ", ".join(event["name"] for event in stored_span["events"]) or "—",
          "attributes": ", ".join(f"{key}={value}" for key, value in stored_span["attributes"].items()
                                  if key not in HIDDEN)[:46]}
         for stored_span in task1_spans],
        title="Spans, as Phoenix stored them",
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Three things make this useful, and OpenTelemetry does each of them for
    you.

    **The parent.** Without it you have a pile of timings. With it you have a
    tree, and you can answer *"which part of this request was slow?"* That is
    the question you actually ask. Notice that no parent id was passed
    anywhere. Each `start_as_current_span` nests under whatever span is
    current, so the tree is right even three calls deep.

    **The failure is recorded.** The failed request's spans are `ERROR`, with
    an `exception` event holding the message and the stack trace. They are
    stored like every other span. Instrumentation that only records success is
    worse than none, because your dashboard looks healthy during an outage.

    **Attributes.** `tokens_in`, `hits`, `model`. These turn a latency trace
    into a *cost* trace.

    > 🏢 **In the enterprise.** Your firm may already run an OpenTelemetry
    > collector, with a platform team that owns it. These are plain
    > OpenTelemetry spans, so pointing `register(endpoint=...)` at that
    > collector is the whole migration. The instrumentation in your app does
    > not change. Ask who owns it before you stand up a trace store of your own.

    ---
    ## ✅ Task 2: The names everyone else uses

    `tokens_in` is a name we made up. Every tool built to read traces calls it
    something else, so our trace is unreadable to all of them. Renaming later
    means rewriting dashboards and losing history. It is cheap now and
    annoying forever after.

    The instrumentation does the naming for you. `LiteLLMInstrumentor` writes
    every model call as a span with conventional attribute names. Phoenix uses
    **OpenInference**, Arize's conventions, which predate OpenTelemetry's own
    **GenAI** conventions. The table maps one onto the other.
    """)
    return


@app.cell(hide_code=True)
def _(ui):
    ui.diagram("S19_Observability_and_Incident_Response_task2")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    One real call. The cell records what the response says served it on the
    parent span, under the GenAI name, because the instrumentation does not.
    """)
    return


@app.cell
def _(mo):
    names_button = mo.ui.run_button(label="One traced call: what did the instrumentation record?")
    names_button
    return (names_button,)


@app.cell
def _(
    CFG,
    litellm,
    mo,
    names_button,
    read_spans,
    tracer,
    ui,
    using_session,
    uuid,
):
    mo.stop(not names_button.value, mo.md("*Press to make one call and read its span back.*"))

    names_run = f"names-{uuid.uuid4().hex[:8]}"
    with using_session(names_run):
        with tracer.start_as_current_span("request") as names_root:
            names_response = litellm.completion(**CFG.without_server_tools(CFG.kwargs()), timeout=600,
                                        messages=[{"role": "user", "content": "Is hail damage to a carport usually covered? One sentence."}])
            names_root.set_attribute("gen_ai.response.model", names_response.model)

    names_llm_span = next(stored_span for stored_span in read_spans(names_run, expected=2)
                          if stored_span["span_kind"] == "LLM")
    recorded = {"span_kind": names_llm_span["span_kind"], **names_llm_span["attributes"]}
    NAME_MAP = [
        ("name", "span_kind", "gen_ai.operation.name", "e.g. chat, embeddings"),
        ("model", "llm.model_name", "gen_ai.request.model", "what you asked for"),
        ("—", "—", "gen_ai.response.model", "what actually served you — often different"),
        ("tokens_in", "llm.token_count.prompt", "gen_ai.usage.input_tokens", "replaces gen_ai.usage.prompt_tokens"),
        ("tokens_out", "llm.token_count.completion", "gen_ai.usage.output_tokens", "replaces gen_ai.usage.completion_tokens"),
        ("provider", "llm.provider", "gen_ai.provider.name", "replaces gen_ai.system"),
        ("thinking", "llm.token_count.completion_details.reasoning", "gen_ai.usage.reasoning.output_tokens", "tokens spent before answering"),
    ]
    ui.table(
        [{"ours": ours, "OpenInference": f"{inference_name} = {recorded.get(inference_name, 'not recorded')}",
          "OpenTelemetry GenAI": otel_name, "note": note}
         for ours, inference_name, otel_name, note in NAME_MAP],
        title=f"Asked for {CFG.llm_model!r}; the response says {names_response.model!r}",
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Three of these are worth more than a rename.

    **`gen_ai.response.model` is not `gen_ai.request.model`.** You ask for an
    alias. A provider serves you a specific version. Read the table's title.
    The instrumentation stored what you *asked for* in `llm.model_name`, and
    nothing about what answered. The response model is there only because
    this cell set it on the parent span by hand. If you record only what you
    asked for, you can never prove *"the vendor changed the model under us"*,
    because you have no record of what answered. One `set_attribute` fixes
    it, and it belongs in every request you trace.

    Against a local server the two strings differ only by LiteLLM's `openai/`
    routing prefix. Against a hosted alias, the provider controls the response
    string. That is the string you need on the day it changes.

    **`gen_ai.usage.reasoning.output_tokens`** exists because a model can spend
    most of its time and cost thinking before it answers. If you only record
    output tokens, that spend is invisible in your cost trace and your latency
    has no explanation. The instrumentation records the reasoning count *your
    server reports*. A server that folds thinking into ordinary output tokens
    reports zero here, however long the model thought. In a separate run
    against a local Qwen3-4B with thinking on, a one-sentence answer about
    hail damage cost 537 output tokens (2,414 characters of reasoning text
    against a 211-character answer), and the reasoning count read 0.

    **The conventions are young and they move.** OpenTelemetry's GenAI
    attributes now live in their own conventions repository, and
    `gen_ai.system` has already been replaced by `gen_ai.provider.name`. Both
    conventions are moving. Use the names your trace store reads, and expect
    one migration. That is still far cheaper than inventing your own names and
    never being able to use anyone's dashboard.

    ---
    ## ✅ Task 3: The four metrics, and the silent regression

    These four are specific to an LLM application, and the fourth is the one
    you have to build. The Sesh read the first
    three off real spans. To see them over a week, this task simulates one.
    """)
    return


@app.cell(hide_code=True)
def _(ui):
    ui.diagram("S19_Observability_and_Incident_Response_task3")
    return


@app.cell
def _(np, ui):
    rng = np.random.default_rng(0)

    # SIMULATED, and read the draws before the table: latency, cost and refusal
    # rate come from the SAME distribution on all seven days, and only the eval
    # score switches. So this cannot discover that a quality regression leaves
    # conventional metrics flat -- it asserts it, and then draws a picture of it.
    #
    # That is the right way round for a teaching artifact, provided nobody
    # mistakes the picture for the evidence. The evidence is that this shape is
    # what a real degradation looks like: a prompt change, a silent model update,
    # or a corpus that went stale changes what the system SAYS without changing
    # how fast or how often it says it. You have to go and find that out. What
    # you can do here is learn to recognise it, and build the detector that would
    # have caught it -- which is further down this task, and which is real code.
    DAYS = 7
    METRICS = []
    for day_index in range(DAYS):
        degraded = day_index >= 4              # a silent quality regression starts on day 5
        day_latencies = rng.lognormal(6.2, 0.4, 500)
        METRICS.append({
            "day": day_index + 1,
            "p50 ms": int(np.percentile(day_latencies, 50)),
            "p95 ms": int(np.percentile(day_latencies, 95)),
            "cost/1k req": round(float(rng.normal(2.4, 0.1)), 2),
            "refusal rate": f"{rng.normal(0.04, 0.005):.1%}",
            "eval score": round(float(rng.normal(0.62 if degraded else 0.86, 0.02)), 3),
        })

    ui.table(METRICS, title="A week of an LLM application")
    return (METRICS,)


@app.cell(hide_code=True)
def _(METRICS, ui):
    # Four quantities in four different units cannot share an axis, so each is
    # divided by its own mean over days 1-4 -- the period before anything happens.
    # Every series therefore starts at 1.0 and the only question the chart asks is
    # "what moved", which is the only question this table is here to answer.
    series = {
        "p95 latency": [row["p95 ms"] for row in METRICS],
        "cost / 1k req": [row["cost/1k req"] for row in METRICS],
        "refusal rate": [float(row["refusal rate"].rstrip("%")) for row in METRICS],
        "eval score": [row["eval score"] for row in METRICS],
    }
    baselined = {
        name: [value / (sum(values[:4]) / 4) for value in values]
        for name, values in series.items()
    }

    ui.lines(
        baselined,
        x=[row["day"] for row in METRICS],
        x_label="day",
        y_label="relative to the days 1–4 average",
        title="Three of these are the dashboard. The fourth is the one you build.",
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Look at what moved on day 5. The eval score fell by about a quarter. Latency,
    cost and refusal rate did not move at all.

    **Before you draw the lesson, be clear about that table: those three
    series were drawn from the same distribution on every day.** They were
    never going to move. This is an illustration, not a discovery. Do not
    present it as one.

    It is worth illustrating because **the shape is real**. A prompt someone
    tightened, a vendor updating the model behind a version string, a
    retrieval corpus that went stale: each one changes what the system *says*.
    None of them changes how fast it says it, how often it refuses, or what it
    costs. Those are the levers a dashboard watches, and none of them is tied
    to being right.

    So **a quarter of the system's quality can disappear while every metric
    you currently collect stays flat.** The table cannot prove that. It shows
    you what it looks like when it happens, so you recognise it in an hour
    and not in a fortnight.

    ### One thing in the chart that is not in the table

    Look at the refusal-rate line. It swings by about **40% of its own
    baseline** across days where, by construction, nothing is happening to it.
    Day 4 sits 20% high. Day 2 sits 22% low.

    The simulation is fine. This is what a low-rate metric does. A refusal rate
    near 4% is a handful of events per sample, and a handful of events is
    noisy. **A metric that moves 40% on a quiet day cannot detect a 20%
    regression.** Anyone watching that line will either learn to ignore it or
    page someone every Tuesday.

    Only the eval score separates cleanly. Every degraded day falls outside the
    entire range of the healthy ones. That is the property you need. It is
    also why you need the detector below: you cannot eyeball this. You need a
    threshold that knows how noisy each series is, and a standard deviation
    measures exactly that.

    ### The four

    | Metric | Answers | Why it matters here |
    | --- | --- | --- |
    | **p50 / p95 latency** | Is it fast? | Always report p95. The mean hides the experience |
    | **Cost per 1k requests** | Can we afford it? | Per 1k requests, so it scales with traffic |
    | **Refusal rate** | Is it too cautious? | A spike after a guardrail change means you broke real traffic |
    | **Eval score on live traffic** | **Is it still right?** | The only one that catches silent regression |

    **The fourth is the one you have to build**, because it needs your eval harness
    running all the time against sampled production traffic. The Sesh's table
    says so in its last column. Phoenix gave you the first three from the
    spans, for free. You have to build the fourth, and it is the only one that
    catches the failure that throws no error. Phoenix has a place to put it:
    an evaluation, stored as an annotation on the span it scored. But no trace
    store can decide what *correct* means for your app.

    ### Detecting the silent regression

    You cannot score every request. You can score a sample, and watch it move.
    No framework is needed for this part. It is a mean and a standard
    deviation, and it is the same fifteen lines whatever stores the scores.
    """)
    return


@app.cell
def _(METRICS, np, ui):
    def detect_drift(scores, window=3, tolerance=2.5):
        """Flag when the recent window falls well below the established baseline.

        Deliberately simple: a mean and a standard deviation. Sophisticated
        change detection is available and rarely the reason teams miss this --
        not looking at all is.
        """
        alerts = []
        for end_day in range(window * 2, len(scores) + 1):
            baseline = np.array(scores[: end_day - window])
            recent = np.array(scores[end_day - window : end_day])
            threshold = baseline.mean() - tolerance * (baseline.std() or 0.01)
            if recent.mean() < threshold:
                alerts.append({
                    "day": end_day,
                    "baseline": round(float(baseline.mean()), 3),
                    "recent": round(float(recent.mean()), 3),
                    "verdict": "🚨 regression",
                })
        return alerts

    eval_scores = [row["eval score"] for row in METRICS]
    drift_alerts = detect_drift(eval_scores)

    ui.table(
        drift_alerts or [{"day": "—", "baseline": "—", "recent": "—", "verdict": "no drift detected"}],
        title="Drift detection on the eval score",
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **The regression started on day 5. The detector fired on day 6.**

    That gap comes from the design. With `window=3` the detector cannot fire
    until it has three days of degraded scores to average. It is also comparing
    them against a baseline the bad days are still leaking into. Every detector
    has this trade, and you have to pick a side:

    | Shorter window | Longer window |
    | --- | --- |
    | Notices sooner | Notices later |
    | Fires on noise | Ignores noise |
    | Wakes people for nothing | Lets a real regression run for days |

    **Say your detection lag out loud**, in the same sentence as the metric.
    *"We would notice a 20-point quality drop within about two days"* is an
    operational commitment somebody can plan around. *"We monitor quality"* is
    not one.

    Notice what you are protecting against. For six days here, **every
    conventional metric was green**. A latency dashboard, an error-rate alert,
    and an uptime page would all have shown a healthy system for the entire
    regression. That is Ingrid's six weeks, compressed.

    ---
    ### 🧑‍🤝‍🧑 Discuss: your four metrics and your detection lag

    What are the four metrics **for your app**, with real thresholds? For the
    fourth, how would you score a sample of live traffic with your eval
    harness, and how long would a 20-point drop run before you noticed — said
    as one sentence the claims operations director could plan around? That
    sentence is the second of the three *what it takes to run this* lines the
    challenge asks for.

    ---
    ## ✅ Task 4: Load, and the number you cannot guess

    "Usage spike" is on the incident list below. It is the one you can prepare
    for in advance, because the failure is arithmetic, not luck.

    Every serving stack can work on only so many requests at once. Below that
    number, adding concurrency adds throughput. Above it, requests queue, and
    **adding concurrency buys you nothing but latency.** You cannot guess the
    number. It depends on the runtime, the batch settings, the model, and the
    hardware, and it moves when any of them change.
    """)
    return


@app.cell(hide_code=True)
def _(ui):
    ui.diagram("S19_Observability_and_Incident_Response_task4")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    So we measure it, against whatever you have configured. The numbers are
    small: a few dozen requests. Every request is traced, so the latency
    columns come from Phoenix, not a stopwatch. Each concurrency level is an
    attribute you can filter on in the UI.
    """)
    return


@app.cell
def _(CFG, litellm, time, tracer, using_session):
    from concurrent.futures import ThreadPoolExecutor

    load_messages = [{"role": "system", "content": "Reply with one short sentence."},
                     {"role": "user", "content": "Where do I file a new claim?"}]

    def one_request(run_id: str, level: int) -> bool:
        """One unit of work, deliberately small and fixed.

        `max_tokens` is capped because a load test varies *one* thing —
        concurrency — and everything else has to be held still. Uncapped, a model
        that reasons before answering spends most of each request thinking, the
        run takes minutes, and the curve measures generation length rather than
        the serving path. We are timing the queue, not the answer.
        """
        # Deliberately not streamed. This is timing the queue, and the first
        # token arriving early would hide exactly the wait being measured --
        # a streamed request feels fast and occupies a slot just as long.
        # The session is set here, inside the worker thread, because
        # OpenTelemetry's context does not follow a task into a thread pool.
        try:
            with using_session(run_id), tracer.start_as_current_span("load request", attributes={"concurrency": level}):
                litellm.completion(**CFG.without_server_tools(CFG.kwargs()), messages=load_messages, timeout=600, max_tokens=64)
            return True
        except Exception:
            return False

    def at_concurrency(run_id: str, level: int, count: int) -> dict:
        wall_start = time.perf_counter()
        with ThreadPoolExecutor(max_workers=level) as pool:
            results = list(pool.map(lambda request_index: one_request(run_id, level), range(count)))
        return {
            "concurrency": level,
            "requests": count,
            "failed": results.count(False),
            "req/s": round(count / (time.perf_counter() - wall_start), 2),
        }

    return at_concurrency, one_request


@app.cell
def _(mo):
    run_load = mo.ui.run_button(label="Load test: 1, 2, 4, 8 concurrent")
    mo.md(
        "**About 45 short requests against your configured model.** Start small —"
        " this is a real load generator pointed at a real endpoint, and pointing"
        " one at shared infrastructure without asking is how you become the"
        f" incident. {mo.as_html(run_load)}"
    )
    return (run_load,)


@app.cell
def _(
    at_concurrency,
    duration_ms,
    mo,
    np,
    one_request,
    read_spans,
    run_load,
    ui,
    uuid,
):
    mo.stop(not run_load.value, mo.md("*Press to measure where your endpoint saturates.*"))

    load_run = f"load-{uuid.uuid4().hex[:8]}"
    one_request(f"{load_run}-warmup", 0)   # warm the connection so the first level is not penalised
    load_rows = [at_concurrency(load_run, concurrency, concurrency * 3)
                 for concurrency in ui.track([1, 2, 4, 8], label="Raising concurrency")]

    load_spans = read_spans(load_run, expected=2 * sum(row["requests"] for row in load_rows))
    peak_throughput = max(row["req/s"] for row in load_rows)
    load_table = []
    for row in load_rows:
        level_seconds = [duration_ms(stored_span) / 1000 for stored_span in load_spans
                         if stored_span["parent_id"] is None
                         and stored_span["attributes"].get("concurrency") == row["concurrency"]]
        load_table.append({
            **row,
            "p50 s": round(float(np.percentile(level_seconds, 50)), 2),
            "p95 s": round(float(np.percentile(level_seconds, 95)), 2),
            "throughput": "█" * max(int(24 * row["req/s"] / peak_throughput), 1),
        })
    ui.table(load_table, title="Throughput and latency as concurrency rises — latency read back from Phoenix")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Read it as two curves, not one table

    **Throughput rises, then flattens.** Past the flattening point the server is
    already doing all the work it can. The extra requests are waiting.

    **Latency rises, and keeps rising.** It does not flatten, because queue time
    is added to every request that has to wait.

    Here is a reference run on one local server: a 35B model on `llama.cpp`,
    four parallel slots, the same capped request as above. *(Transcribed from
    one session. No cell here produces it, and your own sweep is the cell
    above. The conclusion follows from how queues work, not from these
    particular numbers, so it holds for your endpoint too.)*

    | Concurrency | req/s | Δ throughput | p50 | Δ latency |
    | ---: | ---: | ---: | ---: | ---: |
    | 1 | 0.99 | — | 0.99 s | — |
    | 2 | 1.24 | +25% | 1.58 s | +60% |
    | 4 | 1.47 | +19% | 2.71 s | +71% |
    | 8 | **1.52** | **+3%** | **5.24 s** | **+93%** |

    Read the last row on its own. Doubling the callers from four to eight bought
    **3% more throughput and cost 93% more latency.** The server was already
    saturated at four. Everything after that is queueing, and the users waiting
    in the queue pay for all of it.

    That is why the incident playbook below says *rate limit before you scale*.
    Shedding load keeps the requests you accept fast. Accepting everything makes
    all of them slow. A slow answer to every user is worse than a fast answer
    to most of them plus a clear "try again shortly".

    > **Nothing failed.** Zero errors at every level. The server degraded by
    > queuing, not by refusing. Your error rate stayed perfect while the
    > experience got five times worse. It is the same lesson as the silent
    > regression, from a different direction: the failure that matters threw
    > no error.

    **The AI-specific part:** a queue in front of a model behaves differently
    from a queue in front of a web server. A web request holds its slot for
    milliseconds. A generation holds one for *seconds*. Queue depth turns
    straight into latency the user can see, so the concurrency you can absorb
    before it hurts is far smaller than ordinary services teach you to expect.

    ---
    ### 🧑‍🤝‍🧑 Discuss: where your endpoint saturates

    At what concurrency does your endpoint stop buying throughput, and what is
    p95 there? Who gets told when traffic crosses it, and how? Six hundred
    handlers is Ingrid's number; yours is in your charter. The concurrency your
    system holds before latency degrades is the first *what it takes to run
    this* line the challenge asks for.

    ---
    ## ✅ Task 5: The AI-specific incidents, and what you may log

    A normal runbook covers "the service is down". These are the incidents it
    misses.

    | Incident | How you find out | First move |
    | --- | --- | --- |
    | **Silent quality regression** | The eval score, if you have it. Otherwise a user, eventually | Diff what changed: prompt, model version, retrieval corpus |
    | **Vendor swapped the model** | Behaviour changes with no deploy of yours | Pin the version. Then re-run the harness |
    | **Prompt injection in the wild** | An output check fires, or a user reports something strange | Pull the input, add it to your injection regression set |
    | **The model committed the firm** | Legal, or a screenshot on social media | Preserve the transcript first. Then find out whether it was ever true |
    | **Cost spike** | The bill, or a cost-per-request alert | Find the loop. Look for a retry loop or an agent that will not stop |
    | **Usage spike** | Latency, then errors, then a queue | Rate limit before you scale — scaling a broken thing costs more |
    | **Corpus poisoned** | Answers confidently cite something wrong | Find the document. Indirect injection, in production |

    ### Four of those have public write-ups. Take them with you.

    Your risk team may already track some of these. In that conversation, an
    incident someone else documented is evidence you can point to.

    | Row | Documented case |
    | --- | --- |
    | Vendor swapped the model | Chen, Zaharia & Zou, *How Is ChatGPT's Behavior Changing over Time?* (arXiv:2307.09009) — the same service, same version string, **84% → 51%** on one task between March and June. |
    | Prompt injection in the wild | Slack AI exfiltration (PromptArmor, Aug 2024); EchoLeak, CVE-2025-32711, Microsoft 365 Copilot, zero-click (Jun 2025). |
    | Corpus poisoned | The same Slack AI case — the injection arrives in content the assistant was *supposed* to read. |
    | The model committed the firm | *Moffatt v. Air Canada*, BC Civil Resolution Tribunal, 2024: the airline was held liable for what its chatbot said about a fare policy, having argued the chatbot was responsible for its own statements. Also the Chevrolet dealership assistant, AI Incident Database #622. |

    **Look hard at the vendor row.** A vendor deprecating or updating a model
    without notice really happens (see the citation above). It is one of the
    strongest operational arguments for open weights: you cannot be surprised
    by a model you host. It is also why Task 2's `gen_ai.response.model`
    matters. It is the column you filter on in Phoenix to see the day the
    answering model changed.

    **The cost spike has no public write-up we could find.** Runaway-agent
    bills are discussed constantly and documented publicly almost never,
    because the evidence is somebody's invoice. Treat that as a gap in the
    public record, not as evidence it is rare. It is also a reason to set up
    your own cost alert before you need it.

    ### The first five minutes

    Same for all of them:

    1. **Is it still happening?** Ongoing and past are different incidents.
    2. **What changed?** Your deploy, their model, the corpus, the traffic.
       Check in that order, because it is usually you.
    3. **Can you stop the bleeding?** Roll back, rate limit, disable a feature.
       **Do this before you understand it.**
    4. **Then** investigate.

    Do step 3 before you know why. Understanding can wait. Stopping cannot.

    ### What you may log

    This is where your data boundaries start to bite.

    Say prompts contain customer data, and your observability platform keeps
    request bodies for 90 days. **You have just created a 90-day copy of
    customer data in a system nobody classified.** That is a finding, and if
    you do not make it, your security team will.
    """)
    return


@app.cell(hide_code=True)
def _(ui):
    ui.diagram("S19_Observability_and_Incident_Response_task5")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The cell below sends one claims question containing a (made-up) claimant's
    name and policy number. It goes through a "gateway" that needs a (made-up)
    key in a header, the way `LLM_EXTRA_HEADERS` reaches a firm's gateway. We
    record the call twice: once with the library's defaults, and once with a
    `TraceConfig` that hides inputs, outputs and invocation parameters.
    """)
    return


@app.cell
def _(
    CFG,
    LiteLLMInstrumentor,
    litellm,
    tracer,
    tracer_provider,
    using_session,
):
    CLAIM_NOTE = "Claimant Jane Roe, policy HM-88-1234, asks: is hail damage to her carport covered?"
    GATEWAY_KEY = "gw-demo-0000-not-a-real-key"
    gateway_kwargs = CFG.without_server_tools(CFG.kwargs())
    gateway_kwargs["extra_headers"] = {**gateway_kwargs.get("extra_headers", {}), "X-Demo-Gateway-Key": GATEWAY_KEY}

    def traced_claim_call(run_id: str, config=None) -> None:
        """One claims call, recorded under `config`. The default recording is restored either way.

        The instrumentation patches LiteLLM for the whole process, so the swap
        and the restore live in this one function and never span two cells.
        """
        if config is not None:
            LiteLLMInstrumentor().uninstrument()
            LiteLLMInstrumentor().instrument(tracer_provider=tracer_provider, config=config)
        try:
            with using_session(run_id), tracer.start_as_current_span("request", attributes={"question_len": len(CLAIM_NOTE)}):
                litellm.completion(**gateway_kwargs, timeout=600,
                           messages=[{"role": "user", "content": CLAIM_NOTE}])
        finally:
            if config is not None:
                LiteLLMInstrumentor().uninstrument()
                LiteLLMInstrumentor().instrument(tracer_provider=tracer_provider)

    return GATEWAY_KEY, traced_claim_call


@app.cell
def _(mo):
    redact_button = mo.ui.run_button(label="Record one claims call twice: default, then redacted")
    redact_button
    return (redact_button,)


@app.cell
def _(
    GATEWAY_KEY,
    TraceConfig,
    mo,
    read_spans,
    redact_button,
    traced_claim_call,
    ui,
    uuid,
):
    mo.stop(not redact_button.value, mo.md("*Press to see what a default trace keeps.*"))

    redact_run = f"redact-{uuid.uuid4().hex[:8]}"
    traced_claim_call(f"{redact_run}-default")
    traced_claim_call(f"{redact_run}-redacted",
                      TraceConfig(hide_inputs=True, hide_outputs=True, hide_llm_invocation_parameters=True))

    recorded_by = {
        label: next(stored_span["attributes"] for stored_span in read_spans(f"{redact_run}-{label}", expected=2)
                    if stored_span["span_kind"] == "LLM")
        for label in ("default", "redacted")
    }
    FIELDS = ["input.value", "output.value", "llm.invocation_parameters",
              "llm.token_count.total", "llm.model_name"]
    ui.table(
        [{"attribute": field,
          **{label: str(recorded_by[label].get(field, "— not recorded"))[:60] for label in recorded_by},
          **{f"key in {label}?": GATEWAY_KEY in str(recorded_by[label].get(field, "")) for label in recorded_by}}
         for field in FIELDS],
        title="One call, recorded twice: what a trace keeps by default",
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Read the default column first. **The library's default trace holds the
    claimant's name and policy number, the model's answer, and the gateway key
    in plain text.** The key rides in `llm.invocation_parameters`, because the
    instrumentation records every argument you passed to `completion()`, and
    `extra_headers` is one of them. Nobody decided to log a credential. The
    default did.

    The redacted column keeps what you need to operate: the token count, the
    model name, the latency on the span. The request span still carries
    `question_len` instead of the question. You can still notice "answers got
    worse for long questions" without keeping the questions. Log the shape,
    not the content: enough to debug, not enough to leak.

    > 🏢 **In the enterprise.** If your `.env` sets `LLM_EXTRA_HEADERS` for a
    > gateway, every model call this notebook traced has that header in it.
    > Here it sits in a temporary directory that is gone when the notebook
    > stops. On a shared Phoenix, or a vendor's trace store with 90-day
    > retention, it is a credential in a database nobody classified. Set
    > `TraceConfig` (or the `OPENINFERENCE_HIDE_*` environment variables)
    > **before** the first trace leaves your laptop, not after the security
    > review finds it.

    **When you really need the content to debug**, keep it in a separate,
    short-retention, access-controlled store, away from your general log. Set
    that up with the person who owns data classification at your firm.

    ---
    ### 🧑‍🤝‍🧑 Discuss: your first moves and your logging rule

    Pick the two incidents in the table most likely for your app. What is the
    first move for each, and who makes it? Then: given your data boundaries,
    which of the default trace's fields may you keep, and which does your
    `TraceConfig` hide? What you may log is the third *what it takes to run
    this* line the challenge asks for.

    ---
    ## 🏗️ By the End of the Sesh

    The code you saw at the start, now that every line of it has been
    unrolled (`read_spans` and `four_metrics` are in the cell between them):

    ```python
    import os
    import tempfile

    # Before the import: Phoenix creates its working directory as it loads.
    os.environ.setdefault("PHOENIX_WORKING_DIR", tempfile.mkdtemp(prefix="phoenix-"))

    import phoenix as px
    from openinference.instrumentation import TraceConfig, using_session
    from openinference.instrumentation.litellm import LiteLLMInstrumentor
    from phoenix.client import Client
    from phoenix.otel import register

    def _phoenix():
        # this kernel's Phoenix, else one already running (`uv run phoenix serve`), else start one
        import urllib.request
        from types import SimpleNamespace
        if (live := px.active_session()) is not None:
            return live
        url = (os.environ.get("PHOENIX_COLLECTOR_ENDPOINT")
               or f"http://127.0.0.1:{os.environ.get('PHOENIX_PORT', '6006')}").rstrip("/")
        try:
            urllib.request.urlopen(f"{url}/arize_phoenix_version", timeout=2)
            return SimpleNamespace(url=url, external=True)   # attach; only .url is used below
        except Exception:
            pass
        try:
            return px.launch_app(use_temp_dir=True)
        except RuntimeError:   # Phoenix gives itself 5 s to boot; slow Windows first starts miss it
            return None

    phoenix_app = _phoenix()
    mo.stop(phoenix_app is None, mo.md(
        "**Phoenix did not start in time.** Run it as its own process in a terminal from the repo"
        " root, `uv run phoenix serve`, leave it running, and re-run this cell: it attaches to"
        " `http://127.0.0.1:6006`. If a port is taken, set `PHOENIX_PORT` and `PHOENIX_GRPC_PORT`"
        " in `.env`."))

    PROJECT = "claims-assistant"
    tracer_provider = register(endpoint=f"{phoenix_app.url.rstrip('/')}/v1/traces",
                               project_name=PROJECT, batch=True, verbose=False)
    LiteLLMInstrumentor().instrument(tracer_provider=tracer_provider)
    tracer = tracer_provider.get_tracer("claims-assistant")
    phoenix_client = Client(base_url=phoenix_app.url)
    print(f"✅ Phoenix at {phoenix_app.url} — tracing every model call to {CFG.llm_model}")
    ```

    ```python
    mo.stop(not sesh_button.value, mo.md("*Press to send three questions through the traced assistant.*"))

    sesh_run = f"sesh-{uuid.uuid4().hex[:8]}"
    with using_session(sesh_run):
        for sesh_question in ["Which clause covers hail damage to a carport?",
                              "Who approves a claim over 50,000?",
                              "What is the first-contact SLA for a new claim?"]:
            with tracer.start_as_current_span("request", attributes={"user.id": "a.patel"}):
                litellm.completion(**CFG.without_server_tools(CFG.kwargs()), timeout=600,
                           messages=[{"role": "system", "content": "Answer claims handlers in two sentences."},
                                     {"role": "user", "content": sesh_question}])

    ui.table([four_metrics(read_spans(sesh_run, expected=6))],
             title=f"Three requests, read back from Phoenix — the trees are at {phoenix_app.url}")
    ```

    - `launch_app`, `register` and `start_as_current_span` are the trace
      store, the wiring and the span (Task 1).
    - `LiteLLMInstrumentor` turns every model call into a span with
      conventional names, minus the one name it leaves out (Task 2).
    - `four_metrics` reads three of the four metrics off stored spans. You
      build the fourth, and the detector on it (Task 3).
    - `using_session` lets a load test read back its own latency (Task 4).
    - `TraceConfig` decides what the instrumentation records about your users
      and your credentials (Task 5).

    ---
    ## 🏭 What we Built vs. What's in Production

    | Component | What We Built | What Production Looks Like |
    | --- | --- | --- |
    | Trace store | Phoenix in the notebook, SQLite in a temp dir | `phoenix serve` (or its container) on PostgreSQL, behind auth, with a retention policy and `PHOENIX_TELEMETRY_ENABLED=false` (the served UI loads a usage pixel from `scarf.sh` by default) — or your firm's OpenTelemetry collector feeding whichever backend it already runs |
    | Spans | `start_as_current_span` around each request, exported in batches | The same, plus sampling, so the trace volume does not cost more than the model |
    | Model calls | `LiteLLMInstrumentor`, defaults | The same instrumentor with `TraceConfig` set from your data-classification rules, and `gen_ai.response.model` on every request |
    | Metrics and alerting | A table computed from stored spans | Prometheus and Grafana, or your cloud's equivalent, with alert routing and an on-call rotation. That is its own discipline: if it is your job, Abi's course on it is the recommended next step |
    | Drift detection | Mean-and-stdev on a simulated week | The same, per slice, with seasonality handled |
    | The fourth metric | A column that says nobody scored these | A continuous sample of live traffic through your eval harness, stored as evaluations on the spans |
    | Load | Up to eight concurrent callers, a few dozen requests | A load test in CI against a staging endpoint, and a rate limit set from its saturation point |
    | Redaction | `TraceConfig` on one call | A DLP policy, enforced at the collector, audited |

    ---
    ## 👋 Conclusion

    Look at what you built!

    - You traced a request with OpenTelemetry and read the tree back from
      Phoenix.
    - You instrumented every model call in one line, and found the one name
      the instrumentation leaves out: what actually answered.
    - A trace store gave you three of the four metrics for free. The fourth,
      whether the answers are still right, is the only one that sees a silent
      regression. The detector on it has a lag, and you now say it out loud.
    - The load test found where your endpoint stops buying throughput.
      Nothing failed while the experience got worse.
    - The library's default trace kept the claimant's name and a gateway key
      until one `TraceConfig` said otherwise.

    Ingrid's plan for the handover review has a line for each reader. The
    on-call lead gets the concurrency the assistant holds, the first move for
    each incident, and what the traces may contain. The claims operations
    director gets a sampled eval score, and *"we would notice a 20-point drop
    within about two days."* Now write your own incident plan into
    `use_case/ecosystem.md`:

    - What are the four metrics **for your app**, with real thresholds?
    - Who gets told, and how?
    - What is the first move for each of the incidents above?
    - What may you log, given your data boundaries?

    Now build 🏗️, ship 🚢, and share 📤
    [this week's challenge](../challenge/README.md).

    ---
    ## 📖 Official Documentation

    | Tool | Used here for | Docs |
    | --- | --- | --- |
    | Arize Phoenix | `px.launch_app`, the trace UI, and `phoenix serve` for production | [arize.com/docs/phoenix](https://arize.com/docs/phoenix) |
    | Phoenix tracing setup | `phoenix.otel.register`, projects, batching | [arize.com — set up tracing](https://arize.com/docs/phoenix/tracing/how-to-tracing/setup-tracing) |
    | Phoenix LiteLLM integration | `LiteLLMInstrumentor` | [arize.com — LiteLLM tracing](https://arize.com/docs/phoenix/integrations/llm-providers/litellm/litellm-tracing) |
    | Phoenix sessions | `using_session`, grouping spans by `session.id` | [arize.com — sessions](https://arize.com/docs/phoenix/tracing/how-to-tracing/setup-tracing/setup-sessions) |
    | Phoenix masking | `TraceConfig` and the `OPENINFERENCE_HIDE_*` variables | [arize.com — mask span attributes](https://arize.com/docs/phoenix/tracing/how-to-tracing/advanced/masking-span-attributes) |
    | Phoenix client | `Client().spans.get_spans`, reading spans back | [arize.com — arize-phoenix-client](https://arize.com/docs/phoenix/sdk-api-reference/python/arize-phoenix-client) |
    | OpenInference | the `llm.*` attribute names Phoenix reads | [github.com/Arize-ai/openinference — semantic conventions](https://github.com/Arize-ai/openinference/blob/main/spec/semantic_conventions.md) |
    | OpenTelemetry Python | `start_as_current_span`, status, exception events | [opentelemetry.io — Python](https://opentelemetry.io/docs/languages/python/) |
    | OpenTelemetry GenAI conventions | the `gen_ai.*` names, including `gen_ai.response.model` | [opentelemetry.io — GenAI semantic conventions](https://opentelemetry.io/docs/specs/semconv/gen-ai/) |
    | LiteLLM | `litellm.completion()` against your configured model | [docs.litellm.ai](https://docs.litellm.ai/) |
    | numpy | percentiles, the simulated week, the drift detector | [numpy.org/doc](https://numpy.org/doc/stable/) |
    """)
    return


if __name__ == "__main__":
    app.run()
