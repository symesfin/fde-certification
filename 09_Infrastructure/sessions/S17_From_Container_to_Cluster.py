# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "marimo==0.23.16",
#     "python-dotenv>=1.2",
# ]
# ///

import marimo

__generated_with = "0.23.16"
app = marimo.App(width="medium", app_title="From Container to Cluster")


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # From Container to Cluster

    ---
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 🏗️ Build | 🚢 Ship | 📤 Share

    ### 🏗️ Build
    A real deployment path for your container: Kubernetes manifests, a Terraform
    module and a pipeline, written by hand, once.

    ### 🚢 Ship
    The manifests, in your repo, next to the app.

    ### 📤 Share
    Take the manifests to whoever runs your platform and ask what is wrong with
    them. That conversation is the challenge.

    ---
    > **The goal is to work well with platform engineers.** Read what they
    > wrote, ask the right question, and hand over something that does not
    > waste their time.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Your app is in a container. That container has only ever run on one
    machine: yours.

    In this session we write the files that would put it somewhere real. You
    probably cannot deploy it yourself, and you shouldn't. The point is that
    when the platform team says *"send us a Helm chart"*, you know what they are
    asking for and roughly what it contains. (A Helm chart is a packaged,
    configurable set of Kubernetes files.)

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
    OUT = Path(mo.notebook_dir()) / "deploy"
    OUT.mkdir(exist_ok=True)
    print(f"✅ writing to {OUT.name}/")
    return OUT, ui


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## Task 1 — What a container is missing

    Your `Dockerfile` produces an image. To deploy that image, production needs
    answers you don't have yet:

    | Question | Your laptop's answer | What production needs |
    | --- | --- | --- |
    | How many copies run? | one | a replica count, and a way to change it |
    | What happens when it crashes? | it stops | a restart policy |
    | How does traffic reach it? | `localhost:7860` | a service, an ingress, DNS, TLS |
    | Where does the API key come from? | `--env-file` | a secret store |
    | How much CPU may it use? | all of it | requests and limits |
    | Is it healthy? | you look at it | a probe the platform polls |
    | How does a new version go out? | you rebuild | a pipeline, and a rollback |

    Each of those answers is a line in a **manifest**, a YAML file that
    describes what should run. Kubernetes reads the manifests and keeps the
    cluster matching them. A **cluster** is the group of machines it manages.

    ---
    ## Task 2 — The smallest real Kubernetes deployment

    Two objects. A **Deployment** says what to run and how many copies. A
    **Service** gives those copies one stable address. Each running copy is a
    **pod**. The PodDisruptionBudget at the bottom is explained below.
    """)
    return


@app.cell
def _(OUT, mo):
    from textwrap import dedent

    K8S = dedent("""
        apiVersion: apps/v1
        kind: Deployment
        metadata:
          name: fde-app
        spec:
          replicas: 2                     # more than one, or a restart is an outage
          selector:
            matchLabels: { app: fde-app }
          strategy:
            rollingUpdate: { maxUnavailable: 0 }   # never dip below capacity
          template:
            metadata:
              labels: { app: fde-app }
            spec:
              securityContext:                     # the pod runs as a person, not root
                runAsNonRoot: true
                runAsUser: 10001
                seccompProfile: { type: RuntimeDefault }
              containers:
                - name: app
                  image: registry.internal/fde-app:1.4.2   # a tag, never :latest
                  ports:
                    - containerPort: 7860
                  securityContext:
                    allowPrivilegeEscalation: false
                    readOnlyRootFilesystem: true   # needs the emptyDir below
                    capabilities: { drop: ["ALL"] }
                  env:
                    - name: LLM_MODEL
                      value: "gpt-4.1-mini"
                  envFrom:
                    - secretRef: { name: fde-app-secrets }  # the key lives here
                  resources:
                    requests: { cpu: "250m", memory: "512Mi" }   # what it needs
                    limits:   { cpu: "1000m", memory: "1Gi" }    # what it may take
                  volumeMounts:
                    - { name: tmp, mountPath: /tmp }
                  readinessProbe:                      # ready for traffic?
                    httpGet: { path: /health, port: 7860 }
                    initialDelaySeconds: 5
                  livenessProbe:                       # still alive?
                    httpGet: { path: /health, port: 7860 }
                    periodSeconds: 20
              volumes:
                - name: tmp
                  emptyDir: {}
        ---
        apiVersion: v1
        kind: Service
        metadata:
          name: fde-app
        spec:
          selector: { app: fde-app }
          ports:
            - port: 80
              targetPort: 7860
        ---
        apiVersion: policy/v1
        kind: PodDisruptionBudget
        metadata:
          name: fde-app
        spec:
          minAvailable: 1                  # replicas: 2 alone does not save you
          selector:
            matchLabels: { app: fde-app }
    """).strip()

    (OUT / "k8s.yaml").write_text(K8S + "\n", encoding="utf-8")
    mo.md(f"```yaml\n{K8S}\n```")
    return (dedent,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### The five lines that matter

    **`replicas: 2`.** With one replica, every deploy and every crash is an
    outage. Two copies keep the app up while one restarts.

    **`image: ...:1.4.2`.** Never `:latest`. You cannot roll back to a tag that
    moves, and you cannot tell what is running.

    **`envFrom: secretRef`.** The key comes from the cluster's secret store,
    never from the image or the manifest. Never bake secrets into an image.
    This is where they go instead.

    **`resources`.** Requests are what the scheduler reserves. Limits are what
    gets you killed. No limits means one bad request can starve everything else
    on the node.

    **The probes.** Both call `/health`, the endpoint your app already exposes
    for exactly this. Readiness controls traffic. Liveness controls restarts.
    Get them backwards and a slow start becomes a restart loop.

    ### The four lines a security review will ask about

    A security review checks for these. A manifest without them can bounce
    before anyone reads the interesting parts.

    **`runAsNonRoot: true`.** Containers run as root by default. Nothing warns
    you, everything works, and it is a common finding in an enterprise
    container review.

    **`readOnlyRootFilesystem: true`.** An attacker who gets execution cannot
    write a tool to disk. This line breaks apps, because most need somewhere
    writable. That is what the `emptyDir` mounted at `/tmp` is for. Add the
    volume. Don't ask for an exception.

    **`capabilities: drop: ["ALL"]`.** Your web app needs none of them.

    **`PodDisruptionBudget`.** This one is easy to miss, and it undercuts
    what we said about `replicas: 2`. Two replicas protect you from *one pod
    crashing*. They do not protect you from a **node drain**, where the platform
    team empties a machine for a cluster upgrade. A drain can evict both pods at
    once, and the platform team is allowed to, because you never said
    otherwise. `minAvailable: 1` says otherwise. Without it, "we run two
    replicas so a deploy is not an outage" is a belief, not a guarantee.

    `maxUnavailable: 0` in the rolling update strategy does the same job during
    a deploy. A new pod starts before an old one is removed, so capacity never
    dips.

    ---
    ## Task 3 — The same thing as Terraform

    Kubernetes describes what runs *inside* a cluster. Terraform describes the
    things *around* it: the cluster itself, the image registry, the database,
    the DNS record, the secret.

    The idea is the same at a different scope. **You declare the state you
    want, and a tool makes reality match it.**
    """)
    return


@app.cell
def _(OUT, dedent, mo):
    TF = dedent("""
        # The things that exist AROUND your app. Cloud-specific by nature --
        # this is Azure; AWS and GCP have the same three concepts with other names.

        variable "app_name"    { default = "fde-app" }
        variable "image_tag"   { }                     # no default: forces a choice

        resource "azurerm_container_registry" "acr" {
          name                = "${var.app_name}registry"
          resource_group_name = azurerm_resource_group.rg.name
          location            = azurerm_resource_group.rg.location
          sku                 = "Standard"
        }

        resource "azurerm_key_vault_secret" "llm_key" {
          name         = "llm-api-key"
          value        = var.llm_api_key        # from a variable, never committed
          key_vault_id = azurerm_key_vault.kv.id
        }

        resource "azurerm_kubernetes_cluster" "aks" {
          name                = "${var.app_name}-aks"
          resource_group_name = azurerm_resource_group.rg.name
          location            = azurerm_resource_group.rg.location
          dns_prefix          = var.app_name

          default_node_pool {
            name       = "default"
            node_count = 2
            vm_size    = "Standard_D2s_v3"
          }

          identity { type = "SystemAssigned" }   # how the cluster proves who it is
        }
    """).strip()

    (OUT / "main.tf").write_text(TF + "\n", encoding="utf-8")
    mo.md(f"```hcl\n{TF}\n```")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    > **You may never write this.** If your firm has a module, use
    > theirs. It encodes tagging, networking and compliance
    > decisions you do not want to relitigate. Read this one so you recognise
    > the three things every cloud gives you under different names.

    ---
    ## Task 4 — The three primitives, in three clouds

    Cloud vendors sell the same handful of things under different names. Learn
    the concepts and translating between clouds becomes easy.
    """)
    return


@app.cell
def _(ui):
    PRIMITIVES = [
        {"you need": "somewhere to run containers", "AWS": "ECS / EKS", "Azure": "Container Apps / AKS", "GCP": "Cloud Run / GKE"},
        {"you need": "somewhere to put images", "AWS": "ECR", "Azure": "ACR", "GCP": "Artifact Registry"},
        {"you need": "somewhere for secrets", "AWS": "Secrets Manager", "Azure": "Key Vault", "GCP": "Secret Manager"},
        {"you need": "a front door", "AWS": "ALB", "Azure": "App Gateway", "GCP": "Cloud Load Balancing"},
        {"you need": "an identity for the app", "AWS": "IAM role", "Azure": "Managed identity", "GCP": "Service account"},
        {"you need": "a private network", "AWS": "VPC", "Azure": "VNet", "GCP": "VPC"},
        {"you need": "logs and metrics", "AWS": "CloudWatch", "Azure": "Monitor", "GCP": "Cloud Logging"},
    ]

    ui.table(PRIMITIVES, title="The same seven things, three vocabularies")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **The identity row is the one to remember.** "An identity for the app" lets
    a running workload prove who it is without a password. The cloud trusts the
    platform's word for it and hands the app short-lived tokens. That answers
    "where do I put the credential?" with "nowhere". Every cloud has it. Of
    all the ways to give an app a secret, this is the safest, because there is no secret to leak.

    ---
    ## Task 5 — CI/CD, which is four steps

    CI/CD (continuous integration and delivery) is a pipeline that builds,
    tests and ships your code automatically. This one runs when you push a
    version tag. The core is four steps: **build, test, push, deploy.**
    """)
    return


@app.cell
def _(OUT, dedent, mo):
    CI = dedent("""
        name: deploy

        on:
          push:
            tags: ['v*']          # deploy on a tag, not on every commit

        jobs:
          ship:
            runs-on: ubuntu-latest
            steps:
              - uses: actions/checkout@v4

              - name: Test
                run: |
                  uv sync --frozen
                  uv run python -m pytest
                  uv run python use_case/evals/run.py --min-score 0.8   # evals gate the deploy

              - name: Build and push
                run: |
                  TAG=${GITHUB_REF#refs/tags/v}
                  docker build -t $REGISTRY/fde-app:$TAG .
                  docker push $REGISTRY/fde-app:$TAG

              - name: Deploy
                run: |
                  kubectl set image deployment/fde-app app=$REGISTRY/fde-app:$TAG
                  kubectl rollout status deployment/fde-app --timeout=120s
    """).strip()

    (OUT / "deploy.yml").write_text(CI + "\n", encoding="utf-8")
    mo.md(f"```yaml\n{CI}\n```")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### The line that makes this an *AI* pipeline

    ```
    uv run python use_case/evals/run.py --min-score 0.8
    ```

    **Your eval harness, gating the deploy.** This is the payoff for having
    one! A change that makes the system worse cannot reach production, and you
    wrote the definition of "worse" yourself.

    Without it, the pipeline tests everything except the part of an AI system
    that is actually uncertain.

    Also look at `rollout status --timeout`. A deploy that hangs must fail
    instead of waiting forever. Anything that can run indefinitely needs a
    time limit.

    ---
    ## Task 6 — Rolling, canary, shadow

    The pipeline above does a **rolling update**. It replaces the old pods with
    new ones a few at a time and stops if they fail their probes. That is the
    right default, and it answers one question: *does the new version start and
    stay up?*

    For an AI system that is the least interesting failure. A new model version
    can start fine, pass every probe, return 200s at normal latency, and still
    be **worse at the job**. No infrastructure signal will tell you. You need
    the other two strategies.

    | Strategy | Who sees it | Answers | Costs |
    | --- | --- | --- | --- |
    | **Rolling** | everyone, quickly | does it start and stay up | nothing extra |
    | **Canary** | a small % of real users | is it worse *in production*, on real traffic | a routing rule, and the blast radius of that % |
    | **Shadow** | nobody — replies are discarded | how would it answer, on the real distribution | double inference cost, and a hard rule against side effects |

    **Shadow is the one built for this problem.** Send a copy of live requests
    to the candidate, throw its answers away, and score them offline with your
    eval harness. You measure quality on the **real traffic distribution**, not
    just on the golden set you wrote, and no user sees the candidate's answers.

    > **A shadow deployment must not have side effects.** It only generates
    > answers. No writes, no emails, no tickets, no tool calls that do anything.
    > If your agent takes actions, you have to stub every one of them. Miss one
    > and a version you were only testing sends duplicate real actions.

    ### The trap: promoting on noise

    A canary at 2% of traffic gathers a *small sample*, and small samples move
    around. Scoring a system on forty test cases has the same problem. Until you
    put an interval (an error bar) on a difference, you don't know it's real.
    """)
    return


@app.cell
def _(ui):
    def canary_verdict(baseline: dict, candidate: dict, *, min_samples: int = 200,
                       error_budget: float = 0.02, latency_budget_ms: float = 1.15):
        """Promote, hold, or roll back — in that order of checking.

        Hard gates first, because they need no statistics: a canary that is
        erroring or slow is a rollback regardless of how good its answers are.
        Quality is checked last, and only with enough samples to mean anything.
        """
        sample_count = candidate["samples"]

        if candidate["error_rate"] > baseline["error_rate"] + error_budget:
            return {"decision": "🛑 rollback", "why": "error rate outside budget"}

        if candidate["p95_ms"] > baseline["p95_ms"] * latency_budget_ms:
            return {"decision": "🛑 rollback", "why": "p95 latency regression"}

        if sample_count < min_samples:
            return {"decision": "⏸ hold",
                    "why": f"only {sample_count} samples; need {min_samples} to judge quality"}

        # Two proportions, so the standard error of the difference is the
        # quadrature sum. ~1.96 SE is the 95% interval.
        import math

        def standard_error(proportion, count):
            return math.sqrt(max(proportion * (1 - proportion), 1e-9) / max(count, 1))

        delta = candidate["eval_score"] - baseline["eval_score"]
        se = math.sqrt(standard_error(candidate["eval_score"], sample_count) ** 2
                       + standard_error(baseline["eval_score"], baseline["samples"]) ** 2)
        low, high = delta - 1.96 * se, delta + 1.96 * se

        if high < 0:
            return {"decision": "🛑 rollback",
                    "why": f"quality worse: {delta:+.3f} [{low:+.3f}, {high:+.3f}]"}
        if low > 0:
            return {"decision": "✅ promote",
                    "why": f"quality better: {delta:+.3f} [{low:+.3f}, {high:+.3f}]"}
        return {"decision": "⏸ hold",
                "why": f"cannot tell yet: {delta:+.3f} [{low:+.3f}, {high:+.3f}] spans zero"}

    BASELINE = {"samples": 5000, "error_rate": 0.004, "p95_ms": 900, "eval_score": 0.81}

    SCENARIOS = [
        ("looks much better, tiny sample",
         {"samples": 40, "error_rate": 0.0, "p95_ms": 880, "eval_score": 0.95}),
        ("slightly better, real sample",
         {"samples": 4000, "error_rate": 0.004, "p95_ms": 910, "eval_score": 0.86}),
        ("slightly better, still ambiguous",
         {"samples": 400, "error_rate": 0.005, "p95_ms": 905, "eval_score": 0.83}),
        ("clearly worse answers",
         {"samples": 3000, "error_rate": 0.004, "p95_ms": 890, "eval_score": 0.72}),
        ("great answers, too slow",
         {"samples": 3000, "error_rate": 0.003, "p95_ms": 1400, "eval_score": 0.93}),
        ("erroring",
         {"samples": 900, "error_rate": 0.06, "p95_ms": 880, "eval_score": 0.88}),
    ]

    ui.table(
        [{"canary": label, "n": canary["samples"], "eval": canary["eval_score"],
          **canary_verdict(BASELINE, canary)} for label, canary in SCENARIOS],
        title="Canary decisions — baseline: 0.81 eval, 0.4% errors, 900 ms p95",
    )
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Look at row one.** The canary scores **0.95 against a 0.81 baseline**, a
    huge apparent win, and the right verdict is *hold*. Forty samples cannot
    tell that apart from luck. Promote on it and you have shipped a coin flip.
    It's tempting, because 0.95 looks like a result and "n = 40" looks like
    a detail.

    Row three is the same lesson with smaller numbers. The improvement may be
    real, but at 400 samples the interval still spans zero. **Wait.**

    Look at the order of the checks too. Errors and latency are hard gates.
    They are cheap, immediate, and a failure there means rollback no matter how
    good the answers look. Quality comes last, because it needs enough samples
    and an interval. Run the cheapest, most certain checks first.

    > **You already own the hard part!** The `eval_score` in that table comes
    > from your harness, and the interval is the standard two-proportion error
    > bar. A team without an eval harness cannot run a meaningful canary on an
    > AI system at all. They can only check that it is up, which says nothing
    > about whether it is better.

    ---
    ## Task 7 — What you actually have to be able to say

    You will not run any of this yourself. What you need is to answer these
    without hedging when a platform engineer asks:

    - **What does it need to run?** CPU, memory, and whether it needs a GPU.
    - **Is it stateless?** (Yours is. Say so. It makes everything easier.)
    - **What is your health endpoint?** `/health`.
    - **Where do secrets come from?** Their secret store, injected at runtime.
    - **How do you roll back?** Previous image tag.
    - **What is your traffic shape?** Requests per day, peak hour, p95 latency.
    - **What does it call?** Which external hosts. This opens the egress
      conversation about what your network permits.

    Seven answers. If you have them written down, you are easy to deploy. If you
    do not, you are a ticket that sits for three weeks.

    ---
    ## 🏗️ Activity — write the handover

    Adapt the three files in `deploy/` for your own app: your image name, your
    resource requests, your env vars, your health path.

    Then write `use_case/deployment.md` answering those seven questions, in
    plain sentences, in under a page.

    **Take it to whoever runs your platform** and ask *"what is wrong with
    this?"* Don't ask them to deploy it. That conversation is the challenge.
    Arriving with a draft gives them something concrete to correct.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ---
    ## What We Just Built vs. What's In Production

    | What we built | What production does |
    | --- | --- |
    | Two YAML objects | A Helm chart or Kustomize overlay, per environment |
    | A Terraform file | Modules, remote state, locking, plan review, policy checks |
    | A four-step pipeline | Plus image scanning, SBOM, signing, and signed provenance |
    | A canary verdict in a function | A rollout controller (Argo Rollouts, Flagger) polling metrics and promoting or aborting on its own |
    | Scenarios in a table | Real traffic split by a service mesh or ingress weight |
    | `replicas: 2` | Horizontal autoscaling on a metric that reflects real load |
    | One environment | dev, staging, prod, with promotion between them |

    ---
    ## 🚀 Advanced Build

    - **Actually run it.** `kind` or `minikube` gives you a real cluster on your
      laptop in two minutes. Applying your manifests and watching a probe fail is
      worth more than reading about probes.
    - **Break the readiness probe on purpose.** Point it at a path that 404s and
      watch the deploy hang instead of serving broken traffic. That is the probe
      doing its job, and it is worth seeing once.
    - **Cost the cluster.** Two nodes of the size in the Terraform, running all
      month, in your firm's region. Compare with what your model calls cost.
    - **Work out your canary's sample time.** At your real request volume, how
      long must 5% of traffic run before the interval on your eval score clears
      zero? That number decides whether a canary is a twenty-minute step in your
      pipeline or a two-week one. For low-volume internal tools it can be so
      long that shadowing offline is the better option.
    """)
    return


if __name__ == "__main__":
    app.run()
