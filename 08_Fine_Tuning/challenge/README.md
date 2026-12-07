# Technical Challenge 8 — Replace the model, keep the numbers

> **Read first:** your Week 4 baseline run at
> [`use_case/evals/baseline.json`](../../use_case/evals/). That artifact is what
> you have to beat, and you do not get to change it now.

Replace the closed-source model in your application with an appropriately
sized, fine-tuned open-source model, and **pass the same eval harness**.

<table>
  <tr><td width="110"><strong>Outcome</strong></td>
  <td>An open model running your use case at comparable quality, with the cost and latency difference measured.</td></tr>
  <tr><td><strong>Due</strong></td>
  <td>End of Week 8.</td></tr>
</table>

---

## The rule that makes this hard

**Same harness. Same cases. Same denominator.**

You may not adjust the eval to fit the new model. If you find a real bug in a
scorer, fix it and **re-run the closed-model baseline too**, so both are
measured the same way. Anything else is moving the goalposts, and Week 5's
critique room would spot it in about ten seconds.

You can check this in code:

```python
from helpers import harness

candidate = harness.run(cases, open_model_system, SCORERS, name="week8-finetuned")
print(harness.compare(harness.load("use_case/evals/baseline.json"), candidate))
```

If you grew the golden set since Week 4 (and you should have), `compare()`
reports **NOT COMPARABLE** and gives you no delta. Re-run the closed-model
baseline against the current suite, which is what the rule above asks anyway.
Once the case set has moved, "we beat Week 4" is easy to say and cannot be
checked, so the tool refuses to say it for you.

---

## Do this in order

### 1. Measure the prompted open model first

Before training anything, run your harness against a small open model with a
good prompt. Write the number down.

**Don't skip this step.** Without it you can't tell whether your
fine-tune helped, because you don't know what you were improving on. Sometimes the
gap is small enough that you don't need to train at all. That's a great
result, and much cheaper to ship!

### 2. Pick a size

| Model | Size | When |
| --- | --- | --- |
| `LiquidAI/LFM2.5-350M` | 0.7 GB | Narrow, well-specified tasks. Start here |
| `LiquidAI/LFM2.5-1.2B-Instruct` | 2.3 GB | The usual sweet spot |
| `Qwen/Qwen3-1.7B` / `Qwen3-4B` | 4–8 GB | More headroom, still laptop-adjacent |
| `google/gemma-4-E4B-it` | 16 GB | Needs real hardware |

**Go smaller than you think.** "Appropriately sized" means the smallest model
that passes.

### 3. Fine-tune, if you still need to

Session 15 does this end to end on a 350M model, with whichever tool your
machine supports:

- **With a GPU:** `unsloth train`, with `r`, `alpha` and `target_modules` as
  flags, then `unsloth export -f gguf` to serve the result.
- **Without one:** PEFT's `LoraConfig` and the `transformers` `Trainer`, on the
  CPU.

Start from that code, not a blank page.

Sweep the rank. Take the **smallest** one that passes, not the best-scoring
one. Extra rank is room to memorise your training set.

**Convert your data first, and look at what you converted.** Your training
set is Week 2's synthetic output plus anything real you can use, and it is
*not* in the shape a trainer wants. Week 2 writes `{"input", "output", "why"}`.
The `why` field is the generator's note to *you* about why the example is
good. The model should never say it.

Hand that file to `unsloth train` unchanged and it does not fail. It reports

```
Dataset formatted successfully (20 samples, unknown)
Training on full sequences (including prompts)
```

and then trains on a concatenation it could not identify, `why` included,
with no line between the prompt and the answer. You get an adapter that
explains itself in its output, and nothing errors.

So convert explicitly, to one message pair per line:

```json
{"messages": [{"role": "user", "content": "<your input>"},
              {"role": "assistant", "content": "<your output>"}]}
```

Pass `--train-on-completions` if you want the loss on the answer only. That
is what Session 15's CPU path does when it masks the prompt with `-100`. **The
default is the other way round.** Make the choice on purpose, and record the
file's hash on the adapter card. That field exists for exactly this.

### 4. Report all four numbers

| | Closed baseline | Open, prompted | Open, fine-tuned |
| --- | --- | --- | --- |
| Eval score | | | |
| Cost per 1k requests | | | |
| p95 latency | | | |
| Where it runs | | | |

Don't skip the last row. "On our own hardware" is the answer Week 9 needs.

---

## Submission

- [ ] Open model running your use case.
- [ ] **The same Week 4 harness**, unmodified — or modified for both.
- [ ] `harness.compare(baseline, candidate)` output pasted in, reporting
      COMPARABLE. If it says otherwise, the re-run of the closed baseline
      against the current suite, and both numbers.
- [ ] All four numbers, all three columns.
- [ ] Rank sweep, with the smallest passing rank chosen and why.
- [ ] An **adapter card** beside the weights: `helpers.adapter.AdapterCard`,
      saved as JSON and committed, with `card.gaps()` empty. It records:
      - the base model *and its geometry*, so `verify_base()` can refuse to
        load the adapter onto the wrong base later
      - the training data and its hash
      - the base licence your adapter inherits
      - both eval numbers
- [ ] The decision in `use_case/decisions.md`, including what you rejected.
- [ ] Your Week 6 injection regression still passes. **New model, new
      behaviour.** This is when old vulnerabilities can come back.

**Strongly recommended**

- [ ] A latency budget from Session 16, even if you are not doing voice. It
      makes you find out your p95.
- [ ] If you now have logit access, revisit Week 6's Level 0. Constrained
      decoding may now be available.

---

## If it does not pass

**That's a legitimate outcome, and a clear report is worth more than a
marginal pass.** Answer:

- **How close?** "Within 4 points on 60 cases" is a very different
  conversation from "half".
- **Which cases fail?** If they cluster, you have found the boundary of what a
  small model can do for your task. That's a real finding.
- **What would close it?** More data, a bigger model, better retrieval, or
  splitting the task so only the hard part needs the big model. **Hybrid
  routing is often the right production answer.**
- **Does the cost saving justify the gap?** Sometimes 3 points for 90% less
  cost is clearly the right call. Saying so is exactly the FDE judgement we
  are building.

---

## If you get stuck

**"I have no GPU."** You can still train. Session 15's CPU path fine-tunes a
350M model with PEFT in 85 seconds on a fast desktop CPU (60 steps, 40
examples, behaviour visibly changed). Expect several minutes on a laptop.
Start there and scale up only if the eval says you must. If training a model
big enough for *your* task is impractical on your hardware, report the
*prompted* open-model numbers and say what you would need. That's a Week 9
finding, not a failure.

**"`torch.cuda.is_available()` says False and I definitely have a GPU."** You
probably do. **This project pins a CPU-only torch on purpose**, so that call
returns `False` inside the project environment whatever hardware you own. It
tells you which wheel was installed, not what is in your machine. Check
`nvidia-smi`, or `rocm-smi` and `lspci | grep -i vga` on AMD. Unsloth manages
its own Python and brings its own build, which is why it finds the GPU when
the project environment can't.

**"`unsloth train` failed with `path escapes root`."** `--output-dir` is
sandboxed: it must resolve under `~/.unsloth/studio/outputs`. Pass a plain name
like `my-adapter`, not an absolute path.

**"I asked for LoRA and the adapter says `qlora`."** `--load-in-4bit` defaults
on, so the base is loaded in 4-bit and you trained a QLoRA. Usually what you
want; pass `--no-load-in-4bit` if it is not.

**"`adapter_config.json` names a base model I never typed."** Expect that.
Ours came back as `…-unsloth-bnb-4bit`, not the name on the command line. The
adapter records the base it was actually built against: the merge hazard from
Session 15, showing up in your own output. Put the string it reports on the
adapter card, not the one you typed.

**"bitsandbytes is warning about ROCm."** `No prebuilt binary for ROCm 7.13,
loading ROCm 7.2 instead` is a warning, not an error. Training proceeds.

**"My fine-tune scores worse than the prompted version."** Usually
it's too little data, too high a rank, or too many epochs, and the adapter
memorised your training set. Check whether the failures are on cases that
resemble training data. If they are not, you overfitted.

**"I can't download the weights."** Record it in `use_case/ecosystem.md` and
use whatever your firm's internal registry offers instead. That constraint is
the Week 9 conversation, a week early.
