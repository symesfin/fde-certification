<div align="center">
  <img src="https://github.com/AI-Maker-Space/LLM-Dev-101/assets/37101144/d1343317-fa2f-41e1-8af1-1dbb18399719" width="200" alt="AI Makerspace logo" />
  <h1>Week 9 — Infrastructure</h1>
  <p><strong>🏗️ Deploying into the ecosystem you do not own</strong></p>
</div>

---

## 🎯 What you'll be able to do

Hand your app to the platform team at your firm with the answers to their
questions already written down.

---

## 🔗 Quicklinks

| # | 📓 Material | What you'll build | ⏺️ Recording | 🖼️ Slides |
| --- | --- | --- | --- | --- |
| S17 | [`From_Container_to_Cluster`](./sessions/S17_From_Container_to_Cluster.py) | Kubernetes manifests, a Terraform module and a deploy pipeline for your container, plus a canary check that refuses to promote on noise. | Coming soon | Coming soon |
| S18 | [`The_Ecosystem_You_Deploy_Into`](./sessions/S18_The_Ecosystem_You_Deploy_Into.py) | Identity, secrets, data boundaries, legacy systems and model licences, ending in the thirty-question deployment checklist. | Coming soon | Coming soon |

| 📝 Technical Challenge | 📁 Feedback |
| --- | --- |
| [**TC9 — The deployment-readiness checklist**](./challenge/README.md) | Coming soon |

---

## 📖 Overview

> **Who cares if you can deploy, if you cannot deploy in the ecosystem your
> company actually runs?**

Until now the only constraint on your app was you. This week the constraint is
your company's architecture: the servers, networks, logins and approval steps
that other teams own. You learn to work inside it.

**Session 17 takes your container to a cluster.** A container runs fine on your
laptop. Production also needs to know how many copies to run, how to restart a
crashed one, where the API key comes from and how to ship a new version. We
write those answers down the way a platform team expects them:

- a **Kubernetes** file for what runs (Kubernetes is a widely used system
  for running containers)
- a **Terraform** file for the cloud pieces around it (Terraform creates
  cloud resources from code)
- a pipeline that builds, tests and deploys

Your eval harness becomes a step in that pipeline, so a change that makes the
app worse never reaches users. Then we try a new model on a small slice of
real traffic first, and meet the trap: a tiny sample that looks like a big win
can easily be luck.

**Session 18 is everything around the model.** A project can stall here with a
model that works, because nobody can say who the app logs in as, where its
secrets live, what data it may touch or what licence the model carries. We work
through each of those, plus the old systems your app has to talk to. The
session ends with a thirty-question checklist.

**The challenge** is taking that checklist to the people at your firm who know
the answers. You started `use_case/ecosystem.md` in Week 1 with eight of them.
This week you finish it, map every approval step your app has to pass, and
record who owns each one. Those conversations take calendar time, so start
them early.

The big idea this week: **bring the answers before the platform team asks the
questions, and deploying gets a lot easier!**

---

## 🔑 Required accounts, keys, and setup

**Neither session needs a model or a cluster.** The manifests and Terraform are
written and validated, not applied.

```bash
make nb F=09_Infrastructure/sessions/S17_From_Container_to_Cluster.py
```

TC9 needs something the notebooks cannot give you: **access to people at your
firm.** Start those conversations early. It is the slowest part of the course,
and the part that makes it real.

### Before the sessions

- **Confirm your container still runs.** `docker run` it. If it doesn't, fix
  that first. S17 builds on a working image, and debugging the image in class
  costs you the deployment.
- **Find out what your firm actually uses.** Kubernetes or not, which cloud,
  who owns the cluster, and whether there is a paved path (a supported,
  pre-approved way to deploy). Ask someone. It turns S17 into your
  infrastructure instead of generic infrastructure.
- **Skim the Kubernetes Deployments page** (linked below). Fifteen minutes.
  S17 Task 2 is much easier to follow if Pod, Deployment and Service are already
  separate ideas in your head, and the `spec.template` nesting is worth seeing
  once before class.
- **Have your resource numbers roughly in mind:** memory use, requests per
  day, peak. S17 Task 7 asks, and "I don't know" is an unhelpful answer.
- **Find out who owns identity at your firm.** A name. It unblocks much of S18.
- **Find your model's `LICENSE` file**, the actual file in the repository, not
  the tag on the model card. Read it. It takes ten minutes, and it can say something
  the tag does not.
- **Look up whether your firm has a data classification scheme.** Many
  regulated firms do. It decides what your prompts are allowed to contain.
- **Re-read your own `use_case/ecosystem.md`.** You wrote the egress answers
  in Week 1. Some may have changed, and knowing which is itself a finding.

---

## 📚 Recommended reading

- [The Twelve-Factor App](https://12factor.net/): still the clearest statement of what makes software deployable
- [The Twelve-Factor App — Config](https://12factor.net/config): the first rung of the secrets ladder, and why your keys live in the environment, not the image
- [Kubernetes — Deployments](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/): the official concept page, and the most useful reading for S17 Task 2
- [Google SRE Book](https://sre.google/sre-book/table-of-contents/): free. Pick two chapters, release engineering and simplicity, which go with S17 Task 5
- [Terraform — Language documentation](https://developer.hashicorp.com/terraform/language): read it for the state model and the resource graph
- [Google Cloud Architecture Framework](https://cloud.google.com/architecture/framework): one vendor's, but the reliability and operational-excellence pillars apply anywhere, and they list the questions a platform team will ask you
- [Kubernetes: Configure a Security Context](https://kubernetes.io/docs/tasks/configure-pod-container/security-context/): the fields `check_manifests.py` asserts
- [OAuth 2.0 and OpenID Connect in plain English](https://developer.okta.com/blog/2019/10/21/illustrated-guide-to-oauth-and-oidc): for the SSO conversation you are about to have
- [How OpenID Connect Works](https://openid.net/developers/how-connect-works/): a short explanation of OIDC and how it sits on OAuth 2.0, enough for S18 Task 2
- [Microsoft Entra — Authentication protocols](https://learn.microsoft.com/en-us/entra/identity-platform/v2-protocols): SAML and OIDC in practice, in the identity platform many enterprises run, written for people integrating
- [Google SRE Workbook](https://sre.google/workbook/table-of-contents/): read the chapters on operational practice and on managing load
- [Choose a License](https://choosealicense.com/): a plain-language map of what common licences permit, to orient yourself before you read a specific one

---

## 🏗️ Build | 🚢 Ship | 📤 Share

### 🏗️ Build
Kubernetes manifests, a Terraform module and a pipeline for your container.
Then the four things that decide whether a firm will let you deploy it:
identity, secrets, network boundaries and legacy systems.

### 🚢 Ship
Finish the deployment map you started in Week 1, `use_case/ecosystem.md`, so
it answers the questions your firm will ask before anything of yours runs in
production. See [`challenge/README.md`](./challenge/README.md).

### 📤 Share
Give the map to whoever owns deployment at your firm.

---

## 📊 What the notebooks measure

### The manifests are checked in CI

`scripts/check_manifests.py` parses the YAML that Session 17 writes and asserts
eight properties a bank's platform team looks for:

| Asserted | Why they check |
| --- | --- |
| `runAsNonRoot: true` | Containers run as root by default. A common enterprise review finding |
| `readOnlyRootFilesystem` | A writable root filesystem is a persistence foothold |
| `capabilities.drop: [ALL]` | Start from nothing and add back what you need |
| `allowPrivilegeEscalation: false` | Blocks setuid escalation inside the container |
| Image pinned to a tag, never `latest` | `latest` means the thing you tested is not the thing that ships |
| Resource `requests` **and** `limits` | Without limits one pod can take down a node |
| Liveness **and** readiness probes | Different questions: "restart me" vs "send me traffic" |
| A PodDisruptionBudget when `replicas > 1` | Without one, a node drain can evict every replica at once, so the extra replica buys nothing during an upgrade |

If a manifest drops one of these, the build fails.

### The eval gate

Session 17's pipeline has one step a normal deployment pipeline does not:

```
uv run python use_case/evals/run.py --min-score 0.8
```

That is your Week 4 harness, gating the deploy. Without it, the pipeline tests
everything except the part of an AI system that is actually uncertain.

### Canary verdicts

A new model version can pass every health check and still be worse at the
job. A **canary** sends a small share of real traffic to it and scores the
answers. A **shadow** copies live requests to it, discards the answers, and
scores them offline, so no user sees them. Session 17's canary check:

| Canary | n | eval vs 0.81 baseline | Verdict |
| --- | ---: | ---: | --- |
| looks much better | 40 | 0.95 | ⏸ **hold** — 40 samples cannot tell luck from a win |
| slightly better | 4,000 | 0.86 | ✅ promote — `+0.050 [+0.035, +0.065]` |
| slightly better | 400 | 0.83 | ⏸ hold — `+0.020 [−0.018, +0.058]` spans zero |
| worse answers | 3,000 | 0.72 | 🛑 rollback |
| great answers, 1.4 s p95 | 3,000 | 0.93 | 🛑 rollback — latency is a hard gate |

The first row is the tempting one. A team with no eval harness can only check
that the canary is up, which says nothing about whether it is better.

### The retrieval authorisation trap

If your Week 3 index holds documents with different access rules, retrieval
lets the model quote a document to someone who could never open it. Filtering
results after retrieval does not fix it, because the fact that a document
matched still leaks. Filter the index at query time by the caller's
permissions.

### The seven answers

A platform engineer will ask these. Written down, they turn a three-week
ticket into a ten-minute conversation:

1. What does it need to run: CPU, memory, GPU?
2. Is it stateless? (Yours is. Say so.)
3. What is your health endpoint? (`/health`, since Week 1.)
4. Where do secrets come from?
5. How do you roll back?
6. What is your traffic shape: requests/day, peak, p95?
7. What does it call, and on which hosts?

### Model licences

"Open weights" describes what you can download, not what you may do with it.
Session 18's licence task covers:

- the four questions to ask before a model goes to production
- three traps: `license: other` means read the document, the tag is not the
  licence, and the licence text may live elsewhere or behind a gated repo
- a worked example where the answer is "yes, and here is the conversation your
  employer needs to have"

### Terms you'll meet

| Term | In one sentence | Where |
| --- | --- | --- |
| **Container vs. image** | The image is the filesystem. The container is a running instance of it | S17 Task 1 |
| **Pod / Deployment / Service** | The running unit, the thing that keeps N of them alive, and the stable address in front | S17 Task 2 |
| **Declarative configuration** | You describe the state you want, and the system makes reality match it | S17 Task 2 |
| **Liveness and readiness probes** | "Is it alive?" and "is it ready for traffic?" are different questions with different answers | S17 Task 2 |
| **PodDisruptionBudget** | How many pods must stay up while the platform team drains a machine | S17 Task 2 |
| **Infrastructure as code** | The infrastructure is a file in the repository, reviewed like code | S17 Task 3 |
| **Terraform state** | The record of what has actually been provisioned. Losing it is a bad day | S17 Task 3 |
| **CI/CD** | Build, test, push, deploy, automatically | S17 Task 5 |
| **Rolling / canary / shadow** | Replace gradually, expose a small share of real users, or mirror traffic and discard the answers | S17 Task 6 |
| **Promoting on noise** | Shipping a canary on a small sample. A difference without an interval is not a difference | S17 Task 6 |
| **Authentication vs. authorisation** | Who are you, versus what may you do. Different systems, different owners | S18 Task 1 |
| **SSO** | One login across many applications | S18 Task 2 |
| **SAML vs. OIDC** | Two protocols for the same job. SAML is older XML. OIDC is JSON, built on OAuth 2.0 | S18 Task 2 |
| **Service account** | A non-human identity your application runs as | S18 Task 3 |
| **The secrets ladder** | Hardcoded in the image, then an env var, then a secret store at runtime, then workload identity with no secret at all | S18 Task 3 |
| **Workload identity** | The platform vouches for your app, so there is no secret to store at all | S18 Task 3 |
| **Data boundary** | A line your data may not cross: region, tenancy, classification or vendor | S18 Task 4 |
| **Data residency** | Where data is physically stored, which may be legally mandated | S18 Task 4 |
| **Model licence** | What you may *do* with weights you can download | S18 Task 6 |

---

## 🧭 Where this connects

**What the market calls this.** Job descriptions rarely use the words a
syllabus uses. This week is advertised as **LLMOps and
platform engineering**, and also **deployment architecture**.

Roles ask for "managing deployments in customer-owned cloud environments,
including navigating security reviews, compliance requirements, and change
management processes".

**Back to Week 1.** The egress probe, the `/health` endpoint, the
never-bake-secrets rule and the eight Step 10 answers all land here. Week 1's
eight questions are a subset of this week's thirty, so the git history on
`use_case/ecosystem.md` runs from Week 1 to Week 9 as one piece of work.

**Back to Week 2.** The model you picked, and the licence it carries.

**Back to Week 4.** The harness becomes a deployment gate.

**Back to Week 6.** "Never implement authorisation in a prompt" gets its
enterprise form.

**Forward to Week 10.** The people you talk to this week are most of the
audience for the final report, so `use_case/stakeholders.md` matters more now
than it has all cohort.
