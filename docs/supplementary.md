# InkCheck   /   Supplement
## Reproduce the hardest case

Open https://inkcheck-297.wavysouffle4.chatgpt.site and choose Model error. The classifier returns seven for row 1572. Type 9 in Expected digit to trigger the conflict instruction. Clear the pad to verify the blank route.

![The uncorrected error enters the draft queue.](docs/desk2.png)

## Source guide

src/train.py defines split, augment, fit and train. The snapshot records exactly which rows train each model. app/model.js stores the matrices and twelve examples. app/agents.js implements readDigit, retrieve and review. The browser audit reads the deployed functions directly and records candidate scores, evidence and decisions in reports/agents.json.

## Presentation and links

The recorded demonstration is video/demo.webm. The full presentation is video/final_presentation_github.mp4. Its text is in video/script.json. Watch on YouTube at https://youtu.be/W-YIShE3mGk The target repository is https://github.com/ShilpaYR/Project-assignment-submission-Group

---
# 02   Decision audit
## Inspect the route and the evidence

![The ambiguous example includes a separate policy search for rescan.](docs/desk1.png)

![Exact-match evaluation on sixteen queries and citation copying on five cases.](reports/figures/agents.png)

The route uses structured signals. Search uses a small keyword vocabulary. The independent query set gives credit only to positive-score matches. A missed phrase receives zero even when the related route works.

---
# 03   Run evidence
## MLflow experiment history

![Local experiment browser with selected models and trial runs.](docs/mlflow.png)

Start the tracking server after training. Open http://127.0.0.1:5001 and select InkCheck under Model training. The CSV export in reports/mlflow.csv contains metrics from repeated development runs. Each search contains eight trials. Use reports/registry.json to find the exact selected run and model hash associated with the executed notebook.

## Release controls

The tests check split membership, augmentation, quality floors, exported probabilities and the five decision routes. The proposed quality floors are 0.94 macro F1 and 0.98 accuracy among drafts. If a future build fails, retain the existing bundle and inspect the affected rows before deployment. To roll back, restore a previously tested app directory and verify the model digest and sample cases again.

---
# 04   Scalar evidence
## TensorBoard

![Recorded TensorBoard test scalars.](docs/tensorboard.png)

Open http://127.0.0.1:6006 after starting TensorBoard. Filter for training/loss or validation/macro_F1. A trial number identifies a configuration and an epoch identifies a step within one fit. Test scalars are single observations per run.

## Future evaluation

The optional judge script generates a short instruction from the retrieved passage and asks a model to score relevance and support. This would use the same model for both tasks, introducing self-preference risk. Collect independent human ratings before treating any judge scores as reliable. No hosted judge outputs were used for the reported scores.
