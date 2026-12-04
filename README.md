# Doc-CoB: Enhancing Document Understanding with Visual Chain-of-Boxes Reasoning

<p align="center">
  <a href="https://github.com/Doc-CoB/Doc-CoB">
    <img src="https://img.shields.io/badge/GitHub-Code-black?logo=github"></a>
<a href="https://arxiv.org/abs/2505.18603"><img src="https://img.shields.io/badge/arXiv-2505.18603-b31b1b?logo=arxiv&logoColor=white"></a>
  <a href="https://huggingface.co/datasets/Doc-CoB/Doc-CoB"><img src="https://img.shields.io/badge/🤗%20Hugging%20Face-Dataset-yellow"></a>
</p>

Codes and Data for Paper:
**Doc-CoB: Enhancing Document Understanding with Visual Chain-of-Boxes Reasoning**

## Introduction
Document understanding aims to perform question answering and information extraction over document images, where the visual content is highly information-dense and most queries rely on only a few relevant layout regions. However, existing methods either adopt a one-pass strategy that implicitly assumes all layouts are equally important, or focus excessively on small regions at the cost of losing critical layout information. To address these limitations, we introduce Doc-CoB (Chain-of-Boxes), a simple-yet-effective framework that integrates coarse-to-fine layout-aware visual reasoning into multimodal large language models. Instead of directly zooming into small regions, Doc-CoB progressively focuses on query-relevant layouts while preserving global document information. Specifically, it first selects key layout boxes and then focuses on them for further understanding with visual prompting. To support this paradigm, we introduce two reasoning tasks for box recognition and box reasoning, with an automatic pipeline that constructs 249k training samples with intermediate visual supervision. Experiments on seven benchmarks with four popular models show that Doc-CoB significantly improves performance, demonstrating its effectiveness and wide applicability.
<p align="center">
  <img src="./framework.jpg" width="100%">
</p>

## Dataset
The Doc-CoB training dataset is built upon several widely used document understanding datasets: [DocVQA](https://site.docvqa.org/datasets/docvqa), [DUDE](https://huggingface.co/datasets/jordyvl/DUDE_loader), [DeepForm](https://forge.coreweave.com/wandb/stacey/deepform_v1/reports/DeepForm-Understand-Structured-Documents-at-Scale--VmlldzoyODQ3Njg), [FUNSD](https://guillaumejaume.github.io/FUNSD/), [SROIE](https://rrc.cvc.uab.es/?ch=13), [VRDU-Ad-Buy](https://github.com/google-research-datasets/vrdu), [VRDU-Registration-Form](https://github.com/google-research-datasets/vrdu).

The Doc-CoB training dataset covers the following tasks:

| Task | Annotation File (Github) |Image Files (Hugging Face) | # Samples |
| :--- |---:|---:|---:|
| Box Recognition | `annotations/box_recognition.json` |`s1-images-*.parquet` |88,634|
| Box Reasoning | `annotations/box_reasoning.json` |`s1-images-*.parquet` | 203,620|
| Doc-CoB (S1: Key Box Selection) | `annotations/doc_cob_s1.json` | `s1-images-*.parquet` |61,528|
| Doc-CoB (S2: Focused Answering) | `annotations/doc_cob_s2.json` | `s2-images-*.parquet` |58,629|

The dataset is released in two parts:

- **Annotations:** The JSON annotation files are available in the [annotations](./annotations) directory of this repository.
- **Images:** The corresponding images with intermediate visual supervision are available on [Hugging Face](https://huggingface.co/datasets/Doc-CoB/Doc-CoB/tree/main).

Please download the image files from Hugging Face and use them together with the corresponding JSON annotations in this repository.

## Code

Doc-CoB uses two model calls. In **S1 (Key Box Selection)**, the model receives a question and a document page with numbered candidate boxes. In **S2 (Focused Answering)**, the model receives the question and the full page with the selected regions highlighted, then generates a short answer.

#### Prepare model inputs for training

Run the following commands:

```bash
python -m pip install -r requirements.txt
mkdir -p outputs

python prepare_s1.py annotations/doc_cob_s1.json outputs/s1_inputs.jsonl
python prepare_s2.py annotations/doc_cob_s2.json outputs/s2_inputs.jsonl
```

#### Generate S2 inputs from your own S1 predictions

To use the boxes selected by your model, start with a `documents.jsonl` file containing one record per page and question. Each record needs four fields:

| Field | Description |
| --- | --- |
| `messages` | A user message containing the original question. |
| `images` | A list containing the path to the original page image. |
| `s1_image` | Path to the same page with numbered candidate boxes. |
| `new_total_boxes` | Candidate rectangles in original page pixels, in `[left, top, right, bottom]` order. The first rectangle corresponds to `<id>1</id>`. |

Prepare the S1 inputs:

```bash
mkdir -p outputs
python prepare_s1.py documents.jsonl outputs/s1_inputs.jsonl
```

Run your model on each record. Append its reply to `messages`, for example `{"role": "assistant", "content": "<id>2</id>"}`, and save the records to `outputs/s1_predictions.jsonl`. Then run:

```bash
python parse_s1.py documents.jsonl outputs/s1_predictions.jsonl outputs/selected.jsonl
python prepare_s2.py outputs/selected.jsonl outputs/s2_inputs.jsonl
```

`parse_s1.py` matches each prediction to its numbered page and question. `prepare_s2.py` draws the selected boxes on the original page and saves the highlighted images in `outputs/images/`. Pass the resulting `messages` and `images` from `outputs/s2_inputs.jsonl` to your model for the final answer.

## Citation
If you are interested in our paper, please cite:

```bibtex
@misc{mo2026doccob,
      title={Doc-CoB: Enhancing Document Understanding with Visual Chain-of-Boxes Reasoning}, 
      author={Ye Mo and Kai Ye and Xianwei Mao and Zirui Shao and Gang Huang and Bo Zhang and Hangdi Xing and Kehan Chen and Huan Zhou and Zixu Yan and Jiajun Bu and Sheng Zhou},
      year={2026},
      eprint={2505.18603},
      archivePrefix={arXiv},
      url={https://arxiv.org/abs/2505.18603}, 
}
```
