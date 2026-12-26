**English** · [Deutsch](README.de.md)

# Linux & Platform Engineering

**[Explore the operational cases](https://matesc4.github.io/github-showcase/?lang=en#labs)** · [Core logic](11-incident-triage/kind-lab/run.mjs) · [Tests](11-incident-triage/kind-lab/test.mjs) · [Measurements](https://matesc4.github.io/github-showcase/Messung.html?lang=en) · [GitHub Actions](https://github.com/matesc4/github-showcase/actions/workflows/ci.yml)

**Matej Š.** · A colleague and I ran OpenShift and OKD clusters for development and production. I built ABBAG’s IT infrastructure and ran IT operations on my own for four years. These are my personal lab experiments.

## Three operational decisions

| Project or lab | What to investigate | Try it |
| --- | --- | --- |
| **[Kubernetes in a test cluster](11-incident-triage/kind-lab/README.en.md)** | The new pod is running but the rollout has stalled. Which endpoints are still ready? | [Three checkpoints](11-incident-triage/kind-lab/README.en.md#observed-result) · [Triage demo](https://matesc4.github.io/github-showcase/11-incident-triage/index.html?lang=en) |
| **[Linux monitoring](operations/monitoring/README.md)** | Is the gateway unready or is an observation missing? | [Five checkpoints](https://matesc4.github.io/github-showcase/operations/index.html?lang=en) |
| **[Check the Linux service response](https://github.com/matesc4/linux-service-reliability-lab)** | The service is running again. Does it reply correctly? | [Open demo](https://matesc4.github.io/github-showcase/projects/linux-service-reliability-lab/index.html?lang=en) · [ZIP](https://github.com/matesc4/linux-service-reliability-lab/archive/refs/heads/main.zip) |

**[Kubernetes test run 27](https://github.com/matesc4/github-showcase/actions/runs/51946094602/job/160607299244)** · Both original endpoints stayed ready during a deliberately stalled rollout. The HTTP probe returned `ready` before the change, during the stall and after rollback. Three samples cannot establish continuous availability. [Run record](11-incident-triage/kind-lab/run-27.json) · [Security policy](SECURITY.md)

## Two more incident triage experiments

- **[GitOps with Argo CD](https://matesc4.github.io/github-showcase/11-incident-triage/labs/index.html?lang=en#gitops)** · On an isolated K3s node, Argo CD repaired a deliberate ConfigMap edit without a new commit. A later commit restored the original desired value. [Interactive diagram](https://matesc4.github.io/github-showcase/?lang=en#gitops) · [Code and run receipt](11-incident-triage/argocd-lab/README.en.md)
- **[Process failover](https://matesc4.github.io/github-showcase/11-incident-triage/labs/index.html?lang=en#failover)** · One of 32 requests failed in each run. [Ten runs on one host](https://matesc4.github.io/github-showcase/Messung.html?lang=en) measured 96.3–99.3 ms until the first valid standby response, including the wait for the next probe. [Experiment and measurements](11-incident-triage/failover-lab/README.en.md)

## From diagnosis to a customer decision

- [Linux support case](https://github.com/matesc4/linux-service-reliability-lab/blob/main/SUPPORT-CASE.md) · What blocks the release and what evidence does the application team need? [Offline tests](https://github.com/matesc4/linux-service-reliability-lab/actions/workflows/ci.yml)
- [Maintenance decision](https://github.com/matesc4/infrastructure-maintenance-preflight/blob/main/SUPPORT-CASE.md) · When is proof of a successful restore missing? [Offline tests](https://github.com/matesc4/infrastructure-maintenance-preflight/actions/workflows/ci.yml)

## Linux, Windows and WSL2

[Eight operational questions](operations/README.md) · [DNS fallback](operations/dns/README.md) · [Resume a model comparison](operations/benchmark/README.md) · [Restore and release checks](operations/controls/README.md)

[Benchmark report and CSV](https://matesc4.github.io/github-showcase/operations/benchmark.html?lang=en) · [Monitoring integration test](operations/monitoring/integration.py)

## Archive · 24 work samples

The [gallery](https://matesc4.github.io/github-showcase/?lang=en#archive) contains 24 bilingual work samples. Five standalone projects complement 19 exercises, including Linux monitoring, DNS fallback and benchmark recovery. Kubernetes triage is one of those 19 and includes both recovery experiments.

[Download the gallery and 19 exercises](https://github.com/matesc4/github-showcase/archive/refs/heads/main.zip) · Extract the ZIP and open `index.html`. The five standalone projects have separate downloads. The showcase license applies to this repository only.

### Capacity, benchmarks and MCP

| Project or lab | What to investigate | Try it |
| --- | --- | --- |
| **[GPU](https://github.com/matesc4/gpu-capacity-admission-control)** | Compare FIFO and backfill. Coral waits six minutes less. | [Open demo](https://matesc4.github.io/github-showcase/projects/gpu-capacity-admission-control/index.html?lang=en) · [ZIP](https://github.com/matesc4/gpu-capacity-admission-control/archive/refs/heads/main.zip) |
| **[Benchmark](https://github.com/matesc4/benchmark-quality-telemetry)** | Review local log timings and synthetic model comparisons. | [Open demo](https://matesc4.github.io/github-showcase/projects/benchmark-quality-telemetry/index.html?lang=en) · [ZIP](https://github.com/matesc4/benchmark-quality-telemetry/archive/refs/heads/main.zip) |
| **[MCP](https://github.com/matesc4/read-only-mcp-server)** | How does the server handle an unlisted update tool? | [Open demo](https://matesc4.github.io/github-showcase/projects/read-only-mcp-server/index.html?lang=en) · [ZIP](https://github.com/matesc4/read-only-mcp-server/archive/refs/heads/main.zip) |

## Before and after · local photo preparation

| Input · 960 × 600 px | Output · 720 × 450 px |
| --- | --- |
| ![Test device with a fictional ID](local-photo-prep/examples/eingabe.png) | ![Smaller JPEG with the ID covered](local-photo-prep/examples/ausgabe.jpg) |

[Run the Python tool](local-photo-prep/README.en.md) or [open the image comparison](https://matesc4.github.io/github-showcase/local-photo-prep/index.html?lang=en). The ID is covered before resizing so its pixels cannot affect the smaller image.

## AI & review

| Preview | Try it yourself |
| --- | --- |
| [<img src="tool-use-case-study/preview.svg" width="226" alt="Did the assistant move the right card?">](tool-use-case-study/README.en.md) | **[Did the assistant move the right card?](tool-use-case-study/README.en.md)**<br>Four identical replies, four board states. In two cases the count looks right.<br>[Open demo](https://matesc4.github.io/github-showcase/tool-use-case-study/index.html?lang=en) |
| **INC-042** | [Check an incident report](document-review-demo/README.en.md) · The process starts at 09:14:00 UTC. The external probe reports HTTP 200 at 09:14:19. [Open demo](https://matesc4.github.io/github-showcase/document-review-demo/index.html?lang=en) |
| [<img src="12-gguf-comparator/preview.svg" width="226" alt="Compare GGUF metadata">](12-gguf-comparator/README.en.md) | **[Compare GGUF metadata](12-gguf-comparator/README.en.md)**<br>Compare tokenizer and chat-template metadata independently. Missing data is not a match.<br>[Open demo](https://matesc4.github.io/github-showcase/12-gguf-comparator/index.html?lang=en) |
| [<img src="13-evidence-recovery/preview.svg" width="226" alt="Resume and verify a task">](13-evidence-recovery/README.en.md) | **[Resume and verify a task](13-evidence-recovery/README.en.md)**<br>An interrupted fictional task reports success. Check whether the expected evidence really exists.<br>[Open demo](https://matesc4.github.io/github-showcase/13-evidence-recovery/index.html?lang=en) |

## Asynchronous interfaces

| Preview | Try it yourself |
| --- | --- |
| [<img src="01-late-responses/preview.svg" width="226" alt="When the oldest reply arrives last">](01-late-responses/README.en.md) | **[When the oldest reply arrives last](01-late-responses/README.en.md)**<br>Open A, B and A again. A request number keeps the new blue palette on screen.<br>[Open demo](https://matesc4.github.io/github-showcase/01-late-responses/index.html?lang=en) |
| [<img src="02-save-while-typing/preview.svg" width="226" alt="Typing while a save is pending">](02-save-while-typing/README.en.md) | **[Typing while a save is pending](02-save-while-typing/README.en.md)**<br>The save confirms Alpha. The editor must keep Beta as an unsaved draft.<br>[Open demo](https://matesc4.github.io/github-showcase/02-save-while-typing/index.html?lang=en) |
| [<img src="03-copy-feedback/preview.svg" width="226" alt="Two clicks, two timers">](03-copy-feedback/README.en.md) | **[Two clicks, two timers](03-copy-feedback/README.en.md)**<br>Click again after 1.5 seconds. The second message should last until 3.5 seconds.<br>[Open demo](https://matesc4.github.io/github-showcase/03-copy-feedback/index.html?lang=en) |


## Algorithms

| Preview | Try it yourself |
| --- | --- |
| [<img src="04-mesh-edges/preview.svg" width="226" alt="Which mesh edges are wrong?">](04-mesh-edges/README.en.md) | **[Which mesh edges are wrong?](04-mesh-edges/README.en.md)**<br>Remove, duplicate or flip one face of a tetrahedron. Compare the three affected edges.<br>[Open demo](https://matesc4.github.io/github-showcase/04-mesh-edges/index.html?lang=en) |


## Files and data

| Preview | Try it yourself |
| --- | --- |
| [<img src="05-gguf-metadata/preview.svg" width="226" alt="Read a GGUF header">](05-gguf-metadata/README.en.md) | **[Read a GGUF header](05-gguf-metadata/README.en.md)**<br>Inspect three text fields and zero tensors. Cut one byte and find where the reader stops.<br>[Open demo](https://matesc4.github.io/github-showcase/05-gguf-metadata/index.html?lang=en) |
| [<img src="06-jsonl-check/preview.svg" width="226" alt="Recover valid JSONL rows">](06-jsonl-check/README.en.md) | **[Recover valid JSONL rows](06-jsonl-check/README.en.md)**<br>Keep rows 1 and 4. Distinguish broken syntax from a duplicate key.<br>[Open demo](https://matesc4.github.io/github-showcase/06-jsonl-check/index.html?lang=en) |
| [<img src="07-zip-contents/preview.svg" width="226" alt="One extra file in a ZIP">](07-zip-contents/README.en.md) | **[One extra file in a ZIP](07-zip-contents/README.en.md)**<br>An archive can open correctly and still contain a file outside the approved list.<br>[Open demo](https://matesc4.github.io/github-showcase/07-zip-contents/index.html?lang=en) |
| [<img src="08-accent-search/preview.svg" width="226" alt="Find Café on line 7">](08-accent-search/README.en.md) | **[Find Café on line 7](08-accent-search/README.en.md)**<br>Search for “cafe #7” across accents while keeping line 70 out of the results.<br>[Open demo](https://matesc4.github.io/github-showcase/08-accent-search/index.html?lang=en) |
| [<img src="09-write-conflicts/preview.svg" width="226" alt="Two writers, one version">](09-write-conflicts/README.en.md) | **[Two writers, one version](09-write-conflicts/README.en.md)**<br>Both writers start from the same version. The second must detect the first change.<br>[Open demo](https://matesc4.github.io/github-showcase/09-write-conflicts/index.html?lang=en) |
| [<img src="10-folder-inventory/preview.svg" width="226" alt="Count files without looping">](10-folder-inventory/README.en.md) | **[Count files without looping](10-folder-inventory/README.en.md)**<br>Count two files, skip a link back to the parent and check what makes a count incomplete.<br>[Open demo](https://matesc4.github.io/github-showcase/10-folder-inventory/index.html?lang=en) |

The previews illustrate specific test cases. The individual guides explain how to reproduce them, what to expect and where each check stops.

## Run the tests

From the repository root, with Node.js 24:

~~~sh
node --test "*/test.mjs"
node --test 11-incident-triage/kind-lab/test.mjs
~~~

The offline tests exercise deterministic logic and lightweight DOM models, not a fully rendered browser. The lab tests also check the evidence validation and manifest without provisioning a cluster.

For the Python examples, use Python 3.13 (as in CI). In a disposable virtual environment, install the declared image dependency only if needed. Read the [known Pillow advisory](SECURITY.md) first:

~~~sh
python -m pip install --disable-pip-version-check --only-binary=:all: --no-deps -r local-photo-prep/requirements.txt
python -B -m unittest discover -s local-photo-prep -v
python -B -m unittest discover -s 06-jsonl-check -v
python -B -m unittest discover -s 07-zip-contents -v
python -B -m unittest discover -s 09-write-conflicts -v
python -B -m unittest discover -s 10-folder-inventory -v
python -B -m unittest discover -s scripts -v
~~~

The [GitHub Actions workflow](.github/workflows/ci.yml) runs four jobs:

- **Offline demo tests** · Node.js logic and simulated-page tests.
- **Python tests for SQLite, files and archives** · SQLite write conflicts, folder inventory, JSONL checks and ZIP contents.
- **Local image helper tests** · Image preparation and CLI after the data checks pass.
- **Disposable Kubernetes readiness and rollback** · manifest/evidence checks followed by the real kind lab, restricted to an ephemeral GitHub-hosted Linux runner. It does not use a production context or deploy externally.

The workflow has read-only repository permissions and does not use repository secrets. [Run history](https://github.com/matesc4/github-showcase/actions/workflows/ci.yml).

The [website workflow](.github/workflows/pages.yml) validates the asset list and the checksums of the five project pages. Only the deployment job on `main` receives Pages write permissions.

The [website tests](scripts/test_incident_labs.py) check both labs offline and compare the measurements with the displayed results. The 44 offline tests cover Argo CD (28), the K3s record (6) and process failover (10). The separate [kind run 27](11-incident-triage/kind-lab/run-27.json) tested rollback in a temporary cluster.

## License

The [MIT License](LICENSE) covers the original code, tests, documentation, illustrations and fictional sample data in this repository. You may adapt them and use them commercially. Include the copyright and permission notices in all copies or substantial portions. Third-party dependencies such as Pillow retain their own licenses.

The bundled [IBM Plex fonts](fonts/PROVENANCE.txt) use the [SIL Open Font License 1.1](fonts/OFL.txt).
