
# 📅 Week 7 — Comparative genomics/ genetics & population genomics​


# Comparative Genomics Tutorial

A hands-on tutorial for visualizing and comparing genomes, operons, gene content, and SNPs using command-line and Python/R tools.

## Contents

1. [Setup](#setup)
2. [Visualize one genome (GenoVi)](#1-visualize-one-genome-genovi)
3. [Align and visualize two genomes (pyGenomeViz)](#2-align-and-visualize-two-genomes-pygenomeviz)
4. [Visualize a single operon (gggenes)](#3-visualize-a-single-operon-gggenes)
5. [Align and visualize two operons (clinker)](#4-align-and-visualize-two-operons-clinker)
6. [Gene presence/absence from Panaroo output](#5-gene-presenceabsence-from-panaroo-output)
7. [SNP calling with Snippy](#6-snp-calling-with-snippy)
8. [Troubleshooting](#troubleshooting)

---

## Setup

The easiest way to install everything is with [Conda](https://docs.conda.io/) / [Mamba](https://mamba.readthedocs.io/).

```bash
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>

# Create one environment per tool group to avoid dependency conflicts
conda create -n genomics-viz -c conda-forge -c bioconda python=3.10 pip
conda activate genomics-viz
```

Suggested folder layout:

```
.
├── data/
│   ├── genome1.gbk
│   ├── genome2.gbk
│   ├── reference.gbk
│   ├── relative1.fasta
│   └── relative2.fasta
├── results/
└── README.md
```

> **Tip:** Tool options change between versions. If a command fails, run `<tool> --help` to check the current flags.

---

## 1. Visualize one genome (GenoVi)

[GenoVi](https://github.com/robotoD/GenoVi) draws a circular map of a genome from a GenBank file.

**Install**

```bash
pip install genovi
```

GenoVi depends on Circos and a few other tools. See the GenoVi README for the full dependency list.

**Run**

```bash
genovi -i data/genome1.gbk -s complete
```

* `-i`: input GenBank file
* `-s`: assembly status (`complete` or `draft`)

**Output:** a circular genome map (PNG/SVG) showing genes, GC content, and GC skew.

---

## 2. Align and visualize two genomes (pyGenomeViz)

[pyGenomeViz](https://github.com/moshi4/pyGenomeViz) aligns genomes and draws the links between similar regions.

**Install**

```bash
pip install pygenomeviz
```

**Option A: command line**

```bash
pgv-mummer --gbk_resources data/genome1.gbk data/genome2.gbk -o results/pgv_output
```

Other aligners are available (`pgv-mmseqs`, `pgv-blast`, `pgv-pmauve`). Choose based on how closely related the genomes are.

**Option B: Python**

```python
from pygenomeviz import GenomeViz
from pygenomeviz.parser import Genbank

gv = GenomeViz()
for path in ["data/genome1.gbk", "data/genome2.gbk"]:
    gbk = Genbank(path)
    track = gv.add_feature_track(gbk.name, gbk.get_seqid2size())
    for seqid, features in gbk.get_seqid2features("CDS").items():
        track.get_segment(seqid).add_features(features)

gv.savefig("results/two_genomes.png")
```

> The Python example draws both genomes but does not add alignment links. Use the command-line option (or see the pyGenomeViz docs) to include them.

---

## 3. Visualize a single operon (gggenes)

[gggenes](https://github.com/wilkox/gggenes) is an R package that draws gene arrows with ggplot2.

**Install (in R)**

```r
install.packages(c("ggplot2", "gggenes"))
```

**Run**

```r
library(ggplot2)
library(gggenes)

# Replace with your own operon coordinates
operon <- data.frame(
  molecule    = "my_operon",
  gene        = c("geneA", "geneB", "geneC", "geneD"),
  start       = c(1000, 2200, 3500, 4600),
  end         = c(2100, 3400, 4500, 5800),
  orientation = c(1, 1, 1, 1)
)

p <- ggplot(operon, aes(xmin = start, xmax = end, y = molecule,
                        fill = gene, forward = orientation)) +
  geom_gene_arrow() +
  geom_gene_label(aes(label = gene)) +
  theme_genes()

ggsave("results/operon.png", p, width = 8, height = 2)
```

* `forward = 1` draws the arrow left to right, `forward = 0` right to left.

---

## 4. Align and visualize two operons (clinker)

[clinker](https://github.com/gamcil/clinker) aligns gene clusters and produces an interactive HTML figure.

**Install**

```bash
pip install clinker
```

**Run**

```bash
clinker data/operon1.gbk data/operon2.gbk -p results/clinker_plot.html
```

* `-p`: save an interactive HTML plot
* Open the HTML file in a browser to explore gene links and identity scores.

---

## 5. Gene presence/absence from Panaroo output

[Panaroo](https://github.com/gtonkinhill/panaroo) builds a pangenome from annotated assemblies (GFF files).

**Install and run**

```bash
conda install -c bioconda panaroo

panaroo -i data/gffs/*.gff -o results/panaroo --clean-mode strict
```

**Key output files**

| File | Description |
|------|-------------|
| `gene_presence_absence.csv` | Gene presence/absence table with annotations |
| `gene_presence_absence.Rtab` | Binary matrix (1 = present, 0 = absent) |
| `summary_statistics.txt` | Core, soft-core, shell, and cloud gene counts |

**Visualize the presence/absence matrix (Python)**

```python
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

df = pd.read_csv("results/panaroo/gene_presence_absence.Rtab", sep="\t", index_col=0)

# Keep only variable genes (present in some genomes but not all)
variable = df[(df.sum(axis=1) > 0) & (df.sum(axis=1) < df.shape[1])]

sns.clustermap(variable, cmap="Blues", cbar=False, yticklabels=False, figsize=(8, 10))
plt.savefig("results/presence_absence_heatmap.png", dpi=300)
```

---

## 6. SNP calling with Snippy

[Snippy](https://github.com/tseemann/snippy) maps sequences to a reference with BWA-MEM, calls variants, and annotates their effects with snpEff.

**Install**

```bash
conda install -c bioconda snippy
```

**Inputs**

* Reference: GenBank file (so variants can be annotated)
* Query genome: assembled contigs (FASTA) or raw reads (FASTQ)

**Run on assembled genomes (FASTA vs. reference)**

```bash
for sample in relative1 relative2; do
  snippy --outdir results/snippy_${sample} \
         --ref data/reference.gbk \
         --ctgs data/${sample}.fasta
done
```

**Run on raw reads instead**

```bash
snippy --outdir results/snippy_sample \
       --ref data/reference.gbk \
       --R1 reads_R1.fastq.gz --R2 reads_R2.fastq.gz
```

**Combine results into a core SNP alignment**

```bash
snippy-core --ref results/snippy_relative1/ref.fa \
            --prefix results/core \
            results/snippy_relative1 results/snippy_relative2
```

**Key output files**

| File | Description |
|------|-------------|
| `snps.vcf` | Variants in VCF format |
| `snps.tab` | Human-readable variant table with annotations |
| `snps.html` | Browsable report |
| `core.aln` | Core SNP alignment (from `snippy-core`) |

> In human genetics this process is usually called *variant calling*. For bacterial genomes, the same idea is applied to haploid genomes against a close reference.

---

## Troubleshooting

* **Command not found:** make sure the right Conda environment is active (`conda activate <env>`).
* **GenBank parsing errors:** confirm your `.gbk` file contains `CDS` features and a valid `LOCUS` line.
* **Dependency conflicts:** install each tool in its own Conda environment.
* **Few or no SNPs found:** check that the reference and query genomes are closely related.

## References

* GenoVi: https://github.com/robotoD/GenoVi
* pyGenomeViz: https://github.com/moshi4/pyGenomeViz
* gggenes: https://github.com/wilkox/gggenes
* clinker: https://github.com/gamcil/clinker
* Panaroo: https://github.com/gtonkinhill/panaroo
* Snippy: https://github.com/tseemann/snippy
