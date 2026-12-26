**English** · [Deutsch](README.de.md)

# Linux & Platform Engineering

**[Open the interactive gallery](https://matesc4.github.io/github-showcase/?lang=en)** · [Deutsche Galerie](https://matesc4.github.io/github-showcase/?lang=de) · [Test runs](https://github.com/matesc4/github-showcase/actions/workflows/ci.yml)

How do you know a service is responding correctly after a change? These examples connect Linux operations, Kubernetes and automated checks. The browser demos use sample data. The linked guides lead to the code and tests.

## Six starting points

| Project or lab | What to investigate | Try it |
| --- | --- | --- |
| **[Linux and systemd](https://github.com/matesc4/linux-service-reliability-lab)** | Distinguish a process restart from a valid reply or a start limit. | [Open demo](https://matesc4.github.io/github-showcase/projects/linux-service-reliability-lab/index.html?lang=en) · [ZIP](https://github.com/matesc4/linux-service-reliability-lab/archive/refs/heads/main.zip) |
| **[Kubernetes and Kustomize](11-incident-triage/kind-lab/README.en.md)** | Investigate a stalled rollout and verify recovery after a Deployment rollback. | [Open triage](https://matesc4.github.io/github-showcase/11-incident-triage/index.html?lang=en) |
| **[VM maintenance](https://github.com/matesc4/infrastructure-maintenance-preflight)** | Seven checks distinguish blockers from missing evidence. | [Open demo](https://matesc4.github.io/github-showcase/projects/infrastructure-maintenance-preflight/index.html?lang=en) · [ZIP](https://github.com/matesc4/infrastructure-maintenance-preflight/archive/refs/heads/main.zip) |
| **[GPU admission control](https://github.com/matesc4/gpu-capacity-admission-control)** | See why a job can wait even when it fits in memory. | [Open demo](https://matesc4.github.io/github-showcase/projects/gpu-capacity-admission-control/index.html?lang=en) · [ZIP](https://github.com/matesc4/gpu-capacity-admission-control/archive/refs/heads/main.zip) |
| **[Benchmark quality](https://github.com/matesc4/benchmark-quality-telemetry)** | Test how warm-ups and missing trials affect the ranking. | [Open demo](https://matesc4.github.io/github-showcase/projects/benchmark-quality-telemetry/index.html?lang=en) · [ZIP](https://github.com/matesc4/benchmark-quality-telemetry/archive/refs/heads/main.zip) |
| **[Read-only MCP](https://github.com/matesc4/read-only-mcp-server)** | Verify that a rejected write leaves the catalogue unchanged. | [Open demo](https://matesc4.github.io/github-showcase/projects/read-only-mcp-server/index.html?lang=en) · [ZIP](https://github.com/matesc4/read-only-mcp-server/archive/refs/heads/main.zip) |

**Kubernetes in a test cluster.** Both original endpoints stayed ready during a deliberately stalled rollout. The HTTP probe returned `ready` before the change, during the stall and after rollback. Three samples cannot establish continuous availability. [Observations and limits](11-incident-triage/kind-lab/README.en.md) · [Security policy](SECURITY.md)

## Two recovery experiments

- **[GitOps with Argo CD](https://matesc4.github.io/github-showcase/11-incident-triage/labs/index.html?lang=en#gitops)** · On an isolated K3s node, Argo CD repaired a deliberate ConfigMap edit without a new commit. A later commit restored the original desired value. [Code and run receipt](11-incident-triage/argocd-lab/README.en.md)
- **[Process failover](https://matesc4.github.io/github-showcase/11-incident-triage/labs/index.html?lang=en#failover)** · When does the client get a valid reply after the active process exits? Ten runs on one host, 320 requests and one failure per run. [Experiment and measurements](11-incident-triage/failover-lab/README.en.md)

## From diagnosis to a customer decision

- [Linux support case](https://github.com/matesc4/linux-service-reliability-lab/blob/main/SUPPORT-CASE.md) · What blocks the release and what evidence does the application team need? [Offline tests](https://github.com/matesc4/linux-service-reliability-lab/actions/workflows/ci.yml)
- [Maintenance decision](https://github.com/matesc4/infrastructure-maintenance-preflight/blob/main/SUPPORT-CASE.md) · When is proof of a successful restore missing? [Offline tests](https://github.com/matesc4/infrastructure-maintenance-preflight/actions/workflows/ci.yml)

## Additional exercises and offline use

The [gallery](https://matesc4.github.io/github-showcase/?lang=en) contains 21 bilingual work samples. Five standalone projects complement 16 exercises. Kubernetes triage is one of those 16 and includes both recovery experiments.

[Download the gallery and 16 exercises](https://github.com/matesc4/github-showcase/archive/refs/heads/main.zip) · Extract the ZIP and open `index.html`. The five projects above have separate downloads. The showcase license applies to this repository only.

## Before and after · local photo preparation

| Input · 960 × 600 px | Output · 720 × 450 px |
| --- | --- |
| ![Test device with a fictional ID](local-photo-prep/examples/eingabe.png) | ![Smaller JPEG with the ID covered](local-photo-prep/examples/ausgabe.jpg) |

[Run the Python tool](local-photo-prep/README.en.md) or [open the image comparison](https://matesc4.github.io/github-showcase/local-photo-prep/index.html?lang=en). The ID is covered before resizing so its pixels cannot affect the smaller image.

## AI & review

| Preview | Try it yourself |
| --- | --- |
| [<img src="tool-use-case-study/preview.svg" width="226" alt="Did the assistant move the right card?">](tool-use-case-study/README.en.md) | **[Did the assistant move the right card?](tool-use-case-study/README.en.md)**<br>Four identical replies, four board states. In two cases the count looks right.<br>[Open demo](https://matesc4.github.io/github-showcase/tool-use-case-study/index.html?lang=en) |
| [<img src="document-review-demo/preview.svg" width="226" alt="Two totals for one project">](document-review-demo/README.en.md) | **[Two totals for one project](document-review-demo/README.en.md)**<br>Check a €1,480 summary against three approved line items. Which figure changes?<br>[Open demo](https://matesc4.github.io/github-showcase/document-review-demo/index.html?lang=en) |
| [<img src="05-gguf-metadata/preview.svg" width="226" alt="Read a GGUF header">](05-gguf-metadata/README.en.md) | **[Read a GGUF header](05-gguf-metadata/README.en.md)**<br>Inspect three text fields and zero tensors. Cut one byte and find where the reader stops.<br>[Open demo](https://matesc4.github.io/github-showcase/05-gguf-metadata/index.html?lang=en) |
| [<img src="11-incident-triage/preview.svg" width="226" alt="Triage a cluster incident">](11-incident-triage/README.en.md) | **[Triage a cluster incident](11-incident-triage/README.en.md)**<br>Compare fictional Kubernetes observations. Distinguish stale evidence from a current failure. [Separate reproducible kind lab](11-incident-triage/kind-lab/README.en.md).<br>[Open demo](https://matesc4.github.io/github-showcase/11-incident-triage/index.html?lang=en) |
| [<img src="12-gguf-comparator/preview.svg" width="226" alt="Compare GGUF metadata">](12-gguf-comparator/README.en.md) | **[Compare GGUF metadata](12-gguf-comparator/README.en.md)**<br>Compare tokenizer and chat-template metadata independently. Missing data is not a match.<br>[Open demo](https://matesc4.github.io/github-showcase/12-gguf-comparator/index.html?lang=en) |
| [<img src="13-evidence-recovery/preview.svg" width="226" alt="Resume and verify a task">](13-evidence-recovery/README.en.md) | **[Resume and verify a task](13-evidence-recovery/README.en.md)**<br>An interrupted fictional task reports success. Check whether the expected evidence really exists.<br>[Open demo](https://matesc4.github.io/github-showcase/13-evidence-recovery/index.html?lang=en) |

## Interface timing

| Preview | Try it yourself |
| --- | --- |
| [<img src="01-late-responses/preview.svg" width="226" alt="When the oldest reply arrives last">](01-late-responses/README.en.md) | **[When the oldest reply arrives last](01-late-responses/README.en.md)**<br>Open A, B and A again. A request number keeps the new blue palette on screen.<br>[Open demo](https://matesc4.github.io/github-showcase/01-late-responses/index.html?lang=en) |
| [<img src="02-save-while-typing/preview.svg" width="226" alt="Typing while a save is pending">](02-save-while-typing/README.en.md) | **[Typing while a save is pending](02-save-while-typing/README.en.md)**<br>The save confirms Alpha. The editor must keep Beta as an unsaved draft.<br>[Open demo](https://matesc4.github.io/github-showcase/02-save-while-typing/index.html?lang=en) |
| [<img src="03-copy-feedback/preview.svg" width="226" alt="Two clicks, two timers">](03-copy-feedback/README.en.md) | **[Two clicks, two timers](03-copy-feedback/README.en.md)**<br>Click again after 1.5 seconds. The second message should last until 3.5 seconds.<br>[Open demo](https://matesc4.github.io/github-showcase/03-copy-feedback/index.html?lang=en) |


## Images & geometry

| Preview | Try it yourself |
| --- | --- |
| [<img src="local-photo-prep/examples/ausgabe.jpg" width="226" alt="Cover an ID before resizing">](local-photo-prep/README.en.md) | **[Cover an ID before resizing](local-photo-prep/README.en.md)**<br>Compare a 960 × 600 test image with the masked 720 × 450 JPEG.<br>[Open demo](https://matesc4.github.io/github-showcase/local-photo-prep/index.html?lang=en) |
| [<img src="04-mesh-edges/preview.svg" width="226" alt="Which mesh edges are wrong?">](04-mesh-edges/README.en.md) | **[Which mesh edges are wrong?](04-mesh-edges/README.en.md)**<br>Remove, duplicate or flip one face of a tetrahedron. Compare the three affected edges.<br>[Open demo](https://matesc4.github.io/github-showcase/04-mesh-edges/index.html?lang=en) |


## Files & data

| Preview | Try it yourself |
| --- | --- |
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

For the Python examples, use Python 3.13 (as in CI). In a disposable virtual environment, install the declared image dependency only if needed; read the [known Pillow advisory](SECURITY.md) first:

~~~sh
python -m pip install --disable-pip-version-check --only-binary=:all: --no-deps -r local-photo-prep/requirements.txt
python -B -m unittest discover -s local-photo-prep -v
python -B -m unittest discover -s 09-write-conflicts -v
python -B -m unittest discover -s 10-folder-inventory -v
python -B -m unittest discover -s scripts -v
~~~

The [GitHub Actions workflow](.github/workflows/ci.yml) runs three separate jobs:

- **Offline demo tests**: Node.js logic and simulated-page tests.
- **Local image helper tests**: Python image preparation, SQLite write conflicts and bounded directory inventory.
- **Disposable Kubernetes readiness and rollback**: manifest/evidence checks followed by the real kind lab, restricted to an ephemeral GitHub-hosted Linux runner. It does not use a production context or deploy externally.

The workflow has read-only repository permissions and does not use repository secrets. [Run history](https://github.com/matesc4/github-showcase/actions/workflows/ci.yml).

The [website workflow](.github/workflows/pages.yml) validates the asset list and the checksums of the five project pages. Only the deployment job on `main` receives Pages write permissions.

The [website tests](scripts/test_incident_labs.py) check both labs offline and compare the measurements with the displayed results. They do not repeat the live experiments.

## License

The [MIT License](LICENSE) covers the original code, tests, documentation, illustrations and fictional sample data in this repository. You may adapt them and use them commercially. Include the copyright and permission notices in all copies or substantial portions. Third-party dependencies such as Pillow retain their own licenses.

The bundled [IBM Plex fonts](fonts/PROVENANCE.txt) use the [SIL Open Font License 1.1](fonts/OFL.txt).
