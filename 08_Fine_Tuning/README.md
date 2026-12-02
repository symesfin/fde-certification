<div align="center">
  <img src="https://github.com/AI-Maker-Space/LLM-Dev-101/assets/37101144/d1343317-fa2f-41e1-8af1-1dbb18399719" width="200" alt="AI Makerspace logo" />
  <h1>Week 8 — Fine-Tuning</h1>
  <p><strong>⚖️ Fine-tuning in an open-weights world, and adding voice</strong></p>
</div>

---

## 🎯 What you'll be able to do

Decide whether fine-tuning is the right tool (usually it isn't). When it is,
replace your closed model with a fine-tuned open one that passes the evals you
already have.

---

## 🔗 Quicklinks

| # | 📓 Material | What you'll build | ⏺️ Recording | 🖼️ Slides |
| --- | --- | --- | --- | --- |
| S15 | [`LoRA_Fine_Tuning`](./sessions/S15_LoRA_Fine_Tuning.py) | Fine-tune a 350M model on 40 tickets until it emits strict JSON: **Unsloth** with a GPU, **`transformers` + PEFT** on the CPU without one. | [Recording!](https://us02web.zoom.us/rec/share/iB0pAgQxHvzKr_OSDz_sF0BAtoV00bbE-ybYvadQShpQu_aeJGq9qcF3jtPAr_Sw.GnHzXOGoVF76H2vU) <br> Passcode: `#E8nexP6)` | [Slides](https://canva.link/2ilwh7wzgs46dbe) |
| S16 | [`Voice_and_the_Latency_Budget`](./sessions/S16_Voice_and_the_Latency_Budget.py) | Time *your* model to its first sentence, compare three serving setups, and handle interruptions with a state machine. | Coming soon | Coming soon |

| 📝 Technical Challenge | 📁 Feedback |
| --- | --- |
| [**TC8 — Replace your closed model, pass the same harness**](./challenge/README.md) | Coming soon |

---

## 📖 Overview

Your app calls a closed model through someone else's API. This week you try to
replace it with a small open model that you fine-tune yourself. The catch: it
has to pass the same eval harness the closed model passes.

Fine-tuning means training a model a little further on your own examples, so
it changes how it answers. Most of the time it is the wrong tool. If the model
doesn't know a fact, use retrieval. If it answers in the wrong shape, fix the
prompt first. Fine-tuning earns its place when you need the model cheaper,
faster, more consistent, or running on hardware your company controls.

**Session 15 fine-tunes a real model.** We take a 350M-parameter model and
train it on 40 IT tickets until it answers in strict JSON. We use LoRA, which
trains a tiny add-on (well under 1% of the model's parameters) and leaves the
original weights alone. With a GPU we train with Unsloth. Without one, the
same job runs on your CPU with Hugging Face `transformers` and PEFT, and most
of you will be on that path. Then we merge the add-on into the model, export
it as one file a local runtime can serve, and write down what has to travel
with it.

**Session 16 adds voice.** A voice agent is three calls: speech to text, your
model, text to speech. Your existing app is already the middle one. The hard
part is speed. People reply to each other in about 200 ms, and past roughly
800 ms they think something broke. We time your own model to its first
sentence. Then we see that the choice of model, and whether it reasons before
it answers, matters far more than any engineering trick.

**The challenge** is that swap for your own use case. You measure a prompted
open model first and fine-tune only if you still need to. Then you report
quality, cost, latency and where it runs, next to your closed-model baseline.
If it doesn't pass, a clear report of how close you got is a real result.

The big idea this week: **the harness is the referee.** Same tests, same
cases, new model.

---

## 🔑 Required accounts, keys, and setup

**S15 needs this week's packages and a one-time 0.7 GB model download.** No API
key.

```bash
make setup-week W=8
make nb F=08_Fine_Tuning/sessions/S15_LoRA_Fine_Tuning.py
```

- **The notebook picks the path for you.** It trains with Unsloth if
  `unsloth doctor` reports a GPU, and with `transformers` + PEFT on the CPU
  otherwise.
- **`torch.cuda.is_available()` will say `False` whatever you own.** The
  project's torch is CPU-only on purpose. Unsloth (installed per the
  prerequisites) brings its own GPU build.
- **To take the CPU path on a GPU machine,** set `FDE_FORCE_CPU=1`.

> **⚠️ Windows and the GPU path: what may stand between you and `unsloth doctor`.**
> The CPU path needs none of this. If you have an NVIDIA GPU on Windows and
> want the Unsloth path, expect to meet some of these, in roughly this order.
> We met all of them on a Windows 11 Home laptop with an RTX 5090.
>
> 1. **Your antivirus blocks the installer script.** `irm https://unsloth.ai/install.ps1 | iex`
>    fails with *"This script contains malicious content"*. It is a false
>    positive on an open-source installer. First try saving it to a file and
>    running the file: `irm https://unsloth.ai/install.ps1 -OutFile "$env:TEMP\unsloth-install.ps1"`
>    then `powershell -ExecutionPolicy Bypass -File "$env:TEMP\unsloth-install.ps1"`.
>    If that is blocked too, pause real-time scanning for the shortest window
>    your product offers (McAfee: 15 minutes), **download the file again**
>    (the block quarantines it), run it, and let scanning resume on its own.
> 2. **Windows 11 Smart App Control blocks uv's Python.** The installer insists
>    on its own uv-managed Python, which is unsigned, and Smart App Control
>    refuses to run it: the installer says *"uv could not provide Python 3.13"*
>    and the interpreter exits silently with code `0xc0e90002`. No installer
>    flag or mirror changes this. Check Windows Security → App & browser
>    control → Smart App Control settings. Turning it off is a **one-way
>    switch** (Windows will not re-enable it without a reset), so decide with
>    your eyes open; the alternatives are WSL2 (the Linux installer, with
>    marimo and the repo inside WSL) or staying on the CPU path.
> 3. **A managed work laptop may say the same thing with a different name.**
>    An Application Control policy gives the same silent exit; the fix there
>    is an IT exception, not a setting. Write it down in `use_case/ecosystem.md`:
>    it is the GPU question answered by policy rather than by `nvidia-smi`.
> 4. **Open a new terminal after installing.** The installer changes `PATH`;
>    `unsloth doctor` and the marimo launch must come from a shell started
>    after it finished, or the notebook will still report the CPU path.
>
> The download itself is large (the CUDA build of torch plus kernels, several
> GB) and sits on one line for 5–15 minutes with no progress bar. That is
> normal.

**S16** needs a model for the latency measurements.

The challenge is where real hardware may matter. If you have no GPU, renting
one for a few hours costs less than lunch. "We have no GPU" is also a finding
for `use_case/ecosystem.md`.

### Before the sessions

- **Read the LoRA paper's abstract and Figure 1.** Five minutes. Figure 1 is
  the whole idea, and S15 puts it in code.
- **Estimate how many labelled examples you could produce.** Not generate:
  *label*. That number decides whether fine-tuning is open to you more than any
  technique does.
- **Know what your baseline scores.** The challenge compares your fine-tune
  against it, and a fine-tune that beats nothing is not a result.
- **Optional:** skim the Unsloth documentation (linked below). It is the
  shortest path to running a fine-tune of your own afterwards, and it makes
  serving workable on one machine.
- **Time a voice assistant you already use.** Phone, stopwatch, three
  questions. Note the gap between when you stop speaking and the first sound.
  A 400 ms gap feels very different from a 1.2 second one.
- **Interrupt it mid-answer.** Does it stop cleanly, stop late, or ignore you?
  That is barge-in, and S16 Task 5 handles it.
- **Write down the latency ceiling for your own use case.** It doesn't have to
  be voice. Any interactive system has a number past which users give up.

---

## 📚 Recommended reading

- [LoRA: Low-Rank Adaptation of Large Language Models](https://arxiv.org/abs/2106.09685): the original paper, and it is readable
- [QLoRA](https://arxiv.org/abs/2305.14314): how the same idea fits on one consumer GPU
- [Hugging Face PEFT](https://huggingface.co/docs/peft/index): what the library does for you, once you have written it yourself
- [Unsloth documentation](https://docs.unsloth.ai/): the shortest path from understanding LoRA to a fine-tuned model behind an OpenAI-compatible endpoint
- [LoRA Learns Less and Forgets Less](https://arxiv.org/abs/2405.09673): LoRA trails full fine-tuning on hard domain shifts and keeps more of what the model already knew. Read it before you promise anyone a result
- [Response Times: The 3 Important Limits](https://www.nngroup.com/articles/response-times-3-important-limits/): 0.1 s feels instant, 1 s keeps you in flow, 10 s loses attention. From 1993, five minutes long, and still a good basis for a latency budget
- [Whisper](https://arxiv.org/abs/2212.04356): a widely used open speech-recognition model, and what it does and doesn't handle well
- Universals and cultural variation in turn-taking in conversation, Stivers et al., PNAS 2009 (`10.1073/pnas.0903616106`): the gap between speakers is around 200 ms in every language studied, which is where the voice budget comes from. The publisher blocks direct links, so search the DOI

---

## 🏗️ Build | 🚢 Ship | 📤 Share

### 🏗️ Build
A LoRA fine-tune of a real 350M model, with the parameter arithmetic visible.
Then a latency budget for voice.

### 🚢 Ship
Fine-tune an open model until it beats the numbers your eval suite already
records, and work out what it costs to run compared with what you pay an API
today. See [`challenge/README.md`](./challenge/README.md).

### 📤 Share
Show your boss the cost difference!

---

## 📊 What the notebooks measure

Notebooks ship without outputs, so this is where the numbers live for anyone
reading on GitHub.

### Session 15 — LoRA on a real model

**The parameter arithmetic, which is the whole argument for LoRA:**

| Layer | Rank | Full fine-tune | LoRA | You train |
| --- | :---: | ---: | ---: | ---: |
| 4096×4096 | 4 | 16,777,216 | 32,768 | **0.20%** |
| 4096×11008 | 16 | 45,088,768 | 241,664 | **0.54%** |

**S15 fine-tunes a real model with whichever tool your machine supports:
Unsloth if `unsloth doctor` sees a GPU, `transformers` + PEFT on the CPU if
not.** Same 350M model (`LiquidAI/LFM2.5-350M`), same 40 tickets, same knobs
(rank 8, alpha 16, `q_proj`/`v_proj`, 60 steps of batch 2 × 4), measured on one
machine (AMD Ryzen AI Max+ 395, Radeon 8060S via Unsloth's ROCm build):

| | Unsloth, GPU | PEFT, CPU |
| --- | --- | --- |
| Trainable parameters | **172,032 of 354,656,000 — 0.049%** | the same |
| 60 steps | 105 s in the notebook, model load included (a cold first run spent 39 s compiling GPU kernels before step 1) | 85 s |
| Loss | 3.43 → 0.0041 | 2.68 → 0.0038 |
| Held-out tickets: right keys, id right | 0/4 before → **4/4** | 0/4 before → **4/4** |
| Adapter | 0.69 MB, recorded as `qlora` (4-bit by default) | 0.69 MB |

<sub>A fast desktop CPU. Expect a laptop CPU to take several minutes.</sub>

- **The adapter moves between tools.** The one Unsloth trained on the GPU
  loads onto a float32 CPU model with plain PEFT. The merged model agrees with
  base-plus-adapter to within 5e-5.
- **One extra argument fakes a LoRA.** Adding
  `modules_to_save=["embed_tokens"]` takes the trainable count from 172,032 to
  **67,280,896 (15.95%)**. The adapter-site count stays at 12. Only the
  trainable total catches it.
- **The served file doesn't say it's yours.** Exported to GGUF (`q4_k_m`), the
  merged model is **229 MB** beside the **0.69 MB** adapter, and it is called
  `LFM2.5-350M.Q4_K_M.gguf`.

**Serving decides whether the fine-tune ships.** S15 closes on the choices that
change latency and memory more than any hyperparameter:

- Merge the adapter (base-model speed, one set of weights per task), or keep it
  separate (many adapters, one loaded base, swapped per request).
- GGUF for `llama.cpp`, or AWQ/GPTQ for GPU servers.
- A model quantised *after* you evaluated it has not been evaluated.

### Session 16 — voice and the latency budget

Human turn-taking is ~200 ms. Past ~800 ms, people think something broke. S16
measures your own model's share of that, using *time to first sentence* (when
speech can start), not time to the full answer.

**Three real configurations, measured the same way** (same prompt, median of five
streamed turns, time to first sentence):

| Configuration | First sentence | vs 800 ms |
| --- | ---: | --- |
| Qwen3.6-35B-A3B, Q8 GGUF on llama.cpp, local, **thinking on** | 15,307 ms | 19× over |
| DeepSeek-V4-Flash on vLLM, remote, unquantised, **thinking on** | 2,591 ms | 3× over |
| The **same local model**, thinking **off** | **342 ms** | **inside** |

<sub>One machine, one afternoon. The ordering holds up; the milliseconds will not match yours.</sub>

**The levers are two orders of magnitude apart:**

| Lever | Worth |
| --- | ---: |
| Whether the model reasons before answering | **~15,000 ms** (98% of that config; 143× on first token) |
| Serving stack and model choice | **~12,000 ms** |
| Streaming and pipelining | ~500 ms, roughly constant |
| Tighter silence detection | a few hundred ms |

- **Local was 6× *slower* than remote.** The network hop is noise next to model size, quantisation, and the runtime.
- **Shorter answers are not faster answers.** Capping output does not cap
  thinking.
- **You choose your way into a voice budget.** Pipelining can't get you there.
  That makes voice a strong case for fine-tuning: a small model that
  matches a big one on your task is a latency win.

### Terms you'll meet

| Idea | The one-sentence version | Where it comes up |
| --- | --- | --- |
| **Fine-tuning** | Training a model further on your own examples so it changes how it answers | S15 Introduction, and the decision table in Task 1 |
| **Weight matrix** | A layer is a matrix multiply. Training changes the matrix | S15 Task 3, the LoRA intro |
| **Gradient descent** | Nudging parameters in the direction that lowers the loss, over and over | S15 Task 4, the loss curve |
| **Matrix rank** | How many independent directions a matrix actually spans | S15 Task 3, why the adapter can be thin |
| **Low-rank decomposition** | A big matrix approximated by two thin ones multiplied together | S15 Task 3, `ΔW = B @ A` and the strips diagram |
| **Frozen base weights** | The original model is not modified. Only the adapter trains | S15 Task 3, what `get_peft_model` does |
| **LoRA** | Fine-tuning that trains two thin matrices beside each chosen weight matrix and leaves the original frozen | S15 Task 3, and the whole of Tasks 4–5 |
| **Adapter** | The small file LoRA produces. Useless without the base model it was trained against | S15 Task 4 (written) and Task 5 (shipped) |
| **Rank (`r`)** | How thin those two matrices are. Lower rank means fewer parameters and less room to memorise | S15 Task 3, the `LoraConfig` table, and Question #2 |
| **QLoRA** | LoRA on a base model loaded in 4-bit, so it fits in less memory | S15 Task 3, and the Unsloth default in Task 2 |
| **Merging** | Folding the adapter into the base weights, so inference costs what the base model costs | S15 Task 5, `merge_and_unload()` |
| **GGUF** | A single-file model format that `llama.cpp` and Unsloth Studio serve | S15 Task 5, the export |
| **Catastrophic forgetting** | Training on new data degrades what the model already knew | S15 Task 4, "what it did and did not learn", and the challenge |
| **STT / TTS** | Speech to text, and text back to speech | S16 Task 1 |
| **Turn-taking gap** | The roughly 200 ms people leave between speakers, and the origin of the voice budget | S16 Task 2 |
| **Time to first token** | How long before the model starts producing output, not when it finishes | S16 Task 3, the first row of the table |
| **Time to first sentence** | How long until the model has produced enough text for speech to start | S16 Task 3, the number the whole session is about |
| **Streaming** | Sending partial results as they are produced, not all at the end | S16 Task 3, "what streaming saved you", and lever 3 in Task 4 |
| **Pipelining** | Starting the next stage before the previous one finishes | S16 Task 2, the streamed row of the budget |
| **Voice activity detection** | Deciding when the user has stopped talking | S16 Task 2 (the silence row) and Task 5 (the harness) |
| **Barge-in** | The user interrupts mid-response, and everything stops | S16 Task 5, row four of the `VoiceTurn` log |
| **Reasoning before answering** | A model that thinks first pays for it before the first token. Capping output does not cap it | S16 Task 4, lever 1 |
| **Quantisation / serving runtime** | The same weights, made smaller or served differently. Either changes latency more than any prompt does | S16 Task 4, lever 2, and S15 Task 5 |

---

## 🧭 Where this connects

**What the market calls this.** Job descriptions rarely use the words a
syllabus uses. This week is advertised as **post-training**, and also as
**PEFT** and **model customisation**. "LoRA" is almost never printed as a
keyword, and SFT is another umbrella term you'll see.
The arithmetic is the one you did here.

**Back to Week 1:** the five golden examples are the acceptance bar.

**Back to Week 2:** open weights are what you fine-tune, and the synthetic data
is what you fine-tune on.

**Back to Week 4:** **the harness is the referee.** Same tests, same
denominator, new model.

**Back to Week 6:** a smaller local model gives you logit access, so
constrained decoding becomes available where it was not. Voice also pushes you
**down** the guardrail ladder. A one-second LLM judge doesn't fit an 800 ms
budget, so you are left with constrained decoding and rules.

**Forward to Week 9:** an adapter inherits its base model's licence, and Week 9
has the task.
