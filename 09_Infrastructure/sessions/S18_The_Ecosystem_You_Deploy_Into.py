# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "marimo==0.23.16",
#     "python-dotenv>=1.2",
# ]
# ///

import marimo

__generated_with = "0.23.16"
app = marimo.App(width="medium", app_title="The Ecosystem You Deploy Into")


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # The Ecosystem You Deploy Into

    ---
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 🏗️ Build | 🚢 Ship | 📤 Share

    ### 🏗️ Build
    Working knowledge of the four things that decide whether your app can be
    deployed at a firm: identity, secrets, network boundaries, and legacy.

    ### 🚢 Ship
    `use_case/ecosystem.md`, finished.

    ### 📤 Share
    The map, given to whoever owns deployment at your firm.

    ---
    > **Who cares if you can deploy, if you cannot deploy in the ecosystem your
    > company actually runs?** Here the constraint is an architecture you did
    > not choose, owned by teams you do not sit on. The skill is working inside
    > it.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Manifests and pipelines are the artifacts. This session covers what has
    to be true around them: who the app authenticates as, where its secrets
    live, what data it may touch, what it integrates with, and what licence
    its model carries. A model that works answers none of those.

    **Estimated time:** 45–55 minutes

    ---
    ## Setup
    """)
    return


@app.cell
def _(mo):
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(mo.notebook_dir()).parent.parent))
    from helpers import nb, ui

    CFG = nb.bootstrap()
    ECOSYSTEM = CFG.use_case / "ecosystem.md"
    print(f"✅ {ECOSYSTEM.relative_to(CFG.root)}")
    return (ui,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## Task 1 — Authentication is not authorisation

    Keep these two apart:

    - **Authentication (authn):** who are you? Proven once, produces a token.
    - **Authorisation (authz):** what may you do? Checked on every action.

    An AI application can get authn free from a platform and still **forget
    authz entirely**, because the model feels like it is doing the deciding.

    > **Never implement authorisation in a prompt.** "Only show data the user is
    > allowed to see" in a system prompt is a wish. A model can ignore it. The
    > check is an `if` statement against a real permission, before retrieval,
    > every time.

    ### The retrieval trap

    This one catches AI applications specifically, and it is easy to miss.

    A retrieval pipeline searches an index of documents and hands the matches
    to the model. If the index contains documents with different access rules,
    **retrieval bypasses authorisation**. The model can quote a document to a
    user who could never open it.

    Three fixes, and only two of them work:

    | | |
    | --- | --- |
    | Filter results after retrieval | ❌ leaks through ranking and counts |
    | Filter the index at query time by the user's permissions | ✅ correct |
    | One index per permission group | ✅ correct, expensive, sometimes the only option |

    The first one is the obvious one to build, and it is wrong. Even if you drop the
    document, the fact that it matched still leaks.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## Task 2 — SSO, SAML, OIDC

    Three words that are easy to mix up.

    | | What it is |
    | --- | --- |
    | **SSO** | The *goal*: log in once, reach everything. Not a protocol |
    | **SAML** | An older XML protocol. Common in large firms. Browser-based |
    | **OIDC** | Modern, JSON, built on OAuth 2.0. What you want if you get a choice |

    **You probably won't implement any of them.** In many firms, SSO is
    handled *in front of* your app by an ingress, a sidecar or a gateway.
    Your app receives a request that has already been authenticated.

    What reaches you is a header:

    ```
    X-Forwarded-User: a.patel@example.com
    X-Forwarded-Groups: revenue-systems,all-staff
    ```

    So the practical question is: **can my app accept an already-authenticated
    identity?**
    """)
    return


@app.cell
def _():
    def identity_from_headers(headers: dict) -> dict | None:
        """What your app actually does with SSO: trust the proxy, read the header.

        The critical caveat is below. This is ten lines because the hard part
        happens somewhere else, by design.
        """
        user = headers.get("x-forwarded-user")
        if not user:
            return None
        groups = [group.strip() for group in headers.get("x-forwarded-groups", "").split(",") if group.strip()]
        return {"user": user, "groups": groups}

    def may_access(identity: dict, document_groups: list[str]) -> bool:
        """Authorisation. An `if` statement, not a prompt."""
        if not identity:
            return False
        return bool(set(identity["groups"]) & set(document_groups))

    alice = identity_from_headers({
        "x-forwarded-user": "a.patel@example.com",
        "x-forwarded-groups": "revenue-systems,all-staff",
    })
    print("identity:", alice)
    print("may read a revenue-systems doc:", may_access(alice, ["revenue-systems"]))
    print("may read a board-only doc:     ", may_access(alice, ["board"]))
    print("no header at all:              ", identity_from_headers({}))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > **⚠️ Trusting that header is only safe if nothing can reach your app except
    > through the proxy.** If your service is directly addressable inside the
    > network, anyone can set `X-Forwarded-User` to anything they like and become
    > whoever they want.
    >
    > This is a real vulnerability, and a security reviewer will check for
    > it. Ask explicitly: *"is my service reachable
    > except through the gateway?"* The answer must be no.

    ---
    ## Task 3 — Service accounts and secrets

    Your app also has to authenticate *outward*: to a database, an internal API,
    a model gateway. That identity belongs to the app, not to a person. It is
    called a **service account**.

    **The ladder, worst to best:**

    | | |
    | --- | --- |
    | Hardcoded in the image | Anyone who can pull the image has it |
    | Env var from a `.env` file on the host | Better; still a file on disk somewhere |
    | Injected at runtime from a secret store | Good. Rotatable, audited |
    | **Workload identity — no secret at all** | Best. The platform vouches for the app |

    Every major cloud offers the last rung. It sounds exotic, and it is
    simple. The cluster proves your app's identity to the
    cloud, and the cloud grants a short-lived token. There is no credential
    anywhere to leak, rotate or accidentally commit.

    **When you find a hardcoded secret**, rotate it first. It is
    in git history forever. *Then* move it out of the code.

    ---
    ## Task 4 — Data boundaries

    An egress probe tells you what your laptop can reach on the network. Here
    we ask the same question about production, where the answer is usually
    stricter.

    | Boundary | The question | What it costs you if the answer is no |
    | --- | --- | --- |
    | **Egress** | Can the app reach the internet? | No external model APIs. Internal gateway or self-hosted only |
    | **Data residency** | May data leave the region? | Constrains which cloud region, and which vendors |
    | **Classification** | What may this app touch? | Decides what you may put in a prompt at all |
    | **Retention** | How long are prompts kept? | Logging prompts may itself be a violation |
    | **Air-gapped** | Is there a network at all? | Everything ships on physical media. Rare, and it happens |

    **Retention is easy to overlook.** Say prompts contain customer data, and your
    observability platform keeps request bodies for 90 days. You have just
    created a 90-day copy of customer data in a system nobody classified. Your
    logging design has to account for this.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## Task 5 — Legacy systems

    The system your app must integrate with was built in 2003 and cannot be
    changed. This is normal, and it is not going away.

    | What you find | What to do |
    | --- | --- |
    | SOAP / XML | Write an adapter. Do not fight it |
    | A nightly batch file | Your "real-time" feature is now T+1. Say so early |
    | A mainframe with a 40-year-old API | There is a middleware team. Find them |
    | A shared database with no API | Read-only replica, never the primary |
    | An Excel file on a share drive | Very common. Treat it as an API with a bad SLA |

    **The pattern is always the same: an adapter at the boundary.** Your app
    speaks one clean interface, and one small piece of code absorbs the mess.
    The adapter holds the retries, the schema translation, and the comment
    explaining why.

    > Don't try to make the legacy system change. It has more users than you,
    > more history than you, and a team whose job is to keep it exactly as it
    > is.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## Task 6 — Licences, which are infrastructure too

    Say you run an open model. Before it goes anywhere near production,
    somebody will ask what licence it carries.

    **"Open weights" describes what you can download, not what you may do with
    it.** The two differ more than the phrase suggests. Here are four widely
    used open models with four different sets of terms:

    | Model | Hugging Face licence tag | What that means |
    | --- | --- | --- |
    | `Qwen/Qwen3-1.7B`, `Qwen/Qwen3-4B` | `apache-2.0` | Permissive. Commercial use, modification, redistribution |
    | `google/gemma-4-E4B-it` | `apache-2.0` — **but see below** | The card links to Google's own Gemma licence page |
    | `LiquidAI/LFM2.5-*` | `other` (`lfm1.0`) | A custom licence. You have to read it |
    | `meta-llama/Llama-3.1-8B-Instruct` | `llama3.1` | Community licence: an acceptable-use policy and a user threshold. Also **gated**: you request access before you can download |

    **The table hides three traps.** First, `license: other` means the model
    card is telling you *there is a document and you have not read it*. Widely
    used models sit in that category.

    Second, and worse: **the tag is not the licence.** `gemma-4-E4B-it` is tagged
    `apache-2.0`, and directly underneath that tag its card carries
    `license_link: https://ai.google.dev/gemma/docs/gemma_4_license`, a
    model-specific terms page. Tags are metadata a human typed into a form.

    Third: **where the document lives varies, and so does whether you can reach
    it.** Gemma's terms live on a Google page the card links to, outside the
    repository. Llama ships both a `LICENSE` and a `USE_POLICY.md` at the top
    level, but the repository is **gated**. You accept the terms before you can
    download anything, including the terms. Keep the two obstacles apart. One
    is *"the document is elsewhere"*. The other is *"the document is right here,
    behind a door"*.

    So the order of operations is:

    1. Read the `license_link` on the card, if there is one. The publisher chose
       that pointer.
    2. Then the `LICENSE` file in the repo, if there is one.
    3. Only then the tag. It is the least authoritative of the three.

    Four questions, before the download and not after:

    1. **May we use it commercially?** Apache-2.0 and MIT: yes, plainly. Anything
       custom: read it.
    2. **Are there use restrictions?** Acceptable-use policies are common and are
       binding. Some exclude sectors your firm may operate in.
    3. **Are there thresholds?** Llama's community licence has one keyed to
       monthly active users. Fine for a pilot; a conversation before a rollout.
    4. **What must we carry forward?** Attribution, notices, and for some
       licences the same terms on anything you fine-tune from it. **A fine-tuned
       adapter inherits its base model's licence.**

    ### A live example: `lo-agent`

    The instructor's own agent harness is source-available under the lo-agent
    Community License. It makes a good walkthrough, because the answer is "yes,
    and here is the conversation your employer needs to have":

    | Situation | Terms |
    | --- | --- |
    | You, learning, on your own machine | Free. Personal Use covers educational and evaluation work, and permits modifying it |
    | Your firm running it **unmodified** | Free, including commercially — keep the branding and licence intact |
    | Your firm **changing** it — behaviour, appearance, or branding | Needs an Enterprise License, negotiated with the licensor |

    "Configuration" (flags, environment variables, config files, documented
    extension points) is **not** modification. Editing the source is.

    > **Nobody expects you to give legal advice.** They expect you to notice
    > there is a question and bring it to the people who answer it, before the
    > model is in production and the answer is still cheap. Reading a licence
    > before putting someone's software inside a bank is part of the FDE job.

    **🚢 Add the licence row to `use_case/ecosystem.md`**: which model, which
    licence, and who at your firm signs off on it.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## Task 7 — The checklist

    Thirty questions. **Eight of them are already in `use_case/ecosystem.md`** if
    you filled that file in. Here is the full list. The challenge is going out
    and getting the answers.
    """)
    return


@app.cell
def _(ui):
    CHECKLIST = [
        ("Compute", "Where do internal apps run?", "done ✓"),
        ("Compute", "Which cloud, or on-prem?", "done ✓"),
        ("Compute", "Is there a GPU pool, and how do you get on it?", ""),
        ("Compute", "Who owns the cluster, and what is their intake process?", ""),
        ("Images", "Is there an internal registry?", "done ✓"),
        ("Images", "Is there a base image you must start from?", ""),
        ("Images", "Does an image need scanning or signing before it can run?", ""),
        ("Identity", "How do users authenticate?", "done ✓"),
        ("Identity", "Is SSO terminated before my app, or must I implement it?", ""),
        ("Identity", "How does my app authenticate outward?", ""),
        ("Identity", "Is workload identity available, or is it secrets?", ""),
        ("Identity", "Is my service reachable except through the gateway?", ""),
        ("Secrets", "Where do secrets live?", "done ✓"),
        ("Secrets", "How are they injected, and how are they rotated?", ""),
        ("Network", "Can the app reach the internet? Via a proxy?", "done ✓"),
        ("Network", "What is on the egress allowlist, and who adds to it?", ""),
        ("Network", "Which VPC or VNet, and what can it reach internally?", ""),
        ("Data", "What classification may this app process?", ""),
        ("Data", "May data leave the region?", ""),
        ("Data", "How long may prompts and responses be retained?", ""),
        ("Data", "Is there a DLP scan on egress?", ""),
        ("Models", "Is there an approved internal LLM endpoint?", "done ✓"),
        ("Models", "May I download open weights? From where?", ""),
        ("Models", "Is there a model registry or an approval process?", ""),
        ("Legacy", "What must this integrate with, and who owns it?", ""),
        ("Legacy", "Is it real-time or batch?", ""),
        ("Process", "Who approves a deployment?", "done ✓"),
        ("Process", "What review is required, and how long does it take?", ""),
        ("Process", "Who is on call for it once it is live?", ""),
        ("Process", "What is the rollback procedure?", ""),
    ]

    ui.table(
        [{"area": area, "question": question, "status": status or "— this week —"} for area, question, status in CHECKLIST],
        title=f"The ecosystem checklist ({sum(1 for _, _, status in CHECKLIST if status)} already answered)",
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### How to actually get these answered

    Don't send thirty questions to a distribution list.

    1. **Find the one person** who knows. Usually a platform or infrastructure
       engineer, occasionally an architect. One conversation beats ten emails.
    2. **Bring a draft.** Your manifests and your `deployment.md`. "Is
       this roughly right?" gets answered; "how does deployment work here?" gets
       postponed.
    3. **Ask what usually goes wrong.** It is not on the list, and the answer
       names problems the list does not.
    4. **Write down who told you.** Into `use_case/stakeholders.md`. **Your
       report goes to these people**, and this is where most of them come from.
    5. **Record the "I don't know"s.** A question nobody can answer is a finding
       about the organisation, and often more useful than the answer.

    ---
    ## 🏗️ Activity — finish your ecosystem file

    Open `use_case/ecosystem.md`. If you filled it in, eight answers are already
    there.

    Fill in as many of the remaining twenty-two as you can, and mark the rest
    "unknown — asked X on date Y". **Unknown is a valid answer.** A blank is
    not, because nobody can act on a blank.

    > **Describe patterns, not specifics.** "On-prem OpenShift, images from an
    > internal registry, no public egress" is useful to everyone and identifies
    > nobody. Never put real hostnames, IPs, or architecture diagrams in a public
    > repo.

    Commit as you go. The file's git history shows your progress.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## What We Just Built vs. What's In Production

    | What we built | What production does |
    | --- | --- |
    | A header-reading identity function | A gateway doing OIDC, with token validation and refresh |
    | `may_access` on group overlap | A policy engine with roles, attributes, and an audit log |
    | A checklist in a table | An architecture review board with a form and a queue |
    | "Ask the platform team" | A documented intake process with an SLA |
    | Notes in a markdown file | A design document that gets signed off |

    ---
    ## 🚀 Advanced Build

    - **Add authorisation to your retrieval.** Tag documents with groups,
      filter the index by the caller's groups *before* searching, and write the
      eval that proves a user cannot retrieve what they may not read. This is the
      most valuable thing in this session.
    - **Draw the data flow and mark every boundary crossing.** One box per
      system, one arrow per hop, and a mark wherever data crosses a network,
      region, or classification line. Every mark is a question for someone.
    - **Write the adapter for your worst legacy dependency**, even as a stub. It
      forces you to discover the schema translation you were going to be
      surprised by.
    """)
    return


if __name__ == "__main__":
    app.run()
