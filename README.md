# The Genome Is a Decoder Prompt, Not a Checkpoint: An Information-Theoretic Comparison of Biological and Neural Network "Seeds" of Intelligence

**Jian Hong (Gerald) Oo**, AI Engineer, Ascend AI FAE from Huawei International (oojianhongg@gmail.com)

Preprint PDF: [paper/paper.pdf](paper/paper.pdf) (GitHub release v1.0: https://github.com/jian-hong/genome-decoder-prompt/releases/tag/v1.0)

![First page of the preprint](figures/social/paper_page1.png)

## Abstract

It is tempting to describe a sperm cell, or the genome it carries, as "compressed intelligence": a tiny file that expands into a thinking brain, much as a small checkpoint expands into a capable neural network. We argue that this picture is wrong in a precise, measurable way. Using only published inputs and two small measurements of our own, we build an information budget for the human genome, the adult brain and current large language model (LLM) checkpoints. The haploid human genome holds at most 6.11 x 10^9 bits (764 MB) at two bits per base, and only about 63 MB of it (8.2%) is under detectable selection. Listing the neocortex's wiring and synaptic strengths explicitly would take about 6.2 x 10^15 bits (about 770 TB), roughly 10^6 times the raw genome and 1.2 x 10^7 times its constrained part. A 16-bit Llama 3.1 405B checkpoint is about 1,060 raw genomes. Our own measurements show that human DNA (chromosome 21) shrinks only to 85% of its two-bit size under a general-purpose compressor, and the 16-bit weights of a trained 70M-parameter network shrink to 86%, close to Gaussian noise (89%): neither seed is a redundant archive. The gap between seed and result is closed by things the seed does not contain: the egg's maternal machinery, which runs the embryo until the four- to eight-cell stage; development, which executes wiring rules; and decades of learning from an environment. We therefore propose that the genome is best modelled as a decoder prompt, a short program run by a pre-existing decoder in a rich environment, not as a checkpoint. We also work through energy (a 20 W brain against 700 W per GPU; training Llama 3.1 405B used about 6,000 times the energy a brain uses in 20 years), discuss why neither biology nor culture-free scaling is "unlimited", and list cheap, falsifiable experiments that follow from the framing.

## Conceptual figure

![The genome is a decoder prompt, not a checkpoint: seed, bootloader, decoder, environment, result, limits, for biology and AI](figures/social/architecture_diagram.png)

## Key findings

| Quantity | Value | Basis |
|---|---|---|
| Haploid human genome at 2 bits per base | 6.11 x 10^9 bits (764 MB) | 3.055 Gbp T2T-CHM13 (Nurk et al., 2022) |
| Part of the genome under selection | 8.2%, about 63 MB | Rands et al. (2014) |
| Explicit neocortex wiring plus synapse strengths | about 6.15 x 10^15 bits (about 770 TB) | 0.15 x 10^15 synapses (Pakkenberg, 2003), 86.1 billion neurons (Azevedo et al., 2009), 4.7 bits per synapse (Bartol et al., 2015) |
| Gap, brain description over raw genome | about 1.0 x 10^6 (1.2 x 10^7 over the constrained part) | computed in this work |
| One raw genome in 16-bit model parameters | about 382 million parameters | computed in this work |
| Llama 3.1 405B checkpoint, 16-bit | about 1,061 genomes | Dubey et al. (2024) / Llama 3 paper |
| Human chr21, xz compression (measured) | 1.70 bits per base, 85% of 2-bit | this work |
| Pythia-70M 16-bit weights, xz (measured) | 86.4% of raw; matched Gaussian noise 89.2% | this work |
| Brain power vs one H100 GPU | 20 W vs 700 W, 35x | Balasubramanian (2021); Llama 3.1 model card |
| Llama 3.1 405B training energy vs 20 brain-years | 21.6 GWh vs 3.51 MWh, about 6,157x | Llama 3.1 model card; computed in this work |

## Contents

- `paper/` the paper (NeurIPS 2026 style, preprint mode, 11 pages): `paper.pdf`, `paper.tex`, `refs.bib`, `table_*.tex`, `arxiv_source.tar.gz`
- `figures/` information ladder (fig2) and measured compressibility (fig3), vector PDF and PNG; `figures/architecture.yaml` is the diagram spec
- `figures/social/` conceptual diagram, first-page image and table images
- `code/exp1_dna_compressibility.py` downloads hg38 chr21 from UCSC and measures lossless compression and held-out Markov cross-entropy
- `code/exp2_weight_compressibility.py` downloads Pythia-70M weights from Hugging Face and measures their compressibility against a noise control
- `code/analyze.py` computes every number in the paper from cited constants and the two measurements, and writes the tables and figures
- `results/` `exp1_dna.json`, `exp2_weights.json`, `summary.json` and `tables/*.csv`
- `data/doi_meta.json` Crossref and PubMed metadata used to check the references

## Reproduce

    python3 -m venv .venv && .venv/bin/pip install numpy matplotlib
    .venv/bin/python code/exp1_dna_compressibility.py   # downloads chr21 (about 15 MB), deletes it afterwards
    .venv/bin/python code/exp2_weight_compressibility.py  # downloads Pythia-70M (about 166 MB), deletes it afterwards
    .venv/bin/python code/analyze.py

To rebuild the PDF: `cd paper && pdflatex paper && bibtex paper && pdflatex paper && pdflatex paper`.
No API keys are needed and none are included in this repository. Raw downloads are not committed.

## Citation

    @misc{oo2026genome,
      title  = {The Genome Is a Decoder Prompt, Not a Checkpoint: An Information-Theoretic Comparison of Biological and Neural Network "Seeds" of Intelligence},
      author = {Oo, Jian Hong (Gerald)},
      year   = {2026},
      url    = {https://github.com/jian-hong/genome-decoder-prompt},
      note   = {Preprint}
    }

## Licence

Code: MIT (see LICENSE). Paper and figures: CC BY 4.0.
