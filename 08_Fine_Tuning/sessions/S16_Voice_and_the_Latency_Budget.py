# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "marimo==0.23.16",
#     "python-dotenv>=1.2",
#     "litellm>=1.90",
#     "numpy>=2.0",
# ]
# ///

import marimo

__generated_with = "0.23.16"
app = marimo.App(width="medium", app_title="Voice and the Latency Budget")


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Session 16: Voice and the Latency Budget

    ## 👋 Introduction

    Speech-to-text (STT) works. Text-to-speech (TTS) works. The model in the
    middle is the one you already have. So a voice agent is not a new kind of
    application; it's your text endpoint wrapped in two audio calls.

    **Where you end up:** voice is a *latency* problem, and one number decides
    whether it's usable: **time to the first sentence**, measured against a
    budget of roughly **800 ms**. The levers that move that number are not
    equal. Which model, and whether it thinks before it speaks, are worth
    *seconds*; streaming and silence detection are worth *hundreds of
    milliseconds*. By the end of this session you will have measured your own
    model's number, know which lever to pull, and have a state machine that
    handles being interrupted.

    **You will be able to:**

    - say what a voice agent is made of, and which part of it is already yours
    - write a latency budget and defend the number at the top of it
    - measure your model's time to first sentence, not its time to full answer
    - rank the four levers by how much they actually move, and say why
      fine-tuning is a latency decision for voice
    - handle barge-in with an explicit state machine, and say where that
      machine sits next to the newest full-duplex models

    **Key concepts you will see in code:** streaming, time to first token and
    time to first sentence, prefill, a latency budget, voice activity detection,
    barge-in, and a turn state machine.

    **The takeaway:** start from the number your users can tolerate, measure
    what your model spends of it, and pick the lever that closes the gap.
    Engineering around a model you already picked won't close a 15-second gap.

    ## 💼 Business Case Study

    Dana's ticket router from S15 works, and the service desk wants to put it
    on the phone: callers describe the problem out loud, the system triages it
    and reads the next step back. The first prototype took a hosted model,
    bolted on speech-to-text and text-to-speech, and demoed fine. Three people
    came back from the pilot:

    | Who | What they said | What it means for the build |
    | --- | --- | --- |
    | **The service-desk manager** | *"Callers hang up during the pause. It sounds broken, even when the answer is right."* | A budget in milliseconds, measured to the first word spoken, not to the full answer |
    | **Finance** | *"We're billed per minute of call, and the model spends ten seconds thinking before it says hello."* | The time before the first sentence is the cost, so the model's configuration is a Finance decision |
    | **The service-desk platform team** | *"Same guardrails and evals as the text router. And we can't add a second of judge latency to every turn."* | The guardrail ladder from S12 still applies, but only the rungs that cost microseconds |

    Each task below moves Dana closer to what they asked for. Your company will
    have its own three people, and the same reasoning applies.

    ## 📜 Table of Contents

    - 🏗️ By the End of the Sesh
    - ✅ Task 1: Three calls
    - ✅ Task 2: The budget
    - 🧑‍🤝‍🧑 Discuss: ❓ Question #1
    - ✅ Task 3: Measure the middle
    - ✅ Task 4: The levers, in order of how much they move
    - 🧑‍🤝‍🧑 Discuss: ❓ Question #2
    - ✅ Task 5: Barge-in, and the interaction model it belongs to
    - 🧑‍🤝‍🧑 Discuss: ❓ Question #3
    - ✅ Task 6: What voice changes about everything else
    - 🏭 What we Built vs. What's in Production
    - 👋 Conclusion
    - 📖 Official Documentation

    ---
    ## 🧑‍💻 Setup

    This session needs a model to time. It uses the one configured in your
    `.env` (`LLM_MODEL`), through LiteLLM, the same way every earlier session
    did. Nothing else: no microphone, no audio libraries. The audio stages are
    represented by their *timings*, because those are what the budget is made
    of.
    """)
    return


@app.cell
def _(mo):
    import re
    import statistics
    import sys
    import time
    from pathlib import Path

    from litellm import completion

    sys.path.insert(0, str(Path(mo.notebook_dir()).parent.parent))
    from helpers import nb, ui

    CFG = nb.bootstrap()
    print(f"✅ {CFG}")
    return CFG, completion, re, statistics, time, ui


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## 🏗️ By the End of the Sesh

    Here is the whole job in one cell: stream one turn from your model, stop the
    clock at the first sentence, and compare it with the budget. Everything
    below unpacks one part of this.
    """)
    return


@app.cell
def _(mo):
    sesh_button = mo.ui.run_button(label="Time one turn to its first sentence")
    sesh_button
    return (sesh_button,)


@app.cell
def _(CFG, THRESHOLD_MS, completion, mo, re, sesh_button, time):
    mo.stop(not sesh_button.value, mo.md("*Click above. One streamed call.*"))

    sesh_started = time.perf_counter()
    sesh_text = ''
    for sesh_chunk in completion(**CFG.kwargs(), stream=True, timeout=600, messages=[
        {"role": "system", "content": "Answer in at most 3 short sentences."},
        {"role": "user", "content": "A customer asks why their shipment is late."},
    ]):
        sesh_text += getattr(sesh_chunk.choices[0].delta, "content", None) or ''
        if re.search(r"[.!?]", sesh_text):   # speech could start here
            break
    sesh_ms = (time.perf_counter() - sesh_started) * 1000

    mo.md(f"First sentence after **{sesh_ms:,.0f} ms** "
          f"({'inside' if sesh_ms < THRESHOLD_MS else 'over'} an {THRESHOLD_MS} ms budget, "
          f"before any audio stage is counted): *{sesh_text.strip()}*")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## ✅ Task 1: Three calls

    ```
    microphone → [ STT ] → text → [ LLM ] → text → [ TTS ] → speaker
    ```

    That's the whole architecture. The rest of this session is engineering to
    hide the delay it introduces.
    """)
    return


@app.cell(hide_code=True)
def _(ui):
    ui.diagram("S16_Voice_and_the_Latency_Budget_task1")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The cell below is the architecture as three function calls. `transcribe`
    and `synthesise` stand in for an STT and a TTS provider; they take and
    return the same types the real ones do. Look at the middle line. **Any text
    endpoint is already the middle of a voice agent.** Voice changes what wraps
    your application, not the application.
    """)
    return


@app.cell
def _():
    def transcribe(audio: bytes) -> str:
        """Stands in for a speech-to-text call: audio in, text out."""
        return audio.decode()

    def synthesise(text: str) -> bytes:
        """Stands in for a text-to-speech call: text in, audio out."""
        return text.encode()

    def voice_turn(audio: bytes, answer) -> bytes:
        text = transcribe(audio)       # STT
        reply = answer(text)           # your app, unchanged
        return synthesise(reply)       # TTS

    # Your existing application is `answer`. Here it is a one-line stand-in.
    spoken = voice_turn(b"why is my shipment late", lambda text: f"You asked: {text}.")
    print(spoken.decode())
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## ✅ Task 2: The budget

    Human conversation has a turn-taking gap of roughly **200 ms**. That number
    is measured across ten languages, and it is remarkably stable:

    > Stivers et al., *Universals and cultural variation in turn-taking in
    > conversation*, PNAS 106(26):10587–10592, 2009. doi:10.1073/pnas.0903616106

    The next two numbers are **working figures, not research findings**. Say so
    when you quote them, because someone will ask:

    - Past about **800 ms**, people start to think something is wrong.
    - Past **1.5 s**, they interrupt or repeat themselves.

    They are in the right region, but they aren't a citation. The number that
    matters is your own anyway. A phone agent taking an order and one reading a
    policy back have different budgets. Replace the `800` below with a figure
    you can defend to whoever owns the product.
    """)
    return


@app.cell(hide_code=True)
def _(ui):
    ui.diagram("S16_Voice_and_the_Latency_Budget_task2")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The cell below writes the budget down. `THRESHOLD_MS` is the number at the
    top. `NON_MODEL_STAGES` is everything in the pipeline *except* the model,
    each with two timings: **naive**, where each stage waits for the previous
    one to finish completely, and **streamed**, where each stage starts on the
    first piece it receives. The model's rows are deliberately absent: you
    measure those in Task 3, because they are the ones that decide the outcome.
    The three figures are representative placeholders. Replace them with your
    provider's measurements; they vary enormously by vendor and by device.
    """)
    return


@app.cell
def _(ui):
    THRESHOLD_MS = 800          # past this, people think something is wrong

    NON_MODEL_STAGES = {        # representative; measure your own provider's
        "silence detection": {"naive": 700, "streamed": 200},
        "speech to text": {"naive": 500, "streamed": 100},
        "text to speech": {"naive": 800, "streamed": 150},
    }

    ui.table(
        [{"stage": stage, "naive (ms)": timings["naive"], "streamed (ms)": timings["streamed"]}
         for stage, timings in NON_MODEL_STAGES.items()]
        + [{"stage": "everything except the model",
            "naive (ms)": sum(timings["naive"] for timings in NON_MODEL_STAGES.values()),
            "streamed (ms)": sum(timings["streamed"] for timings in NON_MODEL_STAGES.values())}],
        title="The parts that are not your model (representative — measure yours)",
    )
    return NON_MODEL_STAGES, THRESHOLD_MS


@app.cell(hide_code=True)
def _(NON_MODEL_STAGES, THRESHOLD_MS, mo):
    AUDIO_MS = sum(timings["streamed"] for timings in NON_MODEL_STAGES.values())
    mo.md(
        f"Streamed, the audio stages cost about **{AUDIO_MS} ms** of your "
        f"**{THRESHOLD_MS} ms** budget. Whatever is left, **{THRESHOLD_MS - AUDIO_MS} ms**, "
        f"is what the model may spend before it produces its first sentence. "
        f"Naive, the audio stages alone are "
        f"**{sum(timings['naive'] for timings in NON_MODEL_STAGES.values())} ms**: over budget "
        f"before the model has said a word.\n\n"
        f"That remainder drives everything in this notebook. Do you know yours?"
    )
    return (AUDIO_MS,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ### 🧑‍🤝‍🧑 Discuss: ❓ Question #1

    Dana's manager says *"callers hang up during the pause."* What is the number
    at the top of Dana's budget, and how would you find it out rather than
    guess it? Name one voice product you use where 800 ms would be too slow,
    and one where two seconds would be fine. One to three sentences.

    **Answer:**
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## ✅ Task 3: Measure the middle

    We time **the first sentence**, not the whole answer. That is when speech
    can start, and it's the only model latency a voice budget cares about. The
    measurement is simple: stream the reply and watch for the first `.`, `?`
    or `!`.
    """)
    return


@app.cell(hide_code=True)
def _(ui):
    ui.diagram("S16_Voice_and_the_Latency_Budget_task3")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **The timer (code hidden, open it if you're curious).** `time_one_turn()`
    starts a clock, streams one reply with `stream=True`, and records three
    moments: the first token (anything at all arrived), the **first sentence**
    (the text so far contains `.`, `?` or `!`), and the end. It returns all
    three in seconds plus the text. A reply with no sentence-ending punctuation
    counts its end as its first sentence, because it would have to be spoken in
    full.
    """)
    return


@app.cell(hide_code=True)
def _(CFG, completion, re, time):
    SENTENCE_END = re.compile(r"[.!?]")
    TURN_MESSAGES = [
        {"role": "system", "content": "Answer in at most 3 short sentences."},
        {"role": "user", "content": "A customer asks why their shipment is late."},
    ]

    def time_one_turn(messages=TURN_MESSAGES) -> tuple[float, float, float, str]:
        """Stream a turn, timing first token, first sentence, and completion."""
        started = time.perf_counter()
        first_token = first_sentence = None
        text = ""
        for chunk in completion(**CFG.kwargs(), messages=messages, stream=True, timeout=600):
            piece = getattr(chunk.choices[0].delta, "content", None) or ""
            if not piece:
                continue
            if first_token is None:
                first_token = time.perf_counter() - started
            text += piece
            if first_sentence is None and SENTENCE_END.search(text):
                first_sentence = time.perf_counter() - started
        done = time.perf_counter() - started
        return first_token or done, first_sentence or done, done, text

    return (time_one_turn,)


@app.cell
def _(mo):
    run_latency = mo.ui.run_button(label="Measure my model's voice latency (3 turns)")
    mo.md(f"Three streamed calls against your configured model. {run_latency}")
    return (run_latency,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **The run.** Three turns, then the median of each moment, so one slow call
    doesn't set your number. The table is the three moments; the sentence under
    it adds the audio stages from Task 2 and compares the total with the
    budget. *What streaming saved you* is the gap between the first sentence
    and the full answer: the part of the reply the caller hears while the
    model is still writing it.
    """)
    return


@app.cell
def _(
    AUDIO_MS,
    CFG,
    THRESHOLD_MS,
    mo,
    run_latency,
    statistics,
    time_one_turn,
    ui,
):
    mo.stop(not run_latency.value,
            mo.md("*Press to time your own model. Three streamed turns, about a minute.*"))

    runs = [time_one_turn() for _ in ui.track(range(3), label="Timing your model")]
    median_ms = lambda index: statistics.median(run[index] for run in runs) * 1000

    MODEL_FIRST_SENTENCE_MS = median_ms(1)
    total_ms = MODEL_FIRST_SENTENCE_MS + AUDIO_MS

    mo.vstack([
        ui.table(
            [{"measurement": "time to first token", "ms": f"{median_ms(0):,.0f}"},
             {"measurement": "time to FIRST SENTENCE — speech starts here",
              "ms": f"{MODEL_FIRST_SENTENCE_MS:,.0f}"},
             {"measurement": "time to full answer", "ms": f"{median_ms(2):,.0f}"},
             {"measurement": "what streaming saved you",
              "ms": f"{median_ms(2) - MODEL_FIRST_SENTENCE_MS:,.0f}"}],
            title=f"Your model, median of 3 — {CFG}",
        ),
        mo.md(
            f"**Your turn costs about {total_ms:,.0f} ms to first sound** "
            f"({MODEL_FIRST_SENTENCE_MS:,.0f} model + {AUDIO_MS} audio), against a "
            f"{THRESHOLD_MS} ms threshold — "
            + (f"**{total_ms / THRESHOLD_MS:.1f}× over.**" if total_ms > THRESHOLD_MS
               else f"**inside it**, with {THRESHOLD_MS - total_ms:,.0f} ms to spare.")
            + f"\n\nSample reply: *{runs[0][3][:120].strip()}…*"
        ),
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## ✅ Task 4: The levers, in order of how much they move

    Your number above is one configuration. Here are three more from a
    **reference run**: same prompt, same three-sentence instruction, median of
    five streamed turns, time to first sentence. *(Transcribed from one
    session. No cell in this notebook produces them. Trust the cell that
    produced yours, above. Point it at a second configuration and you can
    rebuild this table for your own stack in about ten minutes.)*

    | Configuration | First sentence | vs 800 ms |
    | --- | ---: | --- |
    | Qwen3.6-35B-A3B, Q8 GGUF on llama.cpp, local, **thinking on** | 15,307 ms | 19× over |
    | DeepSeek-V4-Flash on vLLM, remote, unquantised, **thinking on** | 2,591 ms | 3× over |
    | The **same local model**, thinking **off** | **342 ms** | **inside** |

    <sub>One machine, one afternoon. Your milliseconds will not match these. The
    <em>ordering</em> is what holds up.</sub>

    Look at the gaps between rows, not the raw numbers.
    """)
    return


@app.cell(hide_code=True)
def _(ui):
    ui.diagram("S16_Voice_and_the_Latency_Budget_task4")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **1. What the model does before it speaks: ~15,000 ms.** Same weights, same
    server, same hardware, same prompt, one flag. Do the division from the
    table: thinking accounts for about **98 %** of that configuration's latency.
    A model that reasons before answering can't fit in a voice turn, however
    good its answers are.

    **2. The serving stack and model: ~12,000 ms.** Check the direction. The
    **remote** model was 6× *faster* than the local one. The network hop is
    noise next to model size, quantisation, and the runtime serving it. "Local
    is faster because there's no network" is a guess, and here it was wrong.

    **3. Streaming and pipelining: a few hundred ms.** Worth having. In that
    same reference run it was roughly constant across both stacks, because it
    saves you the tail of the answer, and the tail doesn't get longer when the
    model gets slower. As a *percentage* it looks like 4 % or 16 % depending on
    how slow everything else is, so percentages mislead here. Measure it in
    milliseconds, on your own stack.

    **4. Cutting silence detection: a few hundred ms.** The cheapest thing on
    the list.

    > **You choose your way into a voice budget.** Levers 1 and 2 are two orders
    > of magnitude larger than levers 3 and 4. Both are decisions about *which
    > model, configured how*. Engineering around a model you already picked
    > won't close that gap.

    ### Which is where fine-tuning comes in

    A small model fine-tuned to match your prompted large one **on your narrow
    task** is lever 2, applied on purpose. **For voice, fine-tuning is about
    latency, not quality.** That makes voice a strong argument for fine-tuning,
    and it is the reason S15 and S16 share a week.

    It also explains why "just cap the output" doesn't work. Shorter answers
    are not faster answers when the time goes somewhere other than the answer.

    ### The part of that you can measure right now

    You can put a number on one way fine-tuning buys latency, without training
    anything. **Fine-tuning moves your instructions out of the prompt and into
    the weights.** The format rules, the tone, the worked examples, the "always
    reply in at most three sentences": all of that is tokens you send, and the
    server reads them *before* it can emit anything. Reading them is called
    **prefill**.

    So we time the same turn twice: once with a realistic instruction block in
    front of it, once with almost nothing. The gap is the prefill you would
    stop paying for. It's an **upper bound** on what fine-tuning can save you
    here, and it costs a few model calls to find out, not an afternoon of
    training.

    **The two prompts (code hidden).** `LONG_PROMPT` is a deliberately ordinary
    instruction block: format, tone, a refusal rule and three worked examples,
    about 1,100 characters, which is *smaller* than most production prompts.
    `SHORT_PROMPT` is one line. Same question after each.
    """)
    return


@app.cell(hide_code=True)
def _():
    LONG_PROMPT = (
        "You are a support voice assistant for a logistics company.\n"
        "Answer in at most three short sentences. Never use bullet points, "
        "markdown, emoji, or headings, because your reply is spoken aloud.\n"
        "Always acknowledge the customer's problem before explaining anything.\n"
        "Never promise a delivery date you have not been given. If you do not "
        "know, say you will check and hand over to a person.\n"
        "Never mention internal system names, ticket numbers, or staff names.\n"
        "Use plain words. Say 'delayed', not 'experiencing a service exception'.\n"
        "\nExample:\n"
        "Customer: where is my parcel?\n"
        "You: I'm sorry it hasn't arrived. It's still in transit at the moment. "
        "Let me check the latest scan and come back to you.\n"
        "\nExample:\n"
        "Customer: this is the third time this has happened.\n"
        "You: I understand, and that's genuinely frustrating. I can see the "
        "history on your account. Let me get someone to look at the pattern.\n"
        "\nExample:\n"
        "Customer: can you guarantee it arrives tomorrow?\n"
        "You: I can't promise a date I haven't been given. I'll check what the "
        "carrier is showing and let you know what's realistic.\n"
    )
    SHORT_PROMPT = "Answer in at most 3 short sentences."
    QUESTION = "A customer asks why their shipment is late."
    return LONG_PROMPT, QUESTION, SHORT_PROMPT


@app.cell
def _(mo):
    run_prefill = mo.ui.run_button(label="Time a long prompt against a short one")
    mo.md(f"Six streamed turns — three each way, same model, same question. {run_prefill}")
    return (run_prefill,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **The measurement (code hidden).** Six turns through the same
    `time_one_turn` from Task 3: three with `LONG_PROMPT` as the system
    message, three with `SHORT_PROMPT`. Median first-sentence time for each.
    The difference is what the instruction block costs you per turn, and the
    sentence under the table says what to make of it: if the long prompt was
    slower, that gap is the *ceiling* on what fine-tuning can save; if it
    wasn't, your time is going to decode, not prefill, and shortening the
    prompt is the wrong lever.
    """)
    return


@app.cell(hide_code=True)
def _(
    CFG,
    LONG_PROMPT,
    QUESTION,
    SHORT_PROMPT,
    mo,
    run_prefill,
    statistics,
    time_one_turn,
    ui,
):
    mo.stop(not run_prefill.value, mo.md("*Press to measure your own prefill cost.*"))

    def first_sentence_ms(system: str) -> float:
        messages = [{"role": "system", "content": system}, {"role": "user", "content": QUESTION}]
        return time_one_turn(messages)[1] * 1000

    prefill_rows = [
        (label, first_sentence_ms(system))
        for label, system in ui.track(
            [("instructions in the prompt", LONG_PROMPT)] * 3
            + [("instructions in the weights", SHORT_PROMPT)] * 3,
            label="Timing prefill, six turns")
    ]
    long_ms = statistics.median(ms for label, ms in prefill_rows if "prompt" in label)
    short_ms = statistics.median(ms for label, ms in prefill_rows if "weights" in label)

    mo.vstack([
        ui.table(
            [{"system prompt": "long — rules, tone, 3 examples", "characters": f"{len(LONG_PROMPT):,}",
              "first sentence (median of 3)": f"{long_ms:,.0f} ms"},
             {"system prompt": "short — one line", "characters": f"{len(SHORT_PROMPT):,}",
              "first sentence (median of 3)": f"{short_ms:,.0f} ms"}],
            title=f"What your instructions cost you, per turn — {CFG}",
        ),
        mo.md(
            f"**Difference: {long_ms - short_ms:,.0f} ms per turn**, for "
            f"{len(LONG_PROMPT) - len(SHORT_PROMPT):,} characters of instruction.\n\n"
            + ("That is the ceiling on what moving those instructions into the weights could "
               "buy you here — **and it is a ceiling, not a result.** The short-prompt run is "
               "not a fine-tuned model; it is the same model with the rules deleted, so it is "
               "faster *and* worse. Fine-tuning is the attempt to keep the speed and get the "
               "behaviour back. If the gap above is small, that attempt is not worth making "
               "and you have just saved yourself a week."
               if long_ms > short_ms else
               "**The long prompt was not slower on this stack.** That is a real result and it "
               "points somewhere useful: your latency is going to decode, not prefill, so "
               "shortening the prompt — by fine-tuning or otherwise — is the wrong lever. Look "
               "at the model and the serving stack instead.")
        ),
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ### 🧑‍🤝‍🧑 Discuss: ❓ Question #2

    Your Task 3 number came back over budget. Which lever do you reach for
    *first*, and what one measurement tells you whether it was the right one?
    If your model has a thinking mode, say what you would check on your eval
    harness after turning it off. One to three sentences.

    **Answer:**
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## ✅ Task 5: Barge-in, and the interaction model it belongs to

    This is what separates a demo from a product.

    People interrupt. They start talking before you've finished, because that's
    how conversation works. A system that keeps talking over them feels wrong
    straight away. **Barge-in** means three things: while speaking, keep
    listening; on detecting speech, **stop the audio immediately** and discard
    the rest of the reply; start a new turn.

    Where that logic lives is a design decision, and it's worth naming the
    options. In May 2026 Thinking Machines Lab published a post on
    [*Interaction Models*](https://thinkingmachines.ai/blog/interaction-models)
    that draws the line clearly:

    - **Turn-based, with a harness.** The model you have today reads a finished
      utterance and writes a finished reply. Everything conversational
      (deciding the caller has stopped, noticing they've started again, cutting
      the audio) is done by components *around* it: voice activity detection
      (VAD), STT, TTS and a piece of code that decides whose turn it is. The
      post's phrase for this is bolting on interactivity with a harness, and it
      notes the harness is built from parts less intelligent than the model.
    - **Time-aligned micro-turns.** The model itself consumes a continuous input
      stream and produces a continuous output stream, chopped into
      **200 ms micro-turns**, so silence, overlap and interruption stay *in its
      context*. It can interrupt, back-channel ("mm-hm") and start answering
      before you finish, because it never stopped listening. Audio full-duplex
      models (Moshi and its successors) work this way too, though the post
      describes them as smaller and tuned for latency over intelligence.

    The post's claim is that interactivity has to live in the model to scale
    with it. Its own benchmark, FD-bench, measures turn-taking latency (the gap
    between the user's turn and the model's) at **0.40 s** for its micro-turn
    model against **0.57–2.14 s** for the hosted realtime APIs it compares
    with. Vendor-run numbers, but they put the state of the art in the same
    region as the 800 ms working figure above.

    **This notebook builds the first kind**, because it's what you can ship
    with the model you already have and the budget you just measured. The
    state machine below *is* the harness. Know what it is, so you know what a
    native model would replace.
    """)
    return


@app.cell(hide_code=True)
def _(ui):
    ui.diagram("S16_Voice_and_the_Latency_Budget_task5")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    `VoiceTurn` is one turn as an explicit state machine with three states:
    `listening`, `thinking`, `speaking`. Four events move it: the caller starts
    speaking, the caller stops, the first sentence of the reply is ready, and
    the reply finishes. `event()` returns the *action* the audio layer must
    take and logs every transition. The one that matters is the first branch:
    `user_speech_start` while `speaking` is barge-in, and its action is to stop
    the audio and throw the rest of the reply away. Every other combination is
    enumerated too, so nothing is left to "it probably won't happen".
    """)
    return


@app.class_definition
class VoiceTurn:
    """State machine for one turn, with interruption handled explicitly."""

    def __init__(self):
        self.state = "listening"
        self.log = []

    def event(self, name: str) -> str:
        """Returns the action to take. Every transition is enumerated."""
        before = self.state

        if name == "user_speech_start":
            if self.state == "speaking":
                self.state = "listening"
                action = "STOP AUDIO, discard pending reply"   # barge-in
            else:
                self.state = "listening"
                action = "capture"
        elif name == "user_speech_end":
            self.state = "thinking"
            action = "transcribe and generate"
        elif name == "first_sentence_ready":
            self.state = "speaking"
            action = "start playback while generation continues"
        elif name == "reply_finished":
            self.state = "listening"
            action = "wait"
        else:
            action = "ignore"

        self.log.append({"event": name, "from": before, "to": self.state,
                         "action": action})
        return action


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The cell below plays seven events through one `VoiceTurn`: a normal turn,
    then the caller interrupting mid-answer, then the turn that follows. Read
    the `action` column.
    """)
    return


@app.cell
def _(ui):
    turn = VoiceTurn()
    for event_name in ["user_speech_start", "user_speech_end", "first_sentence_ready",
                       "user_speech_start",          # interrupts mid-answer
                       "user_speech_end", "first_sentence_ready", "reply_finished"]:
        turn.event(event_name)

    ui.table(turn.log, title="A turn with an interruption")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Row four is barge-in. The user starts talking while the system is
    `speaking`, and the action is to stop immediately, mid-sentence.

    > **The hard part is stopping cleanly.** Audio is buffered in several
    > places: your synthesiser, the transport, and the client's playback
    > buffer. "Stop" has to reach all of them. A system that only stops
    > generating still talks for another second. That second is exactly the
    > kind of thing a native interaction model doesn't have, because there is
    > no separate pipeline for the stop to travel through.

    ---
    ### 🧑‍🤝‍🧑 Discuss: ❓ Question #3

    Suppose a native interaction model like the one in the post arrives next
    quarter at a price Dana can pay. Which parts of this notebook's design
    disappear, and which stay exactly as they are? One to three sentences,
    naming at least one of each.

    **Answer:**
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## ✅ Task 6: What voice changes about everything else

    | What you already have | What voice changes |
    | --- | --- |
    | Your retrieval pipeline | No screen. You cannot show five sources; you must pick one and say it |
    | Your eval harness | Score the transcript, and score the *latency*. A correct slow answer fails |
    | Your guardrails | A judge rung costs a second you do not have. Constrained decoding and rules only |
    | Your memory | Much more important — the user cannot scroll back |

    The guardrail row matters most. **A one-second LLM judge doesn't fit in a
    voice turn**, because your whole budget is 800 ms. Voice pushes you down the
    guardrail ladder to the rungs that cost microseconds. That's where your
    cheap rungs pay off, and it's what Dana's platform team meant.
    """)
    return


@app.cell(hide_code=True)
def _(ui):
    ui.diagram("S16_Voice_and_the_Latency_Budget_task6")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## 🏗️ By the End of the Sesh

    The code from the start, now that we've unpacked every line of it:

    ```python
    sesh_started = time.perf_counter()
    sesh_text = ''
    for sesh_chunk in completion(**CFG.kwargs(), stream=True, timeout=600, messages=[
        {"role": "system", "content": "Answer in at most 3 short sentences."},
        {"role": "user", "content": "A customer asks why their shipment is late."},
    ]):
        sesh_text += getattr(sesh_chunk.choices[0].delta, "content", None) or ''
        if re.search(r"[.!?]", sesh_text):   # speech could start here
            break
    sesh_ms = (time.perf_counter() - sesh_started) * 1000
    ```

    - `completion(...)` is the middle call of Task 1: your text endpoint,
      unchanged.
    - `THRESHOLD_MS` it is compared with is Task 2: the number at the top of
      the budget, minus the audio stages.
    - Stopping at the first `.`, `?` or `!` is Task 3: time to first sentence,
      the only model latency a voice budget cares about.
    - Whether that number is 342 ms or 15,307 ms is Task 4: which model,
      configured how. Everything else is hundreds of milliseconds.
    - The `break` is where Task 5 begins: speech starts here, and from here on
      the caller may interrupt.

    **So, again:** voice is your endpoint plus two audio calls; one number
    decides whether it's usable; and the big levers are the model and its
    configuration, not the plumbing. Start from the number.

    ---
    ## 🏭 What we Built vs. What's in Production

    | Component | What We Built | What Production Looks Like |
    | --- | --- | --- |
    | Budget | One threshold and three placeholder stage timings | Per-stage latency histograms, alerting on p95, a budget signed off by the product owner |
    | Measurement | Three timed turns, median | Continuous measurement in production, where p95 is the number users feel |
    | Turn-taking | A state machine in a class | The same, plus network jitter, reconnects, and partial-audio recovery; or a native interaction model that needs none of it |
    | Barge-in | "Stop audio" as a string | Cancellation propagated through synthesiser, transport, and client buffer |
    | Model | One model, one config | A router: the fast model for the turn, the slow one only when it is worth waiting for |
    | Guardrails | Not in the voice path yet | The microsecond rungs only, measured per turn; the judge runs after the call, not during it |
    | Language | One | Language detection, and per-language voice and STT models |

    ---
    ## 👋 Conclusion

    In this session we:

    - saw that a voice agent is your text endpoint wrapped in two audio calls
    - wrote a latency budget and found what the audio stages leave the model
    - measured your model's time to first sentence, not its time to full answer
    - ranked the levers, and saw that thinking mode and the serving stack are
      worth seconds while streaming and silence detection are worth
      milliseconds
    - built the barge-in state machine, and placed it next to the native
      interaction models that would replace it
    - saw what voice does to retrieval, evals, guardrails and memory

    Dana's three people each got an answer. The manager's *"callers hang up"*
    is a budget measured to the first sentence. Finance's *"ten seconds
    thinking before hello"* is lever 1, one flag. The platform team's *"same
    guardrails, no judge latency"* is the bottom rungs of the ladder, measured.

    **Before the challenge, write your budget down:** the number your use case
    cannot exceed (yours, not this notebook's 800); your first-sentence number
    from Task 3, measured again with thinking off if your model has it; what is
    left for STT and TTS; and the lever you would pull if that number is
    negative. Put it in `use_case/decisions.md`. Start from the number, and the
    architecture follows.

    Now build 🏗️, ship 🚢, and share 📤
    [this week's challenge](../challenge/README.md).

    ---
    ## 📖 Official Documentation

    | Tool | Used here for | Docs |
    | --- | --- | --- |
    | LiteLLM streaming | `completion(..., stream=True)` and reading `delta.content` | [docs.litellm.ai/docs/completion/stream](https://docs.litellm.ai/docs/completion/stream) |
    | Stivers et al. (2009) | the ~200 ms turn-taking gap, across ten languages | [doi.org/10.1073/pnas.0903616106](https://doi.org/10.1073/pnas.0903616106) |
    | Thinking Machines Lab, *Interaction Models* | turn-based vs. time-aligned micro-turn models, and FD-bench | [thinkingmachines.ai/blog/interaction-models](https://thinkingmachines.ai/blog/interaction-models) |
    | Python `time.perf_counter` | the clock every measurement here uses | [docs.python.org/3/library/time.html](https://docs.python.org/3/library/time.html#time.perf_counter) |
    """)
    return


if __name__ == "__main__":
    app.run()
