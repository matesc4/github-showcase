**English** · [Deutsch](README.de.md)

# Cloud & Platform Engineering · 21 work samples

**16 offline demos and 5 standalone projects · English and German.** Explore Linux services, Kubernetes rollbacks and local AI tools through reproducible tests with synthetic data.

## Start here

| Work sample | What it demonstrates |
| --- | --- |
| **[Linux service recovery](https://github.com/matesc4/linux-service-reliability-lab)** | systemd reports an active service after a restart. Send a fresh request to distinguish recovery from a stale reply. |
| **[Kubernetes readiness & rollback lab](11-incident-triage/kind-lab/README.en.md)** | What happens when new pods fail their readiness check? A temporary Kubernetes cluster built with `kind` shows which endpoints stay ready and how to verify the rollback. |
| **[VM maintenance preflight](https://github.com/matesc4/infrastructure-maintenance-preflight)** | A 30-minute update fits a 35-minute window. The offline check shows why allowing 15 minutes for rollback changes the decision. |

In the [CI run on 23 December 2026](https://github.com/matesc4/github-showcase/actions/runs/51333254262), all three jobs passed. The two original endpoints were still ready when the rollout stalled. The HTTP check succeeded before the change, during the stall and after rollback. [Results and limits](11-incident-triage/kind-lab/README.en.md) · [Latest runs](https://github.com/matesc4/github-showcase/actions/workflows/ci.yml) · [Security policy](SECURITY.md)

The Linux lab offers fixture replay and an optional exercise with systemd in an isolated Linux environment. The [Kubernetes CI run](https://github.com/matesc4/github-showcase/actions/runs/51543762692) uses a test service in a temporary `kind` cluster. Maintenance, GPU scheduling and benchmark examples use synthetic data. All browser demos run offline. The samples contain no customer or employer data and make no claim about a production OpenShift deployment.

## Two support cases · December 2026

- **[Service active, wrong reply](https://github.com/matesc4/linux-service-reliability-lab/blob/main/SUPPORT-CASE.md)** · Why I keep the incident open, what I tell the customer and what the application team needs to investigate. [Linux tests](https://github.com/matesc4/linux-service-reliability-lab/actions/runs/51546706974)
- **[35 minutes left for maintenance](https://github.com/matesc4/infrastructure-maintenance-preflight/blob/main/SUPPORT-CASE.md)** · Why I postpone the update and how a missing restore record affects the decision. [Preflight tests](https://github.com/matesc4/infrastructure-maintenance-preflight/actions/runs/51546730377)

These cases are part of the two linked projects. Their automated tests run offline with sample data.

## Five standalone projects

Each project has its own repository, bilingual guide, offline view and tests. The showcase license applies to this repository only.

| Project | What to check | Download |
| --- | --- | --- |
| **[Linux service recovery](https://github.com/matesc4/linux-service-reliability-lab)** | A service is active after a restart. Does it answer a fresh request correctly? | [ZIP](https://github.com/matesc4/linux-service-reliability-lab/archive/refs/heads/main.zip) |
| **[VM maintenance preflight](https://github.com/matesc4/infrastructure-maintenance-preflight)** | A 30-minute update fits in 35 minutes. Is there time for a 15-minute rollback? | [ZIP](https://github.com/matesc4/infrastructure-maintenance-preflight/archive/refs/heads/main.zip) |
| **[GPU admission control](https://github.com/matesc4/gpu-capacity-admission-control)** | Why does a 4 GiB job wait when 8 GiB are free? Follow the queue until memory is released. | [ZIP](https://github.com/matesc4/gpu-capacity-admission-control/archive/refs/heads/main.zip) |
| **[Benchmark quality](https://github.com/matesc4/benchmark-quality-telemetry)** | Compare two model scores before and after removing warm-ups. Which model leads? | [ZIP](https://github.com/matesc4/benchmark-quality-telemetry/archive/refs/heads/main.zip) |
| **[Read-only MCP server](https://github.com/matesc4/read-only-mcp-server)** | Search a fictional catalog and verify that a rejected write leaves the record and file unchanged. | [ZIP](https://github.com/matesc4/read-only-mcp-server/archive/refs/heads/main.zip) |

## 16 offline demos

**[Download the 16 demos and the gallery](https://github.com/matesc4/github-showcase/archive/refs/heads/main.zip)** · Extract the ZIP and open the top-level `index.html`. The [gallery](index.html?lang=en) lists all 21 samples. The five projects above link to GitHub and download separately. GitHub displays HTML files as source.

## Before and after · local photo preparation

| Input · 960 × 600 px | Output · 720 × 450 px |
| --- | --- |
| ![Test device with a fictional ID](local-photo-prep/examples/eingabe.png) | ![Smaller JPEG with the ID covered](local-photo-prep/examples/ausgabe.jpg) |

[Run the Python tool](local-photo-prep/README.en.md) or [inspect the image comparison source](local-photo-prep/index.html?lang=en). The ID is covered before resizing so its pixels cannot affect the smaller image.

## AI & review

| Preview | Try it yourself |
| --- | --- |
| [<img src="tool-use-case-study/preview.svg" width="226" alt="Did the assistant move the right card?">](tool-use-case-study/README.en.md) | **[Did the assistant move the right card?](tool-use-case-study/README.en.md)**<br>Four identical replies, four board states. In two cases the count looks right.<br>[Demo source](tool-use-case-study/index.html?lang=en) |
| [<img src="document-review-demo/preview.svg" width="226" alt="Two totals for one project">](document-review-demo/README.en.md) | **[Two totals for one project](document-review-demo/README.en.md)**<br>Check a €1,480 summary against three approved line items. Which figure changes?<br>[Demo source](document-review-demo/index.html?lang=en) |
| [<img src="05-gguf-metadata/preview.svg" width="226" alt="Read a GGUF header">](05-gguf-metadata/README.en.md) | **[Read a GGUF header](05-gguf-metadata/README.en.md)**<br>Inspect three text fields and zero tensors. Cut one byte and find where the reader stops.<br>[Demo source](05-gguf-metadata/index.html?lang=en) |
| [<img src="11-incident-triage/preview.svg" width="226" alt="Triage a cluster incident">](11-incident-triage/README.en.md) | **[Triage a cluster incident](11-incident-triage/README.en.md)**<br>Compare fictional Kubernetes observations. Distinguish stale evidence from a current failure. [Separate reproducible kind lab](11-incident-triage/kind-lab/README.en.md).<br>[Demo source](11-incident-triage/index.html?lang=en) |
| [<img src="12-gguf-comparator/preview.svg" width="226" alt="Compare GGUF metadata">](12-gguf-comparator/README.en.md) | **[Compare GGUF metadata](12-gguf-comparator/README.en.md)**<br>Compare tokenizer and chat-template metadata independently. Missing data is not a match.<br>[Demo source](12-gguf-comparator/index.html?lang=en) |
| [<img src="13-evidence-recovery/preview.svg" width="226" alt="Resume and verify a task">](13-evidence-recovery/README.en.md) | **[Resume and verify a task](13-evidence-recovery/README.en.md)**<br>An interrupted fictional task reports success. Check whether the expected evidence really exists.<br>[Demo source](13-evidence-recovery/index.html?lang=en) |

## Interface timing

| Preview | Try it yourself |
| --- | --- |
| [<img src="01-late-responses/preview.svg" width="226" alt="When the oldest reply arrives last">](01-late-responses/README.en.md) | **[When the oldest reply arrives last](01-late-responses/README.en.md)**<br>Open A, B and A again. A request number keeps the new blue palette on screen.<br>[Demo source](01-late-responses/index.html?lang=en) |
| [<img src="02-save-while-typing/preview.svg" width="226" alt="Typing while a save is pending">](02-save-while-typing/README.en.md) | **[Typing while a save is pending](02-save-while-typing/README.en.md)**<br>The save confirms Alpha. The editor must keep Beta as an unsaved draft.<br>[Demo source](02-save-while-typing/index.html?lang=en) |
| [<img src="03-copy-feedback/preview.svg" width="226" alt="Two clicks, two timers">](03-copy-feedback/README.en.md) | **[Two clicks, two timers](03-copy-feedback/README.en.md)**<br>Click again after 1.5 seconds. The second message should last until 3.5 seconds.<br>[Demo source](03-copy-feedback/index.html?lang=en) |


## Images & geometry

| Preview | Try it yourself |
| --- | --- |
| [<img src="local-photo-prep/examples/ausgabe.jpg" width="226" alt="Cover an ID before resizing">](local-photo-prep/README.en.md) | **[Cover an ID before resizing](local-photo-prep/README.en.md)**<br>Compare a 960 × 600 test image with the masked 720 × 450 JPEG.<br>[Demo source](local-photo-prep/index.html?lang=en) |
| [<img src="04-mesh-edges/preview.svg" width="226" alt="Which mesh edges are wrong?">](04-mesh-edges/README.en.md) | **[Which mesh edges are wrong?](04-mesh-edges/README.en.md)**<br>Remove, duplicate or flip one face of a tetrahedron. Compare the three affected edges.<br>[Demo source](04-mesh-edges/index.html?lang=en) |


## Files & data

| Preview | Try it yourself |
| --- | --- |
| [<img src="06-jsonl-check/preview.svg" width="226" alt="Recover valid JSONL rows">](06-jsonl-check/README.en.md) | **[Recover valid JSONL rows](06-jsonl-check/README.en.md)**<br>Keep rows 1 and 4. Distinguish broken syntax from a duplicate key.<br>[Demo source](06-jsonl-check/index.html?lang=en) |
| [<img src="07-zip-contents/preview.svg" width="226" alt="One extra file in a ZIP">](07-zip-contents/README.en.md) | **[One extra file in a ZIP](07-zip-contents/README.en.md)**<br>An archive can open correctly and still contain a file outside the approved list.<br>[Demo source](07-zip-contents/index.html?lang=en) |
| [<img src="08-accent-search/preview.svg" width="226" alt="Find Café on line 7">](08-accent-search/README.en.md) | **[Find Café on line 7](08-accent-search/README.en.md)**<br>Search for “cafe #7” across accents while keeping line 70 out of the results.<br>[Demo source](08-accent-search/index.html?lang=en) |
| [<img src="09-write-conflicts/preview.svg" width="226" alt="Two writers, one version">](09-write-conflicts/README.en.md) | **[Two writers, one version](09-write-conflicts/README.en.md)**<br>Both writers start from the same version. The second must detect the first change.<br>[Demo source](09-write-conflicts/index.html?lang=en) |
| [<img src="10-folder-inventory/preview.svg" width="226" alt="Count files without looping">](10-folder-inventory/README.en.md) | **[Count files without looping](10-folder-inventory/README.en.md)**<br>Count two files, skip a link back to the parent and check what makes a count incomplete.<br>[Demo source](10-folder-inventory/index.html?lang=en) |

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
~~~

The [GitHub Actions workflow](.github/workflows/ci.yml) runs three separate jobs:

- **Offline demo tests**: Node.js logic and simulated-page tests.
- **Local image helper tests**: Python image preparation, SQLite write conflicts and bounded directory inventory.
- **Disposable Kubernetes readiness and rollback**: manifest/evidence checks followed by the real kind lab, restricted to an ephemeral GitHub-hosted Linux runner. It does not use a production context or deploy externally.

The workflow has read-only repository permissions and does not use repository secrets. [Run history](https://github.com/matesc4/github-showcase/actions/workflows/ci.yml) · [Verified run from 23 December 2026](https://github.com/matesc4/github-showcase/actions/runs/51333254262).

## License

The [MIT License](LICENSE) covers the original code, tests, documentation, illustrations and fictional sample data in this repository. You may adapt them and use them commercially. Include the copyright and permission notices in all copies or substantial portions. Third-party dependencies such as Pillow retain their own licenses.
