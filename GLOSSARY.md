# Glossary

Every term the course leans on, in one place, alphabetically — with the week
where it first bites. Each line is the same one-sentence version that appears
in that week's README under *Terms you'll meet*; this file just collects them,
so you can look something up without remembering which week introduced it.

None of these needs to be known in advance. If a session uses a word before
this file defines it, that is a bug in the course — say so in the notebook
feedback form.

| Term | The one-sentence version | Where it bites |
| --- | --- | --- |
| **A schema as a contract** | The same type definition used by the API, the tests, and the eval harness, so they cannot disagree | Week 1: S2 discussion, and TC1 Step 5 |
| **Adapter** | The small file LoRA produces. Useless without the base model it was trained against | Week 8: S15 Task 4 (written) and Task 5 (shipped) |
| **Agent vs. pipeline** | An agent decides its own next step; a pipeline follows the steps you wrote | Week 1: S2 discussion, which is the argument of that session, and TC1 Step 6 |
| **Agentic RAG** | The agent can run several chunk searches and reformulate between them, but only ever sees ranked chunks | Week 3: S5 Task 1 |
| **Attack search** | Optimising an attack string instead of hand-writing it | Week 6: S11 Task 2 |
| **Authentication vs. authorisation** | Who are you, versus what may you do. Different systems, different owners | Week 9: S18 Task 1 |
| **Barge-in** | The user interrupts mid-response, and everything stops | Week 8: S16 Task 5, row four of the `VoiceTurn` log |
| **Baseline** | What you are beating; without one, "84%" is unanchored | Week 5: S9, the second question |
| **Batching** | Serving several requests through one forward pass, multiplying the cache by requests in flight | Week 2: S3, the hardware section |
| **Bootstrap interval** | Resample your results thousands of times to see how much the number would move with a different sample of the same size | Week 4: S7 Task 5 |
| **Bounded retry** | A loop that gives up after N attempts and says why it stopped | Week 7: S14 Task 3 |
| **CA bundle** | The list of authorities your tools trust; Python's is not your operating system's | Week 1: The remediation you will need if Task 1 shows your employer's name |
| **Canary** | A made-up secret whose only job is to be easy to detect, so a leak is a substring check | Week 6: S11 Task 1 |
| **Capability calls** | How many times the underlying function actually ran: the work, as opposed to the loop | Week 5: S10 Task 5, the column to read first (deep dive: Task 7) |
| **Capability report** | Pass rate per capability rather than overall — the artifact a stakeholder reads, and the baseline a change is compared against | Week 4: S8 Task 2 |
| **Catastrophic forgetting** | Training on new data degrades what the model already knew | Week 8: S15 Task 4, "what it did and did not learn", and the challenge |
| **Chance floor** | What a metric would read if the thing it measures were absent; a number sitting on it is not a signal | Week 4: S7 Bonus 1 |
| **Character n-gram Jaccard** | Overlap between two texts' sets of 4-character shingles — a model-free near-duplicate detector | Week 2: S4 Task 4 |
| **Checker** | The code that runs the acceptance criteria and decides when the loop stops | Week 7: S14 Task 2 |
| **Chunking** | Long documents are split before indexing — here at every `##` heading — because one entry for forty pages means nothing specific | Week 3: S5 Task 1, and most retrieval bugs anywhere |
| **CI/CD** | Build, test, push, deploy, automatically | Week 9: S17 Task 5 |
| **Classifier** | A small model that labels text as allowed or not, trained from examples | Week 6: S12 Level 2 |
| **Clear ask** | A named person and a specific request | Week 10: S20 §7 |
| **Code Mode** | The model writes code that calls your function, instead of emitting a tool call | Week 5: S10 Way 5 |
| **Constrained decoding** | Restricting generation to what a schema or grammar allows | Week 6: S12 Level 0 |
| **Container vs. image** | The image is the filesystem. The container is a running instance of it | Week 9: S17 Task 1 |
| **Context degradation** | Long agent sessions pile up confusion, so later turns are worse than earlier ones | Week 7: S14, the reason the loop restarts |
| **Context window** | The fixed amount of text a model can read at once | Week 7: Why memory exists at all |
| **Context window cost** | Every tool definition, and every result a tool returns, takes up tokens on every request | Week 5: S10 Way 2, and the whole of Task 5's sweep (deep dive: Task 8) |
| **Contextual precision / recall** | Of the chunks retrieved, how many were needed (precision); of the chunks needed, how many were retrieved (recall) — the retrieval half of a RAG score | Week 4: S7 Task 1 |
| **Contrastive learning** | Pull matched pairs together and push mismatched ones apart, so two kinds of thing land in one comparable space — CLIP's text and image towers | Week 3: S6 Task 4 |
| **Data boundary** | A line your data may not cross: region, tenancy, classification or vendor | Week 9: S18 Task 4 |
| **Data residency** | Where data is physically stored, which may be legally mandated | Week 9: S18 Task 4 |
| **Datasheet** | The document that says where a dataset came from and what it cannot validate | Week 2: S4 Task 7 |
| **Declarative configuration** | You describe the state you want, and the system makes reality match it | Week 9: S17 Task 2 |
| **Denominator** | A percentage without *out of how many, of what* is not a number | Week 10: S20 §3 |
| **Deny-list vs. isolation** | Blocking known-bad routes vs. making escape gain nothing; only the second holds on a Turing-complete language | Week 6: S11 Task 5 |
| **Detection lag** | How long a window-based detector waits before it can fire. Short windows alert on noise; long ones let regressions run | Week 10: S19 Task 3 |
| **Deterministic scorer** | A function comparing output to expected with no model involved | Week 4: S7 Task 3 |
| **Direct Corpus Interaction (DCI)** | The agent lists, searches and reads the pages itself; no retriever selects context on its behalf | Week 3: S5 Task 1 |
| **Direct vs. indirect** | Direct: the user types it. Indirect: it arrives in something the model reads | Week 6: S11 Task 3, the one that matters |
| **Drift detection** | Comparing a recent window against an established baseline | Week 10: S19 Task 3 |
| **End-to-end / trajectory / component** | The three levels an agent can be scored at: the final answer, the path of tool calls, each call's arguments | Week 4: S8's opener |
| **Exact match / F1** | Two ways of scoring partial correctness, and they disagree | Week 4: S7 Task 3, and the ladder in Task 5 |
| **Fail closed** | A rung that errors blocks instead of allowing, so an outage cannot switch the guardrail off | Week 6: S12 Tasks 3 and 6 |
| **Faithfulness** | What fraction of an answer's claims the retrieved context actually supports — in DeepEval's default, *does not contradict* | Week 4: S7 Task 1, where DeepEval computes it |
| **Fine-tuning** | Training a model further on your own examples so it changes how it answers | Week 8: S15 Introduction, and the decision table in Task 1 |
| **First page stands alone** | Most people will not read past it, so write it for them | Week 10: S20, Who this goes to |
| **Forward pass** | One run of the network over the input, producing a score for every vocabulary token at the next position | Week 2: S3 Task 1, and Task 7's generation loop |
| **Frozen base weights** | The original model is not modified. Only the adapter trains | Week 8: S15 Task 3, what `get_peft_model` does |
| **G-Eval** | A judge that writes its own evaluation steps from a one-sentence criterion, then scores with them; DeepEval's rubric judge | Week 4: S7 Tasks 1 and 6, S7 Bonus 1 |
| **Generated artifacts** | A file built from another file is never hand-edited or hand-merged — it is regenerated | Week 1: S1 Task 2, and the only correct way to resolve an `.ipynb` conflict |
| **GGUF** | A single-file model format that `llama.cpp` and Unsloth Studio serve | Week 8: S15 Task 5, the export |
| **Golden examples** | Inputs paired with outputs a human judged correct, written before any system exists | Week 1: S2 discussion, and TC1 Step 7 |
| **Gradient descent** | Nudging parameters in the direction that lowers the loss, over and over | Week 8: S15 Task 4, the loss curve |
| **Ground truth** | The answer a human judged correct, recorded before the system ran | Week 4: S7 intro, and Question #1 |
| **Guardrail vs. evaluator** | In the request path and blocking, or after the fact on a sample | Week 6: S12 Task 6 |
| **Harness validation** | Testing the test — feeding it agents you know are broken and checking it notices | Week 4: S8b Task 4 |
| **Idempotent restart** | Every iteration starts from the same state, so the results are comparable | Week 7: S14 Task 4 |
| **Infrastructure as code** | The infrastructure is a file in the repository, reviewed like code | Week 9: S17 Task 3 |
| **Inverted index / BM25** | Terms that are frequent here and rare everywhere are the informative ones; how search worked before embeddings | Week 3: S5 Task 1 |
| **Keyframe** | One sampled frame standing in for a window of video, attached to the transcript segment it belongs to | Week 3: S6 Task 8 |
| **KV cache** | The per-request memory that lets token 200 cost one forward pass instead of two hundred; it is what you provision alongside the weights | Week 2: S3, the hardware section |
| **Leak (inward)** | Your evaluation set drawn from the same data the system was tuned on, so the score measures self-consistency | Week 2: S4 Task 6 |
| **Leak (outward)** | A distinctive string from your seeds surviving into data you will share | Week 2: S4 Task 6 |
| **Limitations as credibility** | Naming what you did not measure is what makes the rest believable | Week 10: S20 §3 |
| **Liveness and readiness probes** | "Is it alive?" and "is it ready for traffic?" are different questions with different answers | Week 9: S17 Task 2 |
| **LLM judge** | A model evaluating another model's input or output against a policy | Week 6: S12 Level 3 |
| **LLM Wiki** | A knowledge base kept as Markdown pages with stable names, headings and an index page a model can read — a course term, not a protocol | Week 3: S5 Task 1, and the precondition for the second approach |
| **LLM-as-judge** | Using a model to score outputs a function cannot score | Week 4: S7 Task 4 |
| **Logit** | The raw score for each candidate next token, before it is turned into a probability | Week 2: S3 Task 1 |
| **Logits and masking** | Set a token's probability to zero and the model cannot emit it | Week 6: S12 Level 0 |
| **LoRA** | Fine-tuning that trains two thin matrices beside each chosen weight matrix and leaves the original frozen | Week 8: S15 Task 3, and the whole of Tasks 4–5 |
| **Low-rank decomposition** | A big matrix approximated by two thin ones multiplied together | Week 8: S15 Task 3, `ΔW = B @ A` and the strips diagram |
| **Machine-checkable criterion** | A test, a schema or a compiler: something that returns pass or fail with no human involved | Week 7: S14 Task 2 |
| **Matrix rank** | How many independent directions a matrix actually spans | Week 8: S15 Task 3, why the adapter can be thin |
| **Merging** | Folding the adapter into the base weights, so inference costs what the base model costs | Week 8: S15 Task 5, `merge_and_unload()` |
| **Mixed audience** | Several readers with different questions, each reading to a different depth | Week 10: S20, Who this goes to |
| **Modality gap** | In a shared image–text space, text vectors cluster apart from image vectors, so a text query sits closer to any text than to the right image | Week 3: S6 Task 4, and why one mixed collection is fragile |
| **Model licence** | What you may *do* with weights you can download | Week 9: S18 Task 6 |
| **Mount** | Put one MCP server behind another under a namespace, so clients see one endpoint | Week 5: S10 Way 4 |
| **Namespace** | The label a store files memories under; putting the user in it keeps users apart | Week 7: S13 Tasks 1 and 5 |
| **Note accumulation** | The only thing carried from one iteration to the next is what was written down | Week 7: S14 Tasks 3 and 5 |
| **Open weights** | A model whose parameters you can download and run yourself | Week 2: S3 Task 7 onward |
| **OpenAPI document** | The machine-readable description an HTTP API already publishes; FastMCP generates tools from it | Week 5: S10 Way 6 |
| **origin and upstream** | Your fork is where you push; the course repository is where you pull updates from. Different remotes, different jobs | Week 1: S1 Task 2 |
| **Parallel tool calls** | A model can request several tools in one turn, so N tools need not mean N round trips | Week 5: S10 Task 5, where you check whether yours does (deep dive: Task 7) |
| **`pass^k`** | The chance that *k* consecutive attempts all succeed; what a user experiences, rather than a rate | Week 4: S8b Task 5 |
| **Percentile latency** | p50 is the typical wait; p95 is what your unhappy users experience | Week 10: S19 Task 3. Always report p95 |
| **Pipelining** | Starting the next stage before the previous one finishes | Week 8: S16 Task 2, the streamed row of the budget |
| **Pod / Deployment / Service** | The running unit, the thing that keeps N of them alive, and the stable address in front | Week 9: S17 Task 2 |
| **PodDisruptionBudget** | How many pods must stay up while the platform team drains a machine | Week 9: S17 Task 2 |
| **Policy layer** | Authorisation in code (role, limit, data class) with no probability in it | Week 6: S12 Level 4 |
| **Precision and recall** | False positives block real users; false negatives are the incident | Week 6: S12 throughout: the ladder's trade-off |
| **Pricing the uncertainty** | Say which parts are predictable and which are not. People accept a range, not a surprise | Week 10: S20, Scoping and pricing |
| **Progressive disclosure** | Load the detailed instructions only once the capability is selected | Week 5: S10 Way 2 |
| **Promoting on noise** | Shipping a canary on a small sample. A difference without an interval is not a difference | Week 9: S17 Task 6 |
| **Prompt caching** | A hosted provider keeping a processed prompt *prefix* and charging far less to reuse it | Week 2: S3 Task 9 |
| **Prompt injection** | Untrusted text reaching the model is treated as instructions, because the model cannot tell the difference | Week 6: The premise of S11 |
| **Prototyping vs backtesting data** | Generated to exercise a pipeline, versus drawn from real outcomes and able to support a production number | Week 2: S4 Task 1, and the datasheet |
| **Provider abstraction** | One calling convention over many model vendors, so the vendor is a config value | Week 1: S1 Task 4 |
| **QLoRA** | LoRA on a base model loaded in 4-bit, so it fits in less memory | Week 8: S15 Task 3, and the Unsloth default in Task 2 |
| **Quantisation / serving runtime** | The same weights, made smaller or served differently. Either changes latency more than any prompt does | Week 8: S16 Task 4, lever 2, and S15 Task 5 |
| **Ralph loop** | A fresh agent restarted from the spec each iteration, carrying only short notes | Week 7: S14 Task 3 |
| **Rank (`r`)** | How thin those two matrices are. Lower rank means fewer parameters and less room to memorise | Week 8: S15 Task 3, the `LoraConfig` table, and Question #2 |
| **Reasoning before answering** | A model that thinks first pays for it before the first token. Capping output does not cap it | Week 8: S16 Task 4, lever 1 |
| **Reciprocal Rank Fusion** | Merge ranked lists by giving each item `1/(k + rank)` from every list and summing — ranks compare, raw scores from different embedders do not | Week 3: S5 Task 5, S6 Task 5 |
| **Redaction** | Logging the shape of a request without its content | Week 10: S19 Task 5 |
| **Regression** | A change that improves one thing and quietly breaks another — the reason the harness exists at all | Week 4: Every later week |
| **Regression test** | Every attack that worked, kept forever, run on every change | Week 6: The deliverable |
| **Retrieval as memory** | Store facts outside the context window and fetch them when they're relevant | Week 7: S13 Task 2 |
| **Rolling / canary / shadow** | Replace gradually, expose a small share of real users, or mirror traffic and discard the answers | Week 9: S17 Task 6 |
| **SAML vs. OIDC** | Two protocols for the same job. SAML is older XML. OIDC is JSON, built on OAuth 2.0 | Week 9: S18 Task 2 |
| **Sampling** | Choosing one token from those probabilities — the only place randomness enters | Week 2: S3 Tasks 2–6 |
| **Saturation** | The concurrency past which throughput stops rising and only latency does | Week 10: S19 Task 4 |
| **Scenario** | A goal plus information the user has but will not volunteer unless asked, with its own success check | Week 4: S8 Task 1; composed from atoms in S8b Task 1 |
| **Scoping by outcome** | "Get it to 95% and into the CRM" can be scoped. "Add features" can't | Week 10: S20, Scoping and pricing |
| **Seed** | The number that makes a random choice repeatable | Week 2: S3 Task 6; Legal's requirement |
| **Semantic conventions** | Agreed attribute names, so tools you did not write can read your traces | Week 10: S19 Task 2 |
| **Separation and agreement** | The two halves of checking a judge — does it rank known-bad below known-good, and does it score the way a person would | Week 4: S7 Task 4, the step everyone skips |
| **Service account** | A non-human identity your application runs as | Week 9: S18 Task 3 |
| **Silent regression** | Quality falls with no error, no exception, and no alert | Week 10: S19 Task 3, the point of the session |
| **Simulated user** | A model playing a person with a goal, talking to your system so the test can run without a human | Week 4: S8b Tasks 2 and 5; `helpers.simulation` |
| **Softmax** | The step that turns logits into probabilities that sum to one | Week 2: S3 Task 1 |
| **Span** | A timed unit of work, with a name, a status, and attributes | Week 10: S19 Task 1 |
| **Spec** | A goal, acceptance criteria a machine can check, and constraints | Week 7: S14 Task 1 |
| **Spec-driven development** | Writing the acceptance criteria before the implementation, precisely enough to check | Week 7: S14 Task 1 |
| **SSO** | One login across many applications | Week 9: S18 Task 2 |
| **Stateless model** | The model remembers nothing between calls. Your application holds the state and sends it again | Week 7: Why memory exists at all |
| **stdio / JSON-RPC** | The transport most local MCP servers speak | Week 5: S10 Way 4 |
| **Streaming** | Sending partial results as they are produced, not all at the end | Week 8: S16 Task 3, "what streaming saved you", and lever 3 in Task 4 |
| **STT / TTS** | Speech to text, and text back to speech | Week 8: S16 Task 1 |
| **Subagent** | A separate model invocation with its own context, returning a summary | Week 5: S10 Way 3 |
| **Supersede on write** | When a fact about a subject changes, replace the old entry so only one is live | Week 7: S13 Task 2 |
| **Switch condition** | The trigger under which you would change the decision; without one, a decision is a preference | Week 5: TC5 Step 6 |
| **Terraform state** | The record of what has actually been provisioned. Losing it is a bad day | Week 9: S17 Task 3 |
| **The denominator** | A score means nothing without *on how many, of what* | Week 5: S9, minute 2–3.5, and the first question the room asks |
| **The docstring is the interface** | The model chooses a tool by reading its description, so that text works as the API | Week 5: S10 Way 1 onward |
| **The lethal trifecta** | Private data + untrusted content + a way out = exfiltration; remove one leg | Week 6: S11 Task 3, Question #4 |
| **The secrets ladder** | Hardcoded in the image, then an env var, then a secret store at runtime, then workload identity with no secret at all | Week 9: S18 Task 3 |
| **Time to first sentence** | How long until the model has produced enough text for speech to start | Week 8: S16 Task 3, the number the whole session is about |
| **Time to first token** | How long before the model starts producing output, not when it finishes | Week 8: S16 Task 3, the first row of the table |
| **TLS and certificate chains** | Your client trusts a server because a certificate authority it already trusts signed that server's certificate | Week 1: S1 Task 1 — the "Signed by" column |
| **TLS interception** | A corporate proxy terminates your encrypted connection, reads it, and re-signs it with the firm's own CA | Week 1: S1 Task 1, and every failed `pip install` for the rest of your career |
| **Token** | The unit a model reads and writes — usually a word piece; 30 tokens is roughly 20 words | Week 2: S3 intro, and every count in Task 9 |
| **Tool / function calling** | The model emits a structured request; your code runs it and returns the result | Week 5: S10 Way 1, and the foundation of the other five |
| **Tool-calling loop** | The model asks for a tool, the code runs it and returns the result, and the model decides whether to ask again or answer — with a turn budget | Week 3: S5 Task 2 |
| **Tool-description injection** | A tool's description is text the model follows, so one you did not write can carry instructions | Week 6: S11 Task 5 |
| **Top-k** | Retrieval always returns the *k* best matches — there is no "nothing matched" | Week 3: S5 Task 1, S6 Task 3 |
| **Trace** | The ordered record of every tool call, its arguments and what came back; what an auditor replays and what a cost line is built from | Week 3: S5 Tasks 2–4 |
| **Trace** | Spans linked by parent id into a tree for one request | Week 10: S19 Task 1. The parent id is what makes it useful |
| **Trajectory** | The full sequence of turns, tool calls with their arguments, and results — not just the final output | Week 4: The premise of S8, drawn at the top; S8b Task 2 records it |
| **Turn-taking gap** | The roughly 200 ms people leave between speakers, and the origin of the voice budget | Week 8: S16 Task 2 |
| **Unit economics** | Cost per request × requests, against the cost of the work being replaced | Week 1: S2 discussion, and TC1 Step 13 |
| **Unit economics** | Cost per request at your volume, against the human cost of the work it replaces | Week 10: S20 §4 |
| **UTCP** | A manifest describing an existing HTTP API so the client calls it directly | Week 5: S10 Way 6 |
| **Value vs. membership** | `x in {a, b, c}` passes for every constant. `x == expected` checks the value | Week 7: S14 Task 2 |
| **Variation axes** | The dimensions along which real inputs differ, which you generate across on purpose | Week 2: S4 Task 2 |
| **Verifier** | A programmatic success check — tools called, fact stated, state changed — used wherever the outcome is checkable, before any judge | Week 4: S8 Task 2 (the ledger check); S8b Task 3 |
| **Vision-language model** | A model that looks at an image and writes about it; reading is a different operation from embedding | Week 3: S6 Task 2 as a parser, Task 6 as a reader |
| **Vocabulary** | The fixed list of every token a model knows, and the only things it can ever output | Week 2: S3 Task 1 |
| **Voice activity detection** | Deciding when the user has stopped talking | Week 8: S16 Task 2 (the silence row) and Task 5 (the harness) |
| **Weight matrix** | A layer is a matrix multiply. Training changes the matrix | Week 8: S15 Task 3, the LoRA intro |
| **Workload identity** | The platform vouches for your app, so there is no secret to store at all | Week 9: S18 Task 3 |
| **Write policy** | Deciding what is worth remembering, which is harder than storing it | Week 7: S13 Tasks 2 and 4 |

---

*Maintainers: this file is generated from the `### Terms you'll meet` table in
each week's README — add a term there, then run
`uv run python scripts/make_glossary.py`. Do not edit the table above by hand;
`--check` in CI will fail if it drifts. Weeks without a terms table yet: none.*
