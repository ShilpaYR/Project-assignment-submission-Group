# InkCheck • A review desk for handwritten digits

[Open the public app](https://inkcheck-297.wavysouffle4.chatgpt.site) · [Report](report/final_report.pdf) · [Supplement](docs/supplementary.pdf) · [Executed notebook](notebooks/InkCheck.ipynb) · [Slides](deck/presentation.pptx) · [Presentation](video/final_presentation_github.mp4)

[**Watch the presentation on YouTube**](https://youtu.be/W-YIShE3mGk) · [Successful cloud training run](https://github.com/ShilpaYR/Project-assignment-submission-Group/actions/runs/49044169803)

[![InkCheck video](https://i.ytimg.com/vi/W-YIShE3mGk/hqdefault.jpg)](https://youtu.be/W-YIShE3mGk)

**Try the failure first.** Select **Model error**. The model assigns 93.48% to seven on a handwritten nine. Enter **9** under Expected digit. The predicted probabilities stay fixed while the decision changes from draft to conflict. Choose **Ambiguous** and search for **rescan** to see two separate sources of guidance.

![InkCheck conflict example](docs/desk3.png)

## Results

A 64 → 96 → 10 network got four more test images right than logistic regression. The fixed 90% cutoff held 25 cases for review, catching nine mistakes. The remaining 335 drafts included one wrong prediction. These results describe the benchmark split. Real warehouse images have not been validated.

| Test | Accuracy | Macro F1 | Log loss |
|---|---:|---:|---:|
| Logistic regression | 96.11% | 0.9610 | 0.1781 |
| Selected MLP | 97.22% | 0.9720 | 0.1072 |
| MLP with training noise | 97.22% | 0.9721 | 0.1049 |

![Diagnostics](reports/figures/learning.png)

[Class balance](reports/figures/balance.png) · [Confusion](reports/figures/confusion.png) · [ROC and PR](reports/figures/curves.png) · [Comparison](reports/figures/comparison.png) · [Rule evaluation](reports/figures/agents.png) · [Per-class metrics](reports/classes.json) · [Errors](reports/errors.json)

## Architecture

```mermaid
flowchart TD
 A[Normalized digits] --> B[Stratified split]
 B --> C[Optuna validation]
 C --> D[Holdout evaluation]
 D --> E[MLflow and TensorBoard]
 D --> F[Browser weights]
 G[Drawing or upload] --> H[Reader]
 F --> H
 H --> I[Route]
 J[Expected value] --> I
 I --> K[Policy retrieval]
 L[Text query] --> K
 K --> M[Cited draft]
 M --> N[Human verification]
```

The public app runs a deterministic, extractive workflow. It has no remote LLM dependency. The policy index found the right first passage on 12/16 authored queries. The five scripted answers copied the retrieved text. See [traces](reports/agents.json) for exact cases. The optional [writer and judge](pipelines/judge.py) experiment adds a feedback loop and MLflow traces. It has not been run. It requires the openai package and a locally configured OPENAI_API_KEY, incurs API charges and sends only synthetic cases and rule text. Run python pipelines/judge.py separately if needed.

## Reproduce on Python 3.12

For inference alone open app/index.html or run make demo and visit http://localhost:8080. For a container use docker build -t inkcheck . followed by docker run --rm -p 8080:80 inkcheck.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install chromium
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
make train
make audit
make test
python pipelines/monitor.py
```

Retraining replaces generated outputs. The notebook uses the same module. The model reaches the iteration ceiling on some configurations. Keep the fixed seed and check [the execution summary](docs/execution_summary.md) before interpreting differences.

After training, launch the following in separate terminals. Open [MLflow](http://127.0.0.1:5001) under Model training and [TensorBoard](http://127.0.0.1:6006) under Scalars. Use make dashboards with both ports free for automated screenshots.

```bash
mlflow server --backend-store-uri sqlite:///work/runs.sqlite --port 5001 --workers 1
tensorboard --logdir reports/tensorboard --port 6006
```

## Engineering evidence

The lifecycle checklist draws on Ben Wilson’s Machine Learning Engineering in Action, [Made With ML](https://github.com/GokuMohandas/Made-With-ML) and [Microsoft MLOps](https://github.com/microsoft/MLOps).

| Practice | Evidence and status |
|---|---|
| Data and validation | [Snapshot](reports/snapshot.json), [configuration](configs/train.json), [training](src/train.py) |
| Experiments and registry | [Trials](reports/results.json), [MLflow export](reports/mlflow.csv), [registry](reports/registry.json), [events](reports/tensorboard) |
| Observability | [MLflow](docs/mlflow.png), [TensorBoard](docs/tensorboard.png), [workflow audit](pipelines/audit.py) |
| Quality gates | [Tests](tests/test_project.py), [five passed](reports/tests.txt) |
| Monitoring | [Synthetic shift](reports/drift.json). Run python pipelines/monitor.py window.npy for normalized N × 64 inputs. Investigate Jensen-Shannon distances above 0.15, a provisional trigger. |
| Cloud training and testing | [GitHub Actions](.github/workflows/train.yml) configured for a hosted CPU runner. [Run 1 passed in 1m 53s](https://github.com/ShilpaYR/Project-assignment-submission-Group/actions/runs/49044169803). |
| Deployment | [Live inference](https://inkcheck-297.wavysouffle4.chatgpt.site), [Dockerfile](Dockerfile), [manual Pages workflow](.github/workflows/pages.yml). Docker build passed. Pages deployment unverified. |
| Release | Retain the last tested app bundle. Restore it if checks fail, compare the registry hash and replay the five scenarios. |

## Team contributions and presentation

CMPE 297 • San José State University. The following role allocation is proposed. AI-assisted preparation and generic synthetic speech do not establish individual participation.

| Presenter | Assigned work | Slides |
|---|---|---|
| Shilpa Yelkur Ramakrishnaiah | Data, tuning, diagnostics and reporting | 1–5 |
| Venkata Yashwanth Paladugu | Retrieval, decision logic, evaluation and reporting | 6–10 |
| Nitish Ratakonda | Tracking, cloud workflow, deployment and reporting | 11–15 |

[Video setup and chapters](video/README.md) · [Script](video/script.json) · [Captions](video/final_presentation.srt) · [Browser recording](video/demo.webm)

## Reproducibility

[Hosted workflow evidence](reports/hosted_run.json) covers training, browser evaluation, tests, drift analysis and the Docker build at commit 1803d09. The optional LLM judge remains untested.

## Data attribution

E. Alpaydin and C. Kaynak (1998), [Optical Recognition of Handwritten Digits](https://doi.org/10.24432/C50P49), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We used the scikit-learn subset, normalized the counts, re-split the rows and embedded twelve examples with scores.
