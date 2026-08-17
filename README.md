# devops-tools-skills

Production-inspired CI/CD platform using Jenkins, Docker, Kubernetes, Helm, SonarQube, Trivy, Prometheus, and Grafana.

Week 1 focus: **CI/CD foundations with Jenkins**.

GitHub: [devyanit05/devops-tools-skills](https://github.com/devyanit05/devops-tools-skills)

---

## What's in this repo

| Path | Purpose |
|------|---------|
| `app/` | Sample Python app — BMI calculator |
| `tests/` | Pytest suite (pipeline quality gate) |
| `jenkins/` | Jenkins declarative pipeline |
| `requirements.txt` | Python dependencies |
| `anchor.html` | Full 12-week learning plan tracker |

Future folders (planned): `helm/`, `k8s/`, `terraform/`

---

## Sample application

Small BMI calculator used to practice build → test → deploy:

- `app/bmi.py` — `calculate_bmi(weight_kg, height_m)` with input validation
- `tests/test_bmi.py` — happy path, rounding, invalid input cases

### Run locally

```bash
python -m pip install -r requirements.txt
python -m pytest tests/ -v
```

---

## Jenkins pipeline

**File:** `jenkins/Jenkinsfile`  
**Type:** Declarative pipeline — Checkout → Build → Test → Deploy

```
Checkout ──► Build ──► Test ──► Deploy
   │            │         │         │
   scm       pip+tar    pytest   unpack tar
             artifact   (gate)   (simulated)
```

### Stages

| Stage | What it does | Output / gate |
|-------|----------------|---------------|
| **Checkout** | Pull code from Git (`checkout scm`) | Source in workspace |
| **Build** | Install deps, create `dist/app-<BUILD_NUMBER>.tar.gz` | Tarball artifact |
| **Test** | Run `pytest` | Fails pipeline if tests fail |
| **Deploy** | Unpack tarball to `deploy/<target>/` | Simulated deploy (not real GCP/K8s yet) |

### Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `DEPLOY_TARGET` | `staging` | Folder under `deploy/` (e.g. `staging`, `demo`) |
| `SKIP_DEPLOY` | `false` | When `true`, run Checkout → Build → Test only |

### Post actions

- Echo final build result
- Archive tarball (`allowEmptyArchive: true` during learning — see trade-offs below)

### Run on Jenkins

1. Create a **Pipeline** job (or Multibranch Pipeline).
2. **Pipeline script from SCM** → Git → this repo.
3. **Script Path:** `jenkins/Jenkinsfile`
4. Build with default params, or set `SKIP_DEPLOY` / `DEPLOY_TARGET`.

Agent needs **Python 3** available as `python` or `python3`.

---

## Week 1 recap

*CI/CD engineering — Anchor Phase 1, Week 1*

### Day 1 — What a pipeline is

A pipeline is a repeatable sequence of stages. Each stage has a purpose. An **artifact** is output from a stage — evidence, input for the next stage, or the final deliverable.

At work, the **Autopilot** job (`newJenkinsFile-autopilot-XrayPublisher` in `plf/autopilot-access`) is a test-orchestration pipeline: Helm install → start manager → run tests → publish to XRay. It sits downstream of the build pipelines that produce Docker images.

### Day 2 — Guardrails

Three pipeline guardrails:

- **Quality gates** — auto stop when conditions fail (pytest red, coverage threshold, technical errors)
- **Approvals** — human sign-off before risky steps (e.g. prod deploy); Autopilot test jobs are fully automated
- **Secrets** — stored in Jenkins Credentials, injected via `withCredentials`; never in Git. Real example: expired Bitbucket token broke a job until credentials were rotated

### Day 3 — Hands-on Jenkinsfile

Built this pipeline from scratch:

- Declarative `pipeline { stages { ... } }`
- Four stages with a tarball artifact between Build and Deploy
- `post { always { archiveArtifacts } }`

Organized CI under `jenkins/` so Helm, K8s, and Terraform can live in sibling folders later.

### Day 4 — Reusable pipeline (parameters)

Added `parameters` and `when` so one Jenkinsfile supports multiple run modes:

- Full pipeline: Checkout → Build → Test → Deploy
- Test-only: `SKIP_DEPLOY = true` skips Deploy
- Different targets: `DEPLOY_TARGET` controls deploy folder

**Shared library:** not hands-on yet — see below.

### Day 5 — Troubleshooting practice

Practiced diagnosing pipeline failures from symptoms only:

| Symptom | Likely cause |
|---------|----------------|
| HTTP 401, file unchanged | Expired / rotated credentials |
| Queued forever on agent label | No free executor / agent down |
| Same namespace, second run fails | Jenkins lock + Helm release collision |
| Random test failures, pass in isolation | Poor test isolation under parallel runs |
| Downstream missing parameter | Parent didn't write/pass `.prop` file completely |
| Replay from Deploy, tar missing | Workspace cleaned; artifact not in workspace |

### Day 6 — Interview practice

Prepared a ~2 min walkthrough: pipeline stages, quality gate, simulated deploy, and trade-offs (see below).

---

## Reuse patterns (work + portfolio)

### Parameters (portfolio — done)

Custom inputs on the Build form. Jenkins exposes them as `params.NAME`. Used for `DEPLOY_TARGET` and `SKIP_DEPLOY`.

### Downstream jobs (Autopilot — documented)

Separate Jenkins jobs chained together. Parent finishes work, then triggers child with explicit parameters.

**Autopilot example** — Stage 3 *Publish Test Results*:

1. Parent collects test status, Jira IDs, timings, evidence path
2. Writes `xray_publisher.prop` (key=value lines)
3. Triggers downstream job:

```groovy
def props = readProperties file: 'xray_publisher.prop'
build job: '/CoP-Test/BNK-Test-Automation/XRay/CoP-Test-XRayPublisher',
      wait: true,
      parameters: props.collect { string(name: it.key, value: it.value) }
```

| Piece | Meaning |
|-------|---------|
| `build job: '...'` | Start another Jenkins job by path |
| `parameters: props.collect { ... }` | Pass each `.prop` line as a parameter |
| `wait: true` | Parent waits for child to finish |

Child job must declare matching parameters. Parent workspace files are **not** auto-shared — pass params, archive artifacts, or use `copyArtifact`.

Other Autopilot jobs (create/upgrade systems, run tests) follow the same pattern: **separate jobs, explicit handoff**.

### Shared library (planned)

Shared Groovy code imported by many Jenkinsfiles (e.g. `@Library('my-lib') _`).

- **Parameters** = configure *this* run
- **Downstream job** = hand off to *another* pipeline
- **Shared library** = reuse *code* across pipelines without duplicating Groovy

Requires Jenkins global library config — planned for hands-on when infra access allows. Portfolio Week 1 used parameters instead.

---

## Trade-offs (Week 1)

| Choice | Gave up | Why |
|--------|---------|-----|
| Simulated deploy | Real GCP/K8s deploy | Learn stage shape and parameters first; infra in later weeks |
| `allowEmptyArchive: true` | Strict artifact enforcement | Learning — avoid false fails; tighten to `false` in production |
| `agent any` | Pinned agent (e.g. `build-24G-dind`) | Portfolio runs on any agent with Python |
| No downstream job yet | XRay-style reuse | Keep Week 1 scope readable; pattern documented from Autopilot |

---

## What's next

| Week | Topic |
|------|-------|
| **Week 2** | Terraform + cloud foundations (GCP at Regnology; AWS concepts in plan) |
| **Week 7+** | Helm, Docker, Kubernetes |
| **Portfolio** | Add `helm/`, `k8s/`, `terraform/` folders as labs complete |

---

## Reference — Autopilot pipeline (work)

| Item | Value |
|------|-------|
| Repo | `plf/autopilot-access` (Bitbucket) |
| Jenkinsfile | `newJenkinsFile-autopilot-XrayPublisher` |
| Job | [CoP-Test-Autopilot-Access](https://jenkins.regnology.net/job/CoP-Test/job/BNK-Test-Automation/job/Autopilot/job/CoP-Test-Autopilot-Access/) |
| Downstream | `CoP-Test-XRayPublisher` |

Patterns borrowed: declarative stages, `withCredentials`, locks per namespace/cluster, downstream `build job`, artifact archival.
