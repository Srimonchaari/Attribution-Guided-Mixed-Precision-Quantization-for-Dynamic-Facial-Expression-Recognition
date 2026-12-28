# Questions people asked

[Back to the README](../README.md)

## Do the mouth and the eyes get more bits than the hair?

No. The bits belong to a block, not to a place in the face. Every block works on the whole face.
The heatmap only tells us which block matters: if we shrink a block and the model looks somewhere else, this block is important.

## How does a heatmap become one number?

The video is cut into 800 small pieces, and the heatmap gives each piece a value: how much did it help the answer?
We compare the 800 values before and after we shrink a block. Heatmap change = 1 minus the correlation.
0 means the model looks at the same places. Near 1 means it looks somewhere else.

## How is the heatmap made? Does it need training?

No training. We use Grad CAM, a known method. It uses the gradient: if a piece changes a little, how much does the score of the emotion change?
The heatmap covers all 16 frames, not only one. We also checked it by hiding parts of the face ([result 6](results.md#6-the-heatmaps-show-places-the-model-uses)).

## Why do you test with 2 bit, if the final model has 3 and 4 bit?

2 bit is a stress test, like a crash test for a car. The damage is large, so we see clearly which block is weak.
In the final model block 1 has 4 bit. Block 1 alone at 4 bit changes the heatmap by only 0.06 and costs 0.6 points (fold 1, validation clips).

## Why a mix of 3 and 4 bit?

4 bit in every block costs little, 3 bit in every block costs a lot. So this is the range where it matters which blocks we protect.

## Why not remove the unimportant blocks?

That is another method, called pruning. The task is quantization, so every block stays and only gets fewer bits.

## Why 4 blocks, and not 7 or 8?

It is our own choice. The reasons are in [result 3](results.md#why-4-blocks).

## Is the model a CNN or a Transformer?

It is a video Transformer with 16 blocks. Only the first layer is a small convolution. It cuts the video into pieces.

## Words

**Table Q1. The words we use.**

| Word | Meaning |
| --- | --- |
| Quantization | Store the model's numbers with fewer bits |
| Uniform | Every block gets the same number of bits |
| Mixed precision | Some blocks get more bits than others |
| Block | One of the 16 repeated parts of the model |
| Heatmap (attribution, Grad CAM) | A picture of where the model looked |
| Heatmap change | 1 minus the correlation of two heatmaps. 0 means the same |
| Sensitivity (score drop) | How much the score drops when one block is shrunk |
| Fold | One of the 5 fixed ways to split the data into training and test clips |
| WAR | Share of all clips that are correct |
| UAR | Average share of correct clips over the 7 emotions |
