# Execution record

The Python 3.12 run used one OpenBLAS and OpenMP thread. Notebook cells ran in sequence in a shared Python namespace with captured stdout and inline images. The sandbox blocked the usual Jupyter kernel transport. The training cell launched the same module used by CI. Artifacts were reproduced locally, including a registry version and TensorBoard events. Three development runs appear in the dashboard. Use the registry JSON for the notebook run ID.

| Stage | Observed result |
|---|---|
| Snapshot | 1,167 training, 270 validation and 360 test rows |
| Search | Eight trials, five unique settings, best macro F1 0.98511 |
| Linear baseline | 346 correct |
| Selected model | 350 correct, no augmentation |
| Noise contrast | 350 correct with noise standard deviation 0.08 |
| Draft rule | 335 drafts, one wrong. Nine other mistakes held for review |
| Browser parity | 12 fixtures, maximum absolute probability gap 7.77e-16 |
| Retrieval | 12 of 16 first hits. Four no-match queries |
| Automated checks | Five pytest tests passed. Five scripted UI routes passed |

The recording used the local app bundle. The public deployment returned the InkCheck page in a separate HTTP check. The demo weights match the selected export. Open the app and try Model error followed by expected digit 9. The reference label appears only for test fixtures.

No external language model calls, live monitoring, Docker execution or hosted training run are included in this evidence. The GitHub workflow is configured to perform a fresh evaluation on push. Screenshots and tests describe this build only.
