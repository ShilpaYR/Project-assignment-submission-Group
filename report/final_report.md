# InkCheck
## Selective recognition for handwritten inventory slips

CMPE 297 • San José State University • December 2026

Shilpa Yelkur Ramakrishnaiah, Venkata Yashwanth Paladugu and Nitish Ratakonda

## Abstract

A single misread count can propagate through a warehouse batch. InkCheck combines a ten-class neural classifier with a review policy that uses confidence and an optional expected value. On a stratified holdout of 360 digit images, the classifier read 350 correctly. A linear baseline read 346 correctly. With a fixed 0.90 confidence threshold, 25 cases went to review, including nine errors. The remaining 335 drafts contained one error. A separate keyword retrieval test returned the right operating rule first for 12 of 16 queries. These small experiments support further evaluation of selective prediction under a review budget. They leave open how well the approach transfers to new writers, real slips and unfamiliar language.

![A correctly recognized benchmark image in the deployed application.](docs/desk0.png)

---
# 01   The review problem
## Introduction

An inventory clerk sees one cropped digit at a time. A correct prediction saves a keystroke. A confident mistake may require reconciling an entire batch. This asymmetry makes overall accuracy an incomplete description of the system. We ask how many cases a clerk must inspect and how many mistakes remain in the draft queue.

The interface accepts a single digit image or drawing, an optional expected digit and a short policy query. It returns ranked candidates, a route and a cited instruction. A batch verification step remains necessary. The application has no write access to an inventory ledger.

## Related work

Selective classification studies the tradeoff between coverage and risk [1]. We use the maximum class probability as a low-cost selection score. Guo and colleagues [2] motivate checking calibration separately from accuracy. Our reliability diagram compares observed correctness with mean confidence in each bin. Sparse bins limit precision.

The retrieval stage follows the idea of conditioning responses on supporting passages [3]. Our four-rule corpus and extractive composer make the source of every instruction visible. This design sacrifices paraphrase coverage. The optional generative experiment has no measured outcome here.

## Scope and comparison

A linear model supplies a useful control for learning interactions between nearby strokes. A convolutional network could exploit spatial locality. Starting from an eight-by-eight grid and a small training set, we chose a shallow network whose forward pass could be independently checked in JavaScript. This study makes no state-of-the-art accuracy claim.

---
# 02   Data and validation
## What an image represents

The scikit-learn digits collection contains 1,797 images from the test portion of the UCI Optical Recognition dataset [4]. Each feature counts active pixels in a four-by-four block of a normalized image. Flattening the resulting grid yields 64 numbers from zero to sixteen. Fixed division by sixteen maps all values into the unit interval. No dataset-wide statistics are fitted.

![Stratified counts for each class. The training partition contains 1,167 rows.](reports/figures/balance.png)

## Leakage controls

With seed 297, we reserve 360 rows for testing. We take 270 validation rows from the remaining pool, leaving 1,167 training rows. Both splits preserve label proportions. The snapshot contains row indices and a digest over the normalized features and labels. Tests check partition membership and augmentation bounds.

These partitions come from a fresh row split. The original benchmark protocol differs. Writer identifiers are unavailable here, so the same writer could contribute to more than one partition. Uploads and freehand drawings have no labeled evaluation set.

---
# 03   Training choices
## Objective and architecture

Logistic regression uses a linear score per digit. The alternative maps 64 inputs through a dense hidden layer with rectified linear units. The activation retains positive responses and allows nonlinear combinations of strokes. Softmax normalizes ten scores. Cross entropy minimizes the negative log probability of the correct digit, assigning large penalties to confident mistakes.

Adam adjusts updates using estimates of first and second moments. A 65-epoch ceiling limits trial cost. Some fits reached this ceiling before convergence. Training loss describes the optimization path and cannot establish generalization by itself.

## Search and augmentation

Optuna sampled eight configurations with replacement. Widths were 48, 96 and 128. Learning rates were 0.002, 0.005 and 0.01. Gaussian noise standard deviations were 0, 0.08 and 0.15. Nonzero noise creates one clipped training copy per image. Large rotations could change the label. Neither validation nor test examples were augmented for selection.

Macro F1 averages per-class harmonic means of precision and recall. It gives every digit equal influence. Trial 3 won with 0.9851 on validation using 96 units, a 0.01 learning rate and zero noise. A separate contrast adds noise at 0.08 while keeping width and learning rate fixed. Because the augmented set doubles in size, update counts can differ.

![Training objective and top-label reliability. Numbers beside points are bin counts.](reports/figures/learning.png)

---
# 04   From pixels to a decision
## Routing and evidence

A browser computes two matrix products with the exported weights. Subtracting the largest logit before exponentiation controls overflow. Across twelve embedded cases, the largest absolute difference from Python was below 0.000000000000001. These checks cover numerical parity on examples, while the separate test partition measures recognition quality.

The first rule sends a total normalized ink value below two to rescan. A conflicting expected digit takes priority over ordinary confidence review. The router holds a nonconflicting score below 0.90 and otherwise proposes a draft. The reference labels shown on examples never enter this decision.

![Entering the expected nine turns a high-confidence mistake into a conflict.](docs/desk3.png)

## Retrieval and evaluation

The reader, router, keyword retriever and composer execute in a fixed sequence. The route selects an instruction. A free-text query can retrieve a related rule without rewriting the decision. A word earns one point if present in the rule index. A zero score produces no search hit. The stages have no autonomous planning capability.

---
# 05   Recognition results
## Model comparison on 360 held-out rows

| Model | Accuracy | Macro F1 | Log loss |
|---|---|---|---|
| Linear baseline | 96.11% | 0.9610 | 0.1781 |
| MLP with noise | 97.22% | 0.9721 | 0.1049 |
| Selected MLP | 97.22% | 0.9720 | 0.1072 |

The selected network corrected four more images in aggregate than the linear model. The noise contrast ties its accuracy and slightly reduces log loss. The small macro F1 difference gives little basis for preferring augmentation. We retained the validation winner. A single split and repeated configurations limit the strength of the comparison.

![Rows are reference digits. Columns are predictions.](reports/figures/confusion.png)

The model missed four of 36 nines, two sixes, two fives, one eight and one one. Both misread sixes became fours. A targeted follow-up should inspect the lower loop and stroke closure before choosing new transforms.

---
# 06   Risk and evidence
## Operating point

Macro one-vs-rest ROC AUC was 0.9994. Ten-bin top-label expected calibration error was 0.0082. These aggregate values coexist with a 93.48% prediction for seven on row 1572, whose label is nine. The policy accepted 335 of 360 images as drafts, with 334 correct. Review captured nine of ten errors and also held sixteen correct cases. We did not measure the accuracy of a human reviewer.

![Ranking metrics evaluate each digit against all other labels.](reports/figures/curves.png)

## Query failures and drift

The sixteen authored queries have one relevant rule each. Precision at one and recall at two both equal 0.75. Ready, unsure, disagrees and illegible lack matching terms. All five scripted decisions included the retrieved sentence verbatim. That property is built into the template and does not establish semantic faithfulness. A blinded paraphrase set would provide stronger evidence.

A simulated intensity multiplier of 0.45 changed mean ink to 0.1371 against a training mean of 0.3056. Test accuracy remained 97.22%. In deployment, compare recent ink distributions and reviewed errors with a reference window. Investigate new devices before promoting a retrained model. No live drift history was collected.

---
# 07   Reproducibility and limits
## Operations

The local run records trials in MLflow and scalar events in TensorBoard. The model registry links an exported file to a run. A browser audit exercises five decisions. The included hosted workflow repeats training, checks quality gates and builds a container when run on GitHub. The public app serves static weights. GitHub Actions run 49044169803 completed training, testing and a Docker build in 113 seconds. The optional language-model evaluation remains untested.

## Conclusion

Reviewing 25 cases isolated nine errors while preserving 93.06% coverage. A confident wrong nine remains the most useful demonstration of residual risk. A follow-up should collect independent writers, capture difficult query paraphrases and select a review threshold using observed operator costs.

## Team contributions

The table assigns equal presentation time and proposed responsibilities. It does not certify personal work. The package and synthetic narration were AI-assisted.

| Assigned presenter | Scope to review and present | Slides |
|---|---|---|
| Shilpa Yelkur Ramakrishnaiah | Data, models and diagnostics | 1–5 |
| Venkata Yashwanth Paladugu | Routing, retrieval and evaluation | 6–10 |
| Nitish Ratakonda | Tracking, deployment and demo | 11–15 |

## References

[1] Geifman and El-Yaniv. Selective Classification for Deep Neural Networks. NeurIPS, 2017. https://arxiv.org/abs/1705.08500

[2] Guo et al. On Calibration of Modern Neural Networks. ICML, 2017. https://proceedings.mlr.press/v70/guo17a.html

[3] Lewis et al. Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. NeurIPS, 2020. https://arxiv.org/abs/2005.11401

[4] Alpaydin and Kaynak. Optical Recognition of Handwritten Digits. UCI Machine Learning Repository. CC BY 4.0. https://doi.org/10.24432/C50P49
