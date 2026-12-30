# Run and check it

[Back to the README](../README.md)

## Check the numbers yourself, without the data

You need no graphics card. The tests compare the pages and the charts with the files in `results/`:

```bash
git clone https://github.com/Srimonchaari/Attribution-Guided-Mixed-Precision-Quantization-for-Dynamic-Facial-Expression-Recognition.git thesis
cd thesis
python3 -m venv .venv && source .venv/bin/activate
pip install torch==2.16.0 pytest==9.2.0 einops==0.8.2 numpy==2.5.5 pillow==13.0.0 matplotlib==3.11.2
pytest code
```

This needs Python 3.14, the version we test with. Some tests are skipped, because the thesis text is not in this repository.

## Run it yourself

The data and the model weights are not in this repository. Ask the [DFEW authors](https://dfew-dataset.github.io/) for the clips.
Take the code and the weights from [MAE DFER](https://github.com/sunlicai/MAE-DFER).

**Table C1. What you need and where to put it.**

| What | Where to put it |
| --- | --- |
| Face clips | `data/processed/clip_224x224_part_1` to `clip_224x224_part_11` |
| Lists of clips | `data/processed/dfew_fold1_train.csv`, `dfew_fold1_test.csv`, the same for folds 2 to 5 |
| Model code | `models/mae_dfer/` |
| Weights | `models/mae_dfer_dfew_fold1.pth` to `mae_dfer_dfew_fold5.pth` |

The scripts for steps 2 to 5 use the graphics chip of an Apple Mac (`mps`).

```bash
pip install -e ".[dev]"
export FOLD=1                                                         # repeat for 1 to 5
python code/step2_validation_clips.py                                 # set 350 clips aside
python code/step3_one_block.py 2                                      # shrink one block at a time to 2 bit
python code/step1_baseline.py --split test --count 0 --device mps     # full model
python code/step5_test.py                                             # small models
python code/step5_random.py                                           # 10 random sets of 4 blocks
```

After all five folds:

```bash
python code/step5_all_folds.py        # result 1
python code/step5_random_join.py      # result 4
python code/step5_stable_choice.py    # result 2, Table R5
python code/step6_graphs.py           # charts
python code/step6_method_figures.py   # Figure 1 and Figure R1
python code/step6_task_picture.py     # picture of the task sheet
pytest code                           # are the numbers here the same as in results/?
```

## Folders

```text
code/      one file for each task
results/   the saved numbers
docs/      results, questions, papers and the task sheet
thesis/    figures and charts
data/      the dataset (not in git)
models/    the model (not in git)
```
