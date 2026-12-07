# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "marimo==0.23.16",
#     "python-dotenv>=1.2",
#     "peft>=0.21",
#     "torch>=2.6",
#     "transformers>=5.0",
# ]
# ///

import marimo

__generated_with = "0.23.16"
app = marimo.App(width="medium", app_title="LoRA Fine-Tuning")


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Session 15: LoRA Fine-Tuning

    ## 👋 Introduction

    Fine-tuning means training a model further on your own examples so it changes
    how it answers. It has a reputation for being expensive. Most of that comes
    from *full* fine-tuning, which updates every weight. For a 7B model that means
    7 billion optimiser states and a machine you probably don't have.

    **LoRA (Low-Rank Adaptation) skips that.** The change a fine-tune makes to a
    weight matrix is *low rank*: it holds far less information than the matrix
    itself. So LoRA learns that change directly, as two thin matrices, and leaves
    the original weights frozen.

    In this session we fine-tune a real 350M model on 40 hand-written examples
    until its behaviour visibly changes. We use the tool that fits your hardware:
    **Unsloth** if your machine has a GPU, **Hugging Face `transformers` + PEFT**
    on the CPU if it doesn't. The notebook checks and picks for you. It's the same
    job your challenge asks for, at a size where you can watch every step!

    **You will be able to:**

    - say whether a problem is a fine-tuning problem at all, and what to try first
    - explain what LoRA, PEFT and QLoRA are, and what the four `LoraConfig`
      arguments mean
    - attach a LoRA adapter to a real model and read the trainable-parameter
      count before you trust anything else
    - train it on your GPU with `unsloth train`, or on your CPU with PEFT, and
      map every knob of one onto the other
    - merge it, export it, and say what has to travel with it

    **Key concepts you will see in code:** rank `r`, `lora_alpha`,
    `target_modules`, the trainable-parameter count, prompt masking, merging,
    and GGUF.

    **The takeaway:** an adapter changes how a model answers, not what it knows.
    And one line of output, the trainable-parameter count, tells you whether you
    built a LoRA or an accidental full fine-tune.

    ## 💼 Business Case Study

    Dana is a platform engineer on the internal IT service desk at a logistics
    company. Every incoming ticket goes to a hosted frontier model with one job:
    pull out the ticket id and an urgency, as JSON, so the router can queue it. It
    works. Three people want it changed:

    | Who | What they said | What it means for the build |
    | --- | --- | --- |
    | **Finance** | *"We pay a frontier model per ticket to fill in two fields."* | A small model has to do the same job, and the saving has to be measured, not assumed |
    | **Information Security** | Tickets name employees, laptops and internal hostnames. *"Why does any of that leave the building?"* | The model runs on hardware the company controls |
    | **The service-desk platform team** | *"Whatever replaces it passes the same tests, and we can tell which version is running."* | The same eval suite, and an adapter that says exactly what it was trained on and against |

    Each task below moves Dana closer to what they asked for. Your company will
    have its own three people, and the same reasoning applies.

    ## 📜 Table of Contents

    - 🏗️ By the End of the Sesh
    - ✅ Task 1: Is this a fine-tuning problem?
    - 🧑‍🤝‍🧑 Discuss: ❓ Question #1 — RAG or fine-tuning?
    - ✅ Task 2: GPU or CPU — pick the path
    - ✅ Task 3: LoRA, PEFT, QLoRA — and attach the adapter
    - ✅ Task 4: Train it, then look
    - 🧑‍🤝‍🧑 Discuss: ❓ Question #2
    - ✅ Task 5: Merge, export, and make it servable
    - 🧑‍🤝‍🧑 Discuss: ❓ Question #3
    - 🏭 What we Built vs. What's in Production
    - 👋 Conclusion
    - 📖 Official Documentation

    ---
    ## 🧑‍💻 Setup

    The CPU path needs this week's packages (`torch`, `transformers`, `peft`):

    ```bash
    make setup-week W=8
    ```

    The GPU path also needs **Unsloth**, the local-model tool from the
    prerequisites. It runs in its own Python environment with its own GPU build of
    torch, so it installs nothing into this project.

    > **⚠️ Windows and the GPU path.** The CPU path needs none of this. If you
    > have an NVIDIA GPU on Windows and `unsloth doctor` isn't working yet,
    > expect some of these, in this order (we met all of them on a Windows 11
    > laptop with an RTX 5090):
    >
    > 1. **Antivirus blocks the installer script** as "malicious content". Save
    >    it to a file first (`irm https://unsloth.ai/install.ps1 -OutFile "$env:TEMP\unsloth-install.ps1"`)
    >    and run it with `powershell -ExecutionPolicy Bypass -File …`. If that
    >    is blocked too, pause real-time scanning for the shortest window
    >    offered, download the file again (the block quarantines it), run it.
    > 2. **Windows 11 Smart App Control blocks uv's Python.** The installer
    >    insists on its own unsigned Python and Smart App Control refuses to run
    >    it: *"uv could not provide Python 3.13"*, exit code `0xc0e90002`. No
    >    installer flag changes this. Turning Smart App Control off is a
    >    **one-way switch**; the alternatives are WSL2 or the CPU path.
    > 3. **A managed work laptop** gives the same silent exit under an
    >    Application Control policy; that is an IT exception, not a setting.
    >    Record it in `use_case/ecosystem.md`.
    > 4. **Open a new terminal after installing**, and launch marimo from it;
    >    the installer changes `PATH`.
    >
    > The torch download is several GB and shows no progress for 5–15 minutes.
    > The week README has the longer version.
    """)
    return


@app.cell
def _(mo):
    import json
    import os
    import re
    import shutil
    import subprocess
    import sys
    import tempfile
    import time
    from pathlib import Path

    sys.path.insert(0, str(Path(mo.notebook_dir()).parent.parent))
    from helpers import nb, ui

    CFG = nb.bootstrap()
    FT_MODEL = "LiquidAI/LFM2.5-350M"
    RUN_NAME = "ticket-triage-lora"  # Unsloth saves under ~/.unsloth/studio/outputs/<this>
    # Everything else goes in a scratch directory, never the repo, deleted when the notebook shuts down
    WORK_HOLDER = tempfile.TemporaryDirectory(prefix="fde-lora-", ignore_cleanup_errors=True)
    WORK_DIR = Path(WORK_HOLDER.name)
    print(f"✅ {CFG.root.name}   model: {FT_MODEL}   scratch: {WORK_DIR}")
    return (
        FT_MODEL,
        Path,
        RUN_NAME,
        WORK_DIR,
        json,
        os,
        re,
        shutil,
        subprocess,
        time,
        ui,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    `torch`, `transformers` and PEFT take a few seconds to import, so they load
    when you click. Tasks 3 to 5 need them on either path. Even when Unsloth
    trains on the GPU, this notebook reads the result with PEFT.
    """)
    return


@app.cell
def _(mo):
    load_button = mo.ui.run_button(label="Load torch, transformers and PEFT")
    load_button
    return (load_button,)


@app.cell
def _(FT_MODEL, load_button, mo):
    mo.stop(not load_button.value, mo.md("*Click above. Tasks 3 to 5 need these.*"))
    try:
        import peft
        import torch
        import transformers
        from peft import LoraConfig, PeftModel, get_peft_model
        from transformers import (AutoModelForCausalLM, AutoTokenizer,
                                  DataCollatorForSeq2Seq, Trainer, TrainingArguments)
    except ModuleNotFoundError as missing:
        mo.stop(True, mo.md(f"**`{missing.name}` is missing.** Run `make setup-week W=8`."))

    torch.manual_seed(0)
    TOKENIZER = AutoTokenizer.from_pretrained(FT_MODEL)
    transformers.logging.set_verbosity_error()
    print(f"✅ torch {torch.__version__}   transformers {transformers.__version__}   peft {peft.__version__}")
    return (
        AutoModelForCausalLM,
        DataCollatorForSeq2Seq,
        LoraConfig,
        PeftModel,
        TOKENIZER,
        Trainer,
        TrainingArguments,
        get_peft_model,
        torch,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## 🏗️ By the End of the Sesh

    Here is the whole job: one LoRA adapter, trained on 40 tickets, by whichever
    tool your hardware supports. Each task below unpacks one part of it.
    """)
    return


@app.cell
def _(mo):
    sesh_button = mo.ui.run_button(label="Train one adapter (a few minutes)")
    sesh_button
    return (sesh_button,)


@app.cell
def _(
    AutoModelForCausalLM,
    DataCollatorForSeq2Seq,
    FT_MODEL,
    GPU_NAME,
    LoraConfig,
    RUN_NAME,
    TOKENIZER,
    TRAIN_FILE,
    TRAIN_MESSAGES,
    Trainer,
    TrainingArguments,
    WORK_DIR,
    get_peft_model,
    mo,
    sesh_button,
    subprocess,
    torch,
):
    mo.stop(not sesh_button.value, mo.md("*Click above to train.*"))

    if GPU_NAME:  # a GPU: Unsloth, in its own environment
        sesh_log = subprocess.run(
            ["unsloth", "train", "--model", FT_MODEL, "--local-dataset", str(TRAIN_FILE),
             "--train-on-completions", "--lora-r", "8", "--lora-alpha", "16",
             "--target-modules", "q_proj,v_proj", "--max-steps", "60",
             "--batch-size", "2", "--gradient-accumulation-steps", "4",
             "--learning-rate", "2e-4", "--output-dir", RUN_NAME],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, encoding="utf-8", errors="replace",
        ).stdout
        sesh_adapter = sesh_log.rsplit("Model saved to ", 1)[-1].splitlines()[0].strip()
    else:  # no GPU: transformers + PEFT, in this environment, on the CPU
        sesh_model = get_peft_model(
            AutoModelForCausalLM.from_pretrained(FT_MODEL, dtype=torch.float32),
            LoraConfig(r=8, lora_alpha=16, target_modules=["q_proj", "v_proj"],
                       task_type="CAUSAL_LM"),
        )
        Trainer(
            model=sesh_model,
            args=TrainingArguments(
                output_dir=str(WORK_DIR / "sesh"), max_steps=60,
                per_device_train_batch_size=2, gradient_accumulation_steps=4,
                learning_rate=2e-4, use_cpu=True, save_strategy="no", report_to=[]),
            train_dataset=[to_training_example(pair, TOKENIZER) for pair in TRAIN_MESSAGES],
            data_collator=DataCollatorForSeq2Seq(TOKENIZER, padding=True),
        ).train()
        sesh_adapter = str(WORK_DIR / "sesh-adapter")
        sesh_model.save_pretrained(sesh_adapter)

    mo.md(f"Adapter written to `{sesh_adapter}`")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## ✅ Task 1: Is this a fine-tuning problem?

    This is the most valuable question in the session, and the answer is usually
    no.

    | Symptom | Reach for |
    | --- | --- |
    | It does not know a fact | **Retrieval.** |
    | It knows, but answers in the wrong shape | **Prompting**, then constrained decoding |
    | It is right but too slow or too dear | **A smaller model**, possibly fine-tuned |
    | It cannot do the task in *any* prompt | **Fine-tuning** |
    | It needs your house style, consistently, at volume | **Fine-tuning** |

    Fine-tuning is the last resort because of what it costs *after* training:

    - a model to host
    - an artifact to version
    - an eval to re-run whenever anything changes
    - a retraining job every time the task drifts

    Retrieval, by comparison, changes when you edit a document.

    Fine-tuning is the right call for four things:

    - **Cost.** A fine-tuned small model that matches a prompted frontier model on
      *your* narrow task is far cheaper.
    - **Latency.** A small model can answer sooner than a large one.
    - **Data residency.** The model comes to the data.
    - **Consistency.** House style, formats and refusal behaviour are far more
      reliable trained in than prompted in.

    Three of those four are enterprise concerns, not capability concerns. They are
    what Dana's Finance and Security people said.
    """)
    return


@app.cell(hide_code=True)
def _(ui):
    ui.diagram("S15_LoRA_Fine_Tuning_task1")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### The task, and why this one

    Tickets in, strict JSON out:

    ```
    Ticket: TKT-9000 printer on 3rd floor jammed again, asap
    JSON:   {"id":"TKT-9000","urgency":"high"}
    ```

    A **fixed output format** is the right first fine-tune. The rule that decides
    most of these cases: fine-tuning teaches syntax, style and rules, and
    retrieval supplies facts. A format is pure syntax. The model doesn't need to
    know anything new. It only needs to stop improvising the shape of its answer.

    It's also the cheapest thing to check. Either the output parses or it doesn't.

    The cell below writes forty examples as message pairs, the shape every chat
    API and both trainers read, and saves them as one JSON object per line.
    Four held-out tickets with unseen ids are kept aside for Task 4.
    """)
    return


@app.cell
def _(WORK_DIR, json, ui):
    # 40 examples. Small on purpose -- this is roughly what you can write by hand
    # in an afternoon, which is the realistic starting point for a first adapter.
    SUBJECTS = [
        ("printer on 3rd floor jammed again", "high", "asap"),
        ("need a second monitor when you get a chance", "low", "no rush"),
        ("vpn drops every ten minutes", "high", "urgent"),
        ("password reset for the finance portal", "normal", ""),
        ("laptop fan rattling", "low", "whenever"),
        ("cannot access the shared drive", "high", "urgent"),
        ("request new headset", "low", "no rush"),
        ("outlook crashes on open", "high", "asap"),
        ("add me to the ops distribution list", "normal", ""),
        ("screen flickers on external display", "normal", ""),
    ]
    PROMPT_FMT = "Ticket: {t}\nJSON:"

    def ticket_rows(count, start):
        rows = []
        for index in range(count):
            text, urgency, tail = SUBJECTS[index % len(SUBJECTS)]
            tid = f"TKT-{start + index}"
            body = f"{tid} {text}" + (f", {tail}" if tail else "")
            target = json.dumps({"id": tid, "urgency": urgency}, separators=(",", ":"))
            rows.append((body, target))
        return rows

    TRAIN_ROWS = ticket_rows(40, 1000)
    HELD_ROWS = ticket_rows(4, 9000)      # unseen ids, same phrasing
    TRAIN_MESSAGES = [
        [{"role": "user", "content": PROMPT_FMT.format(t=body)},
         {"role": "assistant", "content": target}]
        for body, target in TRAIN_ROWS
    ]
    TRAIN_FILE = WORK_DIR / "tickets.jsonl"
    TRAIN_FILE.write_text("".join(json.dumps({"messages": pair}) + "\n" for pair in TRAIN_MESSAGES))

    ui.table(
        [{"ticket": body, "target": target} for body, target in TRAIN_ROWS[:4]],
        title=f"{len(TRAIN_ROWS)} training pairs (first four), saved to {TRAIN_FILE.name}",
    )
    return HELD_ROWS, PROMPT_FMT, TRAIN_FILE, TRAIN_MESSAGES


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Read the held-out set before you run anything.** It reuses the same ten
    phrasings with new ticket ids. So it tests whether the model learned *the
    rule* (copy the id, map the urgency). It does **not** test whether the model
    handles wording it has never seen. That's a weaker claim than "it
    generalises", and it's the one this data can support.

    `to_training_example`, below, is the one piece of plumbing a trainer needs
    from you. It renders the pair through the model's own chat template and sets
    every prompt position's label to `-100`, so the loss is scored on the answer
    only. Unsloth does the same when you pass `--train-on-completions`. **Its
    default is the other way round**: it trains on the prompt as well.
    """)
    return


@app.function
def to_training_example(pair, tokenizer):
    """Token ids for one pair. The prompt is masked with -100, so only the answer is scored."""
    prompt = tokenizer.apply_chat_template(pair[:1], add_generation_prompt=True, tokenize=False)
    prompt_ids = tokenizer(prompt, add_special_tokens=False).input_ids
    full_ids = tokenizer(prompt + pair[1]["content"] + tokenizer.eos_token,
                         add_special_tokens=False).input_ids
    return {"input_ids": full_ids, "labels": [-100] * len(prompt_ids) + full_ids[len(prompt_ids):]}


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ### 🧑‍🤝‍🧑 Discuss: ❓ Question #1 — RAG or fine-tuning?

    **When do you use RAG, and when do you fine-tune?** Take one task from your
    own work. Say which of the two it is, and why, using the rule above:
    retrieval supplies *facts*, fine-tuning teaches *syntax, style and rules*.
    Then name the thing that would change your answer: what would have to be
    true for a RAG problem to become a fine-tuning one, or the other way round?
    One to three sentences.

    **Answer:**
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## ✅ Task 2: GPU or CPU — pick the path

    The rule this notebook follows: **Unsloth if, and only if, a GPU is present.
    Otherwise `transformers` + PEFT on the CPU.**

    **Choose the GPU** when you have one you can actually use: Unsloth brings
    fused kernels, 4-bit loading and much lower memory use, and it trains a
    1B to 8B model in minutes. **Choose the CPU** when you don't, or when the
    data isn't allowed near a rented one: PEFT, the library underneath most of
    the ecosystem (Unsloth included), trains a small model on a laptop. It's
    slow, it caps the model size, and it needs nobody's permission. The adapter
    that comes out is the same kind of file either way.

    Detecting the GPU is trickier than it sounds. **This project pins a CPU-only
    torch on purpose**, so `torch.cuda.is_available()` is `False` inside the
    project environment *no matter what hardware you own*. It reports which wheel
    was installed, not what is in your machine. And `nvidia-smi` says nothing
    about an AMD GPU. Unsloth ships its own torch build in its own environment, so
    the real question is whether **Unsloth** can see a GPU. `unsloth doctor`
    answers it, and prints a line like `=== GPUs (1) ===`.
    """)
    return


@app.cell(hide_code=True)
def _(ui):
    ui.diagram("S15_LoRA_Fine_Tuning_task2")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **What the cell below does.** `gpu_for_unsloth()` asks four questions in
    order and stops at the first "no": is `FDE_FORCE_CPU` set (you asked for the
    CPU); is the `unsloth` command installed at all; does `unsloth doctor` finish;
    and does its output contain a `=== GPUs (n) ===` line with `n` above zero. It
    returns the GPU's name (or an empty string) and the reason, and the notebook
    prints which path it picked. Every later training cell reads `GPU_NAME` and
    nothing else, so the choice is made once, here.
    """)
    return


@app.cell(hide_code=True)
def _(mo, os, re, shutil, subprocess):
    def gpu_for_unsloth() -> tuple[str, str]:
        """(the GPU Unsloth sees, or "" for none; the reason)."""
        if os.getenv("FDE_FORCE_CPU"):
            return "", "FDE_FORCE_CPU is set"
        if not shutil.which("unsloth"):
            return "", "Unsloth is not installed"
        try:
            doctor = subprocess.run(["unsloth", "doctor"], capture_output=True, text=True,
                                    encoding="utf-8", errors="replace", timeout=180)
        except (OSError, subprocess.TimeoutExpired) as error:
            return "", f"`unsloth doctor` did not finish ({type(error).__name__})"
        found = re.search(r"=== GPUs \((\d+)\) ===\s*\n\s*(.+)", doctor.stdout)
        if not found or int(found.group(1)) == 0:
            return "", "`unsloth doctor` sees no GPU"
        return found.group(2).strip(), f"`unsloth doctor` sees {found.group(1)} GPU(s)"

    GPU_NAME, GPU_REASON = gpu_for_unsloth()
    mo.md(
        f"**Path: {'Unsloth on the GPU' if GPU_NAME else 'transformers + PEFT on the CPU'}** "
        f"— {GPU_REASON}." + (f"\n\n`{GPU_NAME}`" if GPU_NAME else "")
    )
    return (GPU_NAME,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The two paths train the **same adapter on the same data**. The knobs are the
    same, under different names:

    | The idea | `unsloth train` | PEFT + `transformers` |
    | --- | --- | --- |
    | rank `r` | `--lora-r 8` | `LoraConfig(r=8)` |
    | `alpha` | `--lora-alpha 16` | `LoraConfig(lora_alpha=16)` |
    | which matrices get an adapter | `--target-modules q_proj,v_proj` | `LoraConfig(target_modules=["q_proj", "v_proj"])` |
    | how long | `--max-steps 60` | `TrainingArguments(max_steps=60)` |
    | batch | `--batch-size 2 --gradient-accumulation-steps 4` | `per_device_train_batch_size=2, gradient_accumulation_steps=4` |
    | score the answer only | `--train-on-completions` | labels of `-100` on the prompt |
    | where it lands | `--output-dir <name>`, under `~/.unsloth/studio/outputs` | `model.save_pretrained(<any path>)` |

    Two differences survive the mapping:

    - **Unsloth gives you QLoRA (LoRA on a 4-bit base) unless you ask otherwise.**
      `--load-in-4bit` defaults on, so the base is loaded in 4-bit and
      `adapter_config.json` records `unsloth_training_method: qlora`. That's
      usually what you want, but the flags don't say so.
    - **Unsloth trains in bfloat16 with an 8-bit optimiser.** The CPU path trains
      in float32.

    To try the CPU path on a machine that has a GPU, set `FDE_FORCE_CPU=1`
    before starting marimo.

    > **🏢 In the enterprise:** a procurement form usually answers the GPU
    > question, not `unsloth doctor`. A managed laptop has no GPU. A shared GPU box
    > has a queue. A rented one needs Security to approve the data leaving. A small
    > model on a CPU is slow but needs nobody's permission. Write down which of the
    > three you can actually get, because it decides how large a model the
    > challenge can fine-tune.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## ✅ Task 3: LoRA, PEFT, QLoRA — and attach the adapter

    Three names you'll see on every fine-tuning page. They nest.

    **PEFT (Parameter-Efficient Fine-Tuning)** is the family of methods, and the
    Hugging Face library of the same name, that train a *small* number of new
    parameters and leave the pretrained model frozen. Full fine-tuning updates
    every weight; PEFT updates well under one percent of them, so it fits on one
    GPU, trains in minutes instead of hours, and produces an artifact of a few
    megabytes instead of a copy of the whole model.

    **LoRA (Low-Rank Adaptation)** is the PEFT method everybody uses. A weight
    matrix `W` has shape `(d_out, d_in)`. Full fine-tuning learns a change `ΔW`
    of the same shape. LoRA writes that change as the product of two thin
    matrices, `ΔW = B @ A`, with `A` of shape `(r, d_in)` and `B` of shape
    `(d_out, r)`, where the **rank** `r` is tiny (4 to 64) next to either
    dimension. The forward pass becomes `y = W x + (alpha / r) · B A x`, with `W`
    frozen and only `A` and `B` trained. For a 4096×4096 matrix at rank 8 that is
    65 thousand parameters instead of 16.8 million: **0.4 %**. Two details carry
    the rest of the session:

    - **`B` starts at zero.** `A` starts random and `B` at zero, so `B @ A` is
      zero and the adapted model is *exactly* the original on step one. Training
      moves away from a model that already works instead of corrupting it first.
    - **Rank is a trade.** Too low and the adapter can't represent the change.
      Too high and you pay for capacity you don't use, which also gives it room
      to memorise your training set. You sweep it and keep the smallest rank that
      still passes your evals.
    """)
    return


@app.cell(hide_code=True)
def _(ui):
    ui.diagram("S15_LoRA_Fine_Tuning_task3_lora")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **QLoRA** is LoRA on a *quantised* base: the frozen `W` is stored in 4-bit
    so a 7B model fits in a consumer GPU's memory, while `A` and `B` still train
    in 16-bit. The adapter that comes out is an ordinary LoRA adapter. Unsloth
    does this by default (`--load-in-4bit`); the CPU path here keeps the base in
    float32 because there is no GPU memory to save.

    All of it is configured in one line:

    ```python
    LoraConfig(r=8, lora_alpha=16, target_modules=["q_proj", "v_proj"], task_type="CAUSAL_LM")
    ```

    | Argument | What it sets | How to choose |
    | --- | --- | --- |
    | `r` | The rank: the width of `A` and `B`, so the adapter's capacity and size | Start at 8. Sweep upward only if the held-out eval says you must |
    | `lora_alpha` | The scale: the update is multiplied by `alpha / r` | The common habit is `2 × r`. Raising it is like raising the learning rate for the adapter |
    | `target_modules` | Which matrices get an adapter, by module name | Attention projections (`q_proj`, `v_proj`) first. Look the names up on *your* model: `for name, _ in model.named_modules(): print(name)` |
    | `task_type` | What the model is for, so PEFT wraps the right head | `CAUSAL_LM` for any chat or completion model |

    `get_peft_model(model, LoraConfig(...))` freezes every weight and wraps each
    matching `nn.Linear` in a LoRA layer, with `W` frozen, `A` random and `B`
    zero. Unsloth calls the same library to do the same thing.
    """)
    return


@app.cell(hide_code=True)
def _(ui):
    ui.diagram("S15_LoRA_Fine_Tuning_task3_attach")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    The cell attaches it, then checks three things you should never take on
    trust:

    - how many parameters will train
    - that every `B` is zero
    - that the model's output did not move
    """)
    return


@app.cell
def _():
    # The whole adapter design: rank, scale, and which matrices get one.
    LORA_SETTINGS = dict(r=8, lora_alpha=16, target_modules=["q_proj", "v_proj"], task_type="CAUSAL_LM")
    return (LORA_SETTINGS,)


@app.cell
def _(mo):
    attach_button = mo.ui.run_button(label="Attach an adapter (downloads 0.7 GB once)")
    attach_button
    return (attach_button,)


@app.cell
def _(
    AutoModelForCausalLM,
    FT_MODEL,
    LORA_SETTINGS,
    LoraConfig,
    TOKENIZER,
    attach_button,
    get_peft_model,
    mo,
    torch,
    ui,
):
    mo.stop(not attach_button.value, mo.md("*Click above to attach one.*"))

    probe = TOKENIZER("Ticket: TKT-9000 printer jammed\nJSON:", return_tensors="pt")

    attach_base = AutoModelForCausalLM.from_pretrained(FT_MODEL, dtype=torch.float32)
    with torch.no_grad():
        logits_before = attach_base(**probe).logits
    attached = get_peft_model(attach_base, LoraConfig(**LORA_SETTINGS))
    with torch.no_grad():
        logits_attached = attached(**probe).logits

    adapter_sites = [name for name, module in attached.named_modules() if hasattr(module, "lora_A")]
    every_b_zero = all(not param.any() for name, param in attached.named_parameters() if "lora_B" in name)
    trainable, total = attached.get_nb_trainable_parameters()

    # The same config with one extra argument, of the kind that gets copied from a blog post.
    costume = get_peft_model(
        AutoModelForCausalLM.from_pretrained(FT_MODEL, dtype=torch.float32),
        LoraConfig(**LORA_SETTINGS, modules_to_save=["embed_tokens"]),
    )
    costume_trainable, costume_total = costume.get_nb_trainable_parameters()

    mo.vstack([
        mo.md(f"Every `B` is zero: **{every_b_zero}**. Output unchanged by attaching it: "
              f"**{torch.equal(logits_before, logits_attached)}**."),
        ui.table([
            {"config": "q_proj, v_proj, r=8", "adapter sites": len(adapter_sites),
             "trainable": f"{trainable:,}", "of": f"{total:,}", "share": f"{trainable / total:.3%}"},
            {"config": "same + modules_to_save=[embed_tokens]", "adapter sites": len(adapter_sites),
             "trainable": f"{costume_trainable:,}", "of": f"{costume_total:,}",
             "share": f"{costume_trainable / costume_total:.2%}"},
        ], title="Read this before you read anything else"),
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### The point: read the parameter count before you read the output

    **That percentage is what tells a LoRA apart from an accidental full
    fine-tune. Read it every time.** PEFT prints it with
    `model.print_trainable_parameters()`; Unsloth prints the same number in its
    training banner. Twelve adapter sites, 0.05 % of the model: that is a LoRA.

    The second row shows how it goes wrong. One extra argument, of the kind
    that gets copied from a blog post, and the whole embedding table trains in
    full beside your adapter. Nothing fails, the site count is still twelve, and
    only the trainable total gives it away. A version of this notebook once had
    that bug in another form and trained 97 % of the model: it was slower, and
    it was *worse*, because with 40 examples that much capacity memorises one
    training id instead of learning to copy the id from the prompt.

    Two things follow for your own model. Twelve sites and not thirty-two
    because this base is a hybrid, and only 6 of its 16 layers have a `q_proj`:
    **look up the module names on your model rather than trusting a blog
    post**, including this one. And on a vision-language model the default is
    the same move with one more name: adapt the language model's attention
    projections, train the small projector in full, and leave the vision tower
    frozen. A trainable count in the tens of millions means you caught the
    encoder by accident.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## ✅ Task 4: Train it, then look

    Four held-out tickets go through the base model first, so there is something
    to compare against. Then the adapter trains on the path Task 2 picked, and
    the same four tickets go through the base model **with the adapter loaded**.
    Both paths produce the same kind of file, and PEFT loads it the same way. An
    adapter Unsloth trained on a GPU loads onto a CPU model here with no
    conversion.
    """)
    return


@app.cell(hide_code=True)
def _(ui):
    ui.diagram("S15_LoRA_Fine_Tuning_task4")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **The two trainers (code hidden, open it if you're curious).** The cell
    below defines `train_with_unsloth()` and `train_with_peft()`. Each returns
    the same three things: the adapter's directory, its loss per step, and its
    wall-clock time. The Unsloth one is a single `unsloth train` command with the
    flags from Task 2's table, run as a subprocess and read back from its log.
    The PEFT one is `get_peft_model` + `LoraConfig(**LORA_SETTINGS)` from Task 3,
    handed to a `Trainer` with the matching `TrainingArguments` (60 steps, batch
    2 × 4 accumulation, learning rate `2e-4`, CPU). Same knobs, same data,
    different names.
    """)
    return


@app.cell(hide_code=True)
def _(
    AutoModelForCausalLM,
    DataCollatorForSeq2Seq,
    FT_MODEL,
    LORA_SETTINGS,
    LoraConfig,
    RUN_NAME,
    TOKENIZER,
    TRAIN_FILE,
    TRAIN_MESSAGES,
    Trainer,
    TrainingArguments,
    WORK_DIR,
    get_peft_model,
    re,
    subprocess,
    time,
    torch,
):
    def train_with_unsloth() -> tuple[str, list[float], float]:
        started = time.perf_counter()
        run = subprocess.run(
            ["unsloth", "train", "--model", FT_MODEL, "--local-dataset", str(TRAIN_FILE),
             "--train-on-completions", "--lora-r", "8", "--lora-alpha", "16",
             "--target-modules", "q_proj,v_proj", "--max-steps", "60",
             "--batch-size", "2", "--gradient-accumulation-steps", "4",
             "--learning-rate", "2e-4", "--output-dir", RUN_NAME],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, encoding="utf-8", errors="replace",
        )
        if run.returncode != 0 or "Model saved to " not in run.stdout:
            raise RuntimeError(run.stdout[-2000:])
        adapter_dir = run.stdout.rsplit("Model saved to ", 1)[1].splitlines()[0].strip()
        losses = [float(value) for value in re.findall(r"\bloss=([0-9.e+-]+)", run.stdout)]
        return adapter_dir, losses, time.perf_counter() - started

    def train_with_peft() -> tuple[str, list[float], float]:
        started = time.perf_counter()
        model = get_peft_model(AutoModelForCausalLM.from_pretrained(FT_MODEL, dtype=torch.float32),
                               LoraConfig(**LORA_SETTINGS))
        trainer = Trainer(
            model=model,
            args=TrainingArguments(
                output_dir=str(WORK_DIR / "trainer"), max_steps=60,
                per_device_train_batch_size=2, gradient_accumulation_steps=4,
                learning_rate=2e-4, use_cpu=True, save_strategy="no", report_to=[],
                logging_steps=1, disable_tqdm=True),
            train_dataset=[to_training_example(pair, TOKENIZER) for pair in TRAIN_MESSAGES],
            data_collator=DataCollatorForSeq2Seq(TOKENIZER, padding=True),
        )
        trainer.train()
        adapter_dir = str(WORK_DIR / "adapter")
        model.save_pretrained(adapter_dir)
        losses = [entry["loss"] for entry in trainer.state.log_history if "loss" in entry]
        return adapter_dir, losses, time.perf_counter() - started

    return train_with_peft, train_with_unsloth


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **The two checks (hidden).** `answer(model, ticket)` renders the ticket
    through the model's own chat template and decodes greedily, the way the
    adapter was trained. `grade(ticket, reply)` makes three ticks: the reply
    parses as JSON, it has exactly the keys `id` and `urgency`, and the `id` is
    the one in the ticket. Those three columns are the eval.
    """)
    return


@app.cell(hide_code=True)
def _(PROMPT_FMT, TOKENIZER, json, torch):
    def answer(model, ticket: str) -> str:
        """Greedy decoding through the chat template, the way the adapter was trained."""
        chat = [{"role": "user", "content": PROMPT_FMT.format(t=ticket)}]
        inputs = TOKENIZER.apply_chat_template(chat, add_generation_prompt=True,
                                               return_tensors="pt", return_dict=True)
        with torch.no_grad():
            output = model.generate(**inputs, max_new_tokens=32, do_sample=False)
        return TOKENIZER.decode(output[0, inputs["input_ids"].shape[1]:], skip_special_tokens=True).strip()

    def grade(ticket: str, reply: str) -> dict:
        """Three checks: it parses, it has exactly the two keys, and the id was copied."""
        start, end = reply.find("{"), reply.rfind("}")
        try:
            parsed = json.loads(reply[start:end + 1]) if 0 <= start < end else None
        except ValueError:
            parsed = None
        parsed = parsed if isinstance(parsed, dict) else None
        return {
            "parses": "✅" if parsed is not None else "❌",
            "right keys": "✅" if parsed and set(parsed) == {"id", "urgency"} else "❌",
            "id right": "✅" if parsed and parsed.get("id") == ticket.split()[0] else "❌",
        }

    return answer, grade


@app.cell
def _(GPU_NAME, mo):
    train_button = mo.ui.run_button(
        label="Train on the GPU with Unsloth (about 2 min)" if GPU_NAME
        else "Train on the CPU with PEFT (a few minutes)"
    )
    train_button
    return (train_button,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **The run (hidden).** Three steps under three spinners: the base model
    answers the four held-out tickets; the trainer for your path runs and
    returns the adapter; `PeftModel.from_pretrained(base, ADAPTER_DIR)` loads
    that adapter onto a fresh copy of the base and answers the same four tickets
    again. The table is *before* and *after* side by side, graded on *after*.
    """)
    return


@app.cell(hide_code=True)
def _(
    AutoModelForCausalLM,
    FT_MODEL,
    GPU_NAME,
    HELD_ROWS,
    PeftModel,
    answer,
    grade,
    mo,
    torch,
    train_button,
    train_with_peft,
    train_with_unsloth,
    ui,
):
    mo.stop(not train_button.value, mo.md("*Click above to train.*"))

    with ui.spinner("The base model, on four held-out tickets…"):
        eval_base = AutoModelForCausalLM.from_pretrained(FT_MODEL, dtype=torch.float32)
        replies_before = [answer(eval_base, body) for body, _ in HELD_ROWS]

    with ui.spinner("Training with Unsloth on the GPU…" if GPU_NAME else "Training with PEFT on the CPU…"):
        try:
            ADAPTER_DIR, LOSSES, TRAIN_SECONDS = train_with_unsloth() if GPU_NAME else train_with_peft()
        except RuntimeError as failure:
            mo.stop(True, mo.md(f"**Unsloth failed.** The end of its log:\n\n```\n{failure}\n```\n\n"
                                "Set `FDE_FORCE_CPU=1` and restart to take the CPU path."))

    with ui.spinner("The same four tickets, with the adapter loaded…"):
        tuned = PeftModel.from_pretrained(
            AutoModelForCausalLM.from_pretrained(FT_MODEL, dtype=torch.float32), ADAPTER_DIR)
        replies_after = [answer(tuned, body) for body, _ in HELD_ROWS]

    mo.vstack([
        ui.table([
            {"ticket": body[:30], "before": " ".join(before.split())[:34], "after": after,
             **grade(body, after)}
            for (body, _), before, after in zip(HELD_ROWS, replies_before, replies_after)
        ], title="Same four tickets, before and after (checks are on *after*)"),
        mo.md(
            f"Before: **{sum(grade(body, reply)['right keys'] == '✅' for (body, _), reply in zip(HELD_ROWS, replies_before))}/4** "
            f"in the right shape. **{len(LOSSES)} steps in {TRAIN_SECONDS:.0f} s** on "
            f"{'the GPU (Unsloth, including its model load)' if GPU_NAME else 'the CPU (PEFT)'}, "
            f"loss {LOSSES[0]:.2f} → {LOSSES[-1]:.4f}.  \nAdapter: `{ADAPTER_DIR}`"
        ),
    ])
    return ADAPTER_DIR, LOSSES


@app.cell(hide_code=True)
def _(LOSSES, ui):
    ui.lines(
        {"training loss": LOSSES},
        x_label="step",
        y_label="loss (log)",
        title="A real model learning a format",
        log_y=True,
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### What it did and did not learn

    It learned a format, and formats are what fine-tuning is for! It did **not**
    learn any facts, and it was never asked to. Every id it emits was copied from
    the prompt in front of it. Ask this adapter something outside the pattern and
    you get the 350M model you started with. An adapter changes how a model
    answers, not what it knows.

    Don't read too much into the loss falling to nearly zero. Forty examples seen
    a dozen times each can be memorised. The held-out ids show whether the rule
    was learned. If the **id right** column ever reads `TKT-10xx` on a `TKT-9000`
    ticket, the adapter memorised its training set. The fix is less capacity or
    more data, not more steps.

    On the GPU path, the first step is slow while the GPU kernels compile, and the
    rest are fast. On AMD, `bitsandbytes` may warn `No prebuilt binary for ROCm
    …, loading ROCm 7.2 instead`. That's a warning, not an error, and training
    continues.

    ---
    ### 🧑‍🤝‍🧑 Discuss: ❓ Question #2

    This adapter learned the format at rank 8 from 40 examples. When you sweep
    the rank on your own use case, why start at the bottom and not at 64? And what
    in the held-out results (not the loss curve) tells you a rank is too high? One
    to three sentences, naming the column you would read.

    **Answer:**
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## ✅ Task 5: Merge, export, and make it servable

    **The point of this task: an adapter is not a model you can serve.** It's a
    few megabytes of `A` and `B` that mean nothing without the base. To ship it
    you merge it in, convert the result to a format a runtime reads, and label
    it so the next person knows what it is. Three steps, each one cell.

    **Merge.** At inference you do not want two matrix multiplies. Fold the
    adapter in: `W_merged = W + (alpha / r) * B @ A`. The result has the same
    shape as `W`, so a fine-tuned model serves exactly as fast as the base.
    PEFT does it with `merge_and_unload()`.
    """)
    return


@app.cell(hide_code=True)
def _(ui):
    ui.diagram("S15_LoRA_Fine_Tuning_task5")
    return


@app.cell
def _(mo):
    merge_button = mo.ui.run_button(label="Merge the adapter and compare")
    merge_button
    return (merge_button,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **The merge cell (hidden).** It loads base + adapter, records the logits for
    one ticket, calls `merge_and_unload()`, records them again, and checks the
    two agree to `1e-4`. Then it saves the merged model and weighs both files:
    the adapter in megabytes, the merged float32 model in the hundreds.
    """)
    return


@app.cell(hide_code=True)
def _(
    ADAPTER_DIR,
    AutoModelForCausalLM,
    FT_MODEL,
    Path,
    PeftModel,
    TOKENIZER,
    WORK_DIR,
    merge_button,
    mo,
    torch,
    ui,
):
    mo.stop(not merge_button.value, mo.md("*Click above to merge.*"))

    def megabytes(folder) -> float:
        return sum(file.stat().st_size for file in Path(folder).glob("*.safetensors")) / 1e6

    merge_probe = TOKENIZER("Ticket: TKT-9002 vpn drops every ten minutes, urgent\nJSON:", return_tensors="pt")
    reloaded = PeftModel.from_pretrained(
        AutoModelForCausalLM.from_pretrained(FT_MODEL, dtype=torch.float32), ADAPTER_DIR)
    with torch.no_grad():
        logits_adapter = reloaded(**merge_probe).logits
    merged = reloaded.merge_and_unload()
    with torch.no_grad():
        logits_merged = merged(**merge_probe).logits
    MERGED_DIR = WORK_DIR / "merged"
    merged.save_pretrained(MERGED_DIR)

    mo.vstack([
        mo.md(f"Adapter path and merged path agree: "
              f"**{torch.allclose(logits_adapter, logits_merged, atol=1e-4)}**, "
              f"max difference `{(logits_adapter - logits_merged).abs().max():.2e}`. "
              f"Merged model type: `{type(merged).__name__}` — no PEFT left in it."),
        ui.table([
            {"artifact": "adapter_model.safetensors", "size": f"{megabytes(ADAPTER_DIR):.2f} MB",
             "what you do with it": "Send to a colleague. Useless without the base"},
            {"artifact": "merged model (float32 safetensors)", "size": f"{megabytes(MERGED_DIR):,.0f} MB",
             "what you do with it": "Serve with no PEFT at all, at base-model speed"},
        ], title="The same fine-tune, two ways to ship it"),
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Export.** On the GPU path, Unsloth merges and converts in one command, to **GGUF**, the
    single-file format that `llama.cpp` and the Unsloth Studio serve:

    ```bash
    unsloth export ~/.unsloth/studio/outputs/ticket-triage-lora tickets-gguf -f gguf -q q4_k_m
    ```

    Load the result in the Studio and talk to a model **you fine-tuned**, through
    the same OpenAI-compatible endpoint your app already calls. How cool is that!
    To try the adapter once from a terminal, run `unsloth inference <adapter dir>
    "<prompt>" --no-server`. **Keep the `--no-server`.** Without it, `unsloth
    inference` hands the job to a running Unsloth server if it finds one
    (`127.0.0.1:8888` by default, or a server this install started) and loads your
    adapter into it. You don't want that on a server other people are using.

    The cell below runs the export into this notebook's scratch directory. It
    needs Unsloth, so it only runs on the GPU path. That directory, with the
    merged model and the GGUF in it, is deleted when the notebook shuts down, so
    copy the GGUF out if you want to keep it. The adapter Unsloth trained stays in
    `~/.unsloth/studio/outputs/`.
    """)
    return


@app.cell
def _(mo):
    export_button = mo.ui.run_button(label="Export to GGUF with Unsloth (about a minute)")
    export_button
    return (export_button,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **The export cell (hidden).** `unsloth export <adapter> <out> -f gguf -q
    q4_k_m`, run as a subprocess into the scratch directory, then a table of
    the adapter beside the GGUF it produced. On the CPU path it stops with a
    note: the merged folder above is what you would hand to `llama.cpp`'s
    `convert_hf_to_gguf.py`.
    """)
    return


@app.cell(hide_code=True)
def _(
    ADAPTER_DIR,
    GPU_NAME,
    Path,
    WORK_DIR,
    export_button,
    mo,
    subprocess,
    ui,
):
    mo.stop(not export_button.value, mo.md("*Click above to export.*"))
    mo.stop(not GPU_NAME, mo.md("*CPU path: no Unsloth here. The merged folder above is "
                                "what you would convert with `llama.cpp`'s `convert_hf_to_gguf.py`.*"))

    gguf_dir = WORK_DIR / "gguf"
    with ui.spinner("Merging and quantising to GGUF…"):
        export_run = subprocess.run(
            ["unsloth", "export", ADAPTER_DIR, str(gguf_dir), "-f", "gguf", "-q", "q4_k_m"],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, encoding="utf-8", errors="replace",
        )
    gguf_files = sorted(gguf_dir.glob("*.gguf"))
    mo.stop(not gguf_files, mo.md(f"**Export failed.**\n\n```\n{export_run.stdout[-2000:]}\n```"))

    ui.table([
        {"artifact": "adapter_model.safetensors",
         "size": f"{(Path(ADAPTER_DIR) / 'adapter_model.safetensors').stat().st_size / 1e6:.2f} MB"},
        *({"artifact": gguf.name, "size": f"{gguf.stat().st_size / 1e6:,.0f} MB"} for gguf in gguf_files),
    ], title="The file a runtime gets, beside the file a colleague gets")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Label.** Notice what the GGUF is called: `LFM2.5-350M.Q4_K_M.gguf`. Nothing in
    that filename says it's yours, or which adapter went into it. Merge two
    different fine-tunes of the same base and you get two files with the same
    name. Unsloth now writes an `export_metadata.json` beside it naming the source
    checkpoint. Keep it with the file, and name the *directory*, before you have
    three of them.

    ### The failure that merge equation hides

    Look at it again: `W + (alpha / r) * B @ A`. Nothing in that expression knows
    *which* `W` it was trained against. Load the adapter onto a different base,
    or (far more likely) the same model name at a different revision. The shapes
    still line up and the addition still works. You get a model that is fluent and
    subtly wrong. **No exception, no warning, no log line.**

    The adapter you just trained shows it loads anywhere the shapes fit. On the
    GPU path, Unsloth trained it against a 4-bit base, and PEFT loaded it onto a
    float32 one with only a warning about two config keys it didn't recognise.
    Convenient here, dangerous in general. Look in `adapter_config.json` too.
    Unsloth rewrote your `q_proj,v_proj` into a regular expression. On some bases
    it also records a base model name you didn't type (`…-unsloth-bnb-4bit`
    instead of the name on the command line). The adapter knows which `W` it
    belongs to, and it isn't always the string you think.

    So what you ship is the adapter **plus a card**:

    ```python
    from helpers.adapter import AdapterCard

    card = AdapterCard(name="warehouse-triage-v3",
                       base_model="Qwen/Qwen3-1.7B", base_licence="apache-2.0",
                       rank=8, alpha=16, target_modules=["q_proj", "v_proj"])
    card.record_base(".../Qwen3-1.7B/config.json")      # geometry, at TRAINING time
    card.record_data("use_case/data/train.jsonl", rows=1840)
    card.record_eval(baseline=0.71, candidate=0.88, harness="use_case/evals")
    card.save("adapters/warehouse-triage-v3/card.json")

    ok, why = card.verify_base(".../whatever-you-are-about-to-load/config.json")
    ```

    `verify_base` compares architecture, layer count, and hidden size, and
    refuses on a mismatch. `card.gaps()` lists what a reviewer will ask for that
    you didn't record. Two of those entries are easy to miss:

    - **`base_licence`.** An adapter inherits the base model's terms. This one's
      base ships under Liquid AI's own licence (`lfm1.0`), not Apache or MIT.
      Fine-tuning a model whose licence restricts commercial use does not
      produce a model you may use commercially.
    - **`data_sha256`.** "Trained on the same dataset" is a claim. A hash makes
      it checkable, and you'll want it the first time two adapters disagree.

    A card written at training time takes a minute. Rebuilt a quarter later from
    memory and shell history, it is a guess.

    > **🏢 In the enterprise:** Dana's platform team will run more than one
    > adapter on one base: triage, summarisation, a second business unit's
    > format. Keeping adapters separate lets one loaded model serve all of them,
    > swapped per request. Merging gives base-model speed, with one full copy of
    > the weights per task. How many tasks share a GPU usually decides it. The
    > card lets the router refuse an adapter built for a different base.

    ---
    ### 🧑‍🤝‍🧑 Discuss: ❓ Question #3

    Six months from now someone finds `LFM2.5-350M.Q4_K_M.gguf` on a server and
    asks what it is. Which three fields on your adapter card answer them? You
    need one that stops it being loaded onto the wrong base, one that says what it
    learned from, and one that decides whether the firm may use it at all. One to
    three sentences.

    **Answer:**
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## 🏗️ By the End of the Sesh

    The code from the start, now that we've unpacked every line of it:

    ```python
    if GPU_NAME:  # a GPU: Unsloth, in its own environment
        sesh_log = subprocess.run(
            ["unsloth", "train", "--model", FT_MODEL, "--local-dataset", str(TRAIN_FILE),
             "--train-on-completions", "--lora-r", "8", "--lora-alpha", "16",
             "--target-modules", "q_proj,v_proj", "--max-steps", "60",
             "--batch-size", "2", "--gradient-accumulation-steps", "4",
             "--learning-rate", "2e-4", "--output-dir", RUN_NAME],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, encoding="utf-8", errors="replace",
        ).stdout
        sesh_adapter = sesh_log.rsplit("Model saved to ", 1)[-1].splitlines()[0].strip()
    else:  # no GPU: transformers + PEFT, in this environment, on the CPU
        sesh_model = get_peft_model(
            AutoModelForCausalLM.from_pretrained(FT_MODEL, dtype=torch.float32),
            LoraConfig(r=8, lora_alpha=16, target_modules=["q_proj", "v_proj"],
                       task_type="CAUSAL_LM"),
        )
        Trainer(
            model=sesh_model,
            args=TrainingArguments(
                output_dir=str(WORK_DIR / "sesh"), max_steps=60,
                per_device_train_batch_size=2, gradient_accumulation_steps=4,
                learning_rate=2e-4, use_cpu=True, save_strategy="no", report_to=[]),
            train_dataset=[to_training_example(pair, TOKENIZER) for pair in TRAIN_MESSAGES],
            data_collator=DataCollatorForSeq2Seq(TOKENIZER, padding=True),
        ).train()
        sesh_adapter = str(WORK_DIR / "sesh-adapter")
        sesh_model.save_pretrained(sesh_adapter)
    ```

    - `TRAIN_FILE` and `to_training_example` are Task 1: forty pairs, with the
      prompt masked so only the answer is scored.
    - `GPU_NAME` is Task 2: Unsloth if `unsloth doctor` sees a GPU, PEFT if not.
    - `r`, `lora_alpha` and `target_modules` are Task 3, and the trainable
      count Task 3 printed is the number to check before anything else.
    - `sesh_adapter` is what Task 4 loaded and Task 5 merged, exported, and
      labelled.

    ---
    ## 🏭 What we Built vs. What's in Production

    | Component | What We Built | What Production Looks Like |
    | --- | --- | --- |
    | Data | 40 hand-written pairs, one phrasing per subject | Hundreds to thousands of real and synthetic pairs, converted and hashed, with a held-out split nobody trains on |
    | Adapter | `q_proj`, `v_proj`, rank 8, picked by hand | Rank swept from the bottom against a held-out eval; the smallest passing rank wins |
    | Training | 60 steps, one run, loss read off a chart | Tracked runs (loss, eval score, data hash, config) so two adapters can be compared months apart |
    | Hardware | Whatever this machine has: a GPU through Unsloth, or the CPU | A GPU you can schedule, or a rented one with Security's sign-off on the data leaving |
    | Evaluation | Four held-out tickets, three checks | The same eval suite the current model passes, run on the adapter **and again on the quantised file you serve** |
    | Serving | A merged folder and one GGUF in a temp directory, gone at shutdown | Merged and quantised for one task, or one base serving many adapters swapped per request |
    | Quantisation | `q4_k_m`, untested after export | Quantised, then re-evaluated: a model that passed at 16-bit and ships at 4-bit has not been tested |
    | Provenance | An adapter card shown in a code block | A card saved beside every adapter, `gaps()` empty, `verify_base()` run at load time |

    ---
    ## 👋 Conclusion

    In this session we:

    - decided whether a task is a fine-tuning task at all
    - let the hardware pick the tool
    - put LoRA, PEFT and QLoRA in their places, attached an adapter, and read
      the one number that separates a LoRA from an accidental full fine-tune
    - trained it until a 350M model stopped improvising and started emitting JSON
    - merged and exported it into something a runtime can serve

    Dana's three people each got an answer. Finance's *"two fields"* is a format,
    which is what fine-tuning is for. Security's *"why does it leave"* is a small
    model on hardware the company owns. The platform team's *"which version is
    running"* is an adapter card.

    Now build 🏗️, ship 🚢, and share 📤
    [this week's challenge](../challenge/README.md).

    ---
    ## 📖 Official Documentation

    | Tool | Used here for | Docs |
    | --- | --- | --- |
    | PEFT | `LoraConfig`, `get_peft_model`, the trainable count, `PeftModel`, `merge_and_unload` | [huggingface.co/docs/peft](https://huggingface.co/docs/peft/index) |
    | PEFT LoRA guide | what `r`, `lora_alpha`, `target_modules` and `modules_to_save` do | [huggingface.co/docs/peft/developer_guides/lora](https://huggingface.co/docs/peft/developer_guides/lora) |
    | Transformers `Trainer` | the CPU training loop and `TrainingArguments` | [huggingface.co/docs/transformers/main_classes/trainer](https://huggingface.co/docs/transformers/main_classes/trainer) |
    | Transformers chat templates | rendering a message pair the way the model was trained | [huggingface.co/docs/transformers/chat_templating](https://huggingface.co/docs/transformers/chat_templating) |
    | Unsloth | `unsloth doctor`, `unsloth train`, `unsloth export` | [unsloth.ai/docs](https://unsloth.ai/docs) |
    | LFM2.5-350M | the base model, its architecture, and its licence | [huggingface.co/LiquidAI/LFM2.5-350M](https://huggingface.co/LiquidAI/LFM2.5-350M) |
    | LoRA paper | the method, and it is readable | [arxiv.org/abs/2106.09685](https://arxiv.org/abs/2106.09685) |
    """)
    return


if __name__ == "__main__":
    app.run()
