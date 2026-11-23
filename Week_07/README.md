
# 📅 Week 7 — Comparative genomics/ genetics & population genomics​


# Comparative Genomics Tutorial

A hands-on tutorial for visualizing and comparing genomes, operons, gene content, and SNPs using command-line and Python/R tools.

## Contents


1. [Visualize one genome (GenoVi)](#1-visualize-one-genome-genovi)
2. [Align and visualize two genomes (pyGenomeViz)](#2-align-and-visualize-two-genomes-pygenomeviz)
3. [Visualize a single operon (gggenes)](#3-visualize-a-single-operon-gggenes)
4. [Align and visualize two operons (clinker)](#4-align-and-visualize-two-operons-clinker)
5. [Gene presence/absence from Panaroo output](#5-gene-presenceabsence-from-panaroo-output)
6. [SNP calling with Snippy](#6-snp-calling-with-snippy)
7. [Troubleshooting](#troubleshooting)

---


## 1. Visualize one genome (GenoVi)

[GenoVi](https://github.com/robotoD/GenoVi) draws a circular map of a genome from a GenBank file.

**Install**

```bash
conda create genovi
python m pip install genovi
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
conda create pygenomeviz
python m pip install pygenomeviz
```

**Option A: command line**

```bash
pgv-mummer --gbk_resources data/genome1.gbk data/genome2.gbk -o results/pgv_output
```

Other aligners are available (`pgv-mmseqs`, `pgv-blast`, `pgv-pmauve`). Choose based on how closely related the genomes are.

**Option B: gui**
just run
```python
pgv-gui
```

> The Python example draws both genomes but does not add alignment links. Use the command-line option (or see the pyGenomeViz docs) to include them.

---

## 3. Visualize a single operon (gggenes)

use the script above and see the magick

conda crate geneviewer
python -m pip install geneviewer

```
geneviewer_gbk.py -i nice_operon.gbk


## 4. Align and visualize two operons (clinker)

[clinker](https://github.com/gamcil/clinker) aligns gene clusters and produces an interactive HTML figure.

**Install**

```bash
conda crate -m clinker
pythnon -m pip install clinker
```

**Run**

```bash
clinker data/operon1.gbk data/operon2.gbk -p results/clinker_plot.html
```

* `-p`: save an interactive HTML plot
* Open the HTML file in a browser to explore gene links and identity scores.

needs alot of habindg
---

## 5. Gene presence/absence from Panaroo output

[Panaroo](https://github.com/gtonkinhill/panaroo) builds a pangenome from annotated assemblies (GFF files).

**Install and run**

```bash
conda install -c bioconda panaroo

 python find_species_unique_genes.py gene_presence_absence.csv \
    --group-a-prefix Species_a \
    --group-b-prefix Species_b
```
wlays make sure that specie a and b have two differe prefix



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
