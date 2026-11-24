# 📅 Week 7 — Comparative Genomics 
# Comparative Genomics Tutorial

A hands-on tutorial for visualizing and comparing genomes, operons, gene content, and SNPs using command-line tools and Python/R.

## Contents

1. [Visualize one genome (GenoVi)](#1-visualize-one-genome-genovi)
2. [Align and visualize two genomes (pyGenomeViz)](#2-align-and-visualize-two-genomes-pygenomeviz)
3. [Visualize a single operon (GeneViewer)](#3-visualize-a-single-operon-geneviewer)
4. [Align and visualize two operons (clinker)](#4-align-and-visualize-two-operons-clinker)
5. [Gene presence/absence analysis using Panaroo output](#5-gene-presenceabsence-analysis-from-panaroo-output)
6. [SNP calling with Snippy](#6-snp-calling-with-snippy)
7. [Troubleshooting](#troubleshooting)

---
## Input files

| Analysis | Input files |
|---|---|
| Visualize one genome | `Genovi_genome.gbk` |
| Align two genomes | `YP_*(02/16).gbk` (two files) |
| Visualize one operon | `nice_operon.gbk` |
| Operon/ BGC comparison | `BGC_1.gbk`, `BGC_2.gbk`, `BGC_3.gbk` |
| Gene presence/absence | one `.gbk` or `.gff` per genome |
| SNP analysis | `1.fna`, `2.fna` (assembled genomes), `Ref.gbk` (reference) |


## 1. Visualize one genome (GenoVi)

[GenoVi](https://github.com/robotoD/GenoVi) generates circular genome maps from GenBank files.

### Install

```bash
conda create -n genovi python
conda activate genovi
python -m pip install GenoVi
```

GenoVi depends on Circos and several other tools. See the GenoVi README for the complete list of dependencies and installation instructions.

### Run

```bash
genovi -i data/genome1.gbk -s complete
```

- `-i`: Input GenBank file.
- `-s`: Assembly status (`complete` or `draft`).

**Output:** A circular genome map (PNG/SVG) showing genomic features, GC content, and GC skew.

---

## 2. Align and visualize two genomes (pyGenomeViz)

[pyGenomeViz](https://github.com/moshi4/pyGenomeViz) visualizes genomic comparisons by displaying genome tracks and connecting homologous regions between genomes.

### Install

```bash
conda create -n pygenomeviz python
conda activate pygenomeviz
python -m pip install pyGenomeViz
```

### Option A: Command line

```bash
pgv-mummer --gbk_resources data/genome1.gbk data/genome2.gbk -o results/pgv_output
```

Other aligners are available, such as `pgv-mmseqs`, `pgv-blast`, and `pgv-pmauve`. Choose an aligner based on the similarity and characteristics of the genomes being compared.

### Option B: GUI

Launch the graphical user interface:

```bash
pgv-gui
```

> The Python GUI allows you to draw and visualize the genomes, but it does not automatically generate alignment links between them. Use the command-line workflow (or refer to the pyGenomeViz documentation) to include links between homologous regions.

---

## 3. Visualize a single operon (GeneViewer)

Use the GeneViewer Python script provided above to visualize an individual operon or genomic region. See the example figure for the expected output.

### Install

```bash
conda create -n geneviewer python
conda activate geneviewer
python -m pip install geneviewer
```

### Run

```bash
python geneviewer_gbk.py -i nice_operon.gbk
```

---

## 4. Align and visualize two operons (clinker)

[clinker](https://github.com/gamcil/clinker) compares gene clusters and generates interactive visualizations showing gene similarities and organization.

### Install

```bash
conda create -n clinker python
conda activate clinker
python -m pip install clinker
```

### Run

```bash
clinker data/operon1.gbk data/operon2.gbk -p results/clinker_plot.html
```

- `-p`: Specify the output file for the interactive plot.
- Open the resulting HTML file in a browser to explore gene links, sequence similarities, and identity scores.

> **Note:** This analysis requires a considerable amount of computing time, depending on the number and size of the genomic regions being compared.

---

## 5. Gene presence/absence analysis from Panaroo output

[Panaroo](https://github.com/gtonkinhill/panaroo) builds a pangenome from annotated genome assemblies using GFF files.

### Install

```bash
conda install -c bioconda panaroo
```

### Analyze gene presence/absence

Once Panaroo has been run, you can use the `gene_presence_absence.csv` output file to identify genes that are unique to or enriched in specific groups.

For example:

```bash
python find_species_unique_genes.py gene_presence_absence.csv \
    --group-a-prefix Species_a \
    --group-b-prefix Species_b
```

> **Important:** Make sure that the genome identifiers belonging to Species A and Species B have distinct prefixes so that the script can correctly distinguish between the two groups.

---

## 6. SNP calling with Snippy

[Snippy](https://github.com/tseemann/snippy) identifies variants by mapping sequencing reads or assembled contigs against a reference genome. It uses BWA for mapping and SnpEff for annotating variant effects.

### Install

```bash
conda install -c bioconda snippy
```

### Inputs

- **Reference genome:** GenBank file (recommended when annotation information is available).
- **Query genome:** Assembled contigs (FASTA) or raw sequencing reads (FASTQ).

### Run on assembled genomes (FASTA vs. reference)

```bash
for sample in relative1 relative2; do
    snippy --outdir results/snippy_${sample} \
        --ref data/reference.gbk \
        --ctgs data/${sample}.fasta
done
```

### Run on raw reads instead

```bash
snippy --outdir results/snippy_sample \
    --ref data/reference.gbk \
    --R1 reads_R1.fastq.gz \
    --R2 reads_R2.fastq.gz
```

### Combine results into a core SNP alignment

```bash
snippy-core --ref results/snippy_relative1/ref.fa \
    --prefix results/core \
    results/snippy_relative1 \
    results/snippy_relative2
```

### Key output files

| File | Description |
|---|---|
| `snps.vcf` | Variants in VCF format |
| `snps.tab` | Human-readable variant table with annotations |
| `snps.html` | Interactive/browsable report |
| `core.aln` | Core SNP alignment generated by `snippy-core` |

> In human genetics, this process is generally referred to as **variant calling**. In bacterial genomics, the same approach is commonly used to identify SNPs and other variants in haploid genomes by comparing them against a closely related reference genome.

---

## Troubleshooting

- **Command not found:** Make sure the correct Conda environment is activated (`conda activate <environment>`).
- **GenBank parsing errors:** Confirm that your `.gbk` file contains CDS features and a valid `LOCUS` line.
- **Dependency conflicts:** Install each tool in its own Conda environment to avoid conflicts.
- **Few or no SNPs detected:** Check the similarity between the reference and query genomes, as well as the quality and completeness of the assemblies.

---

## References

- GenoVi: https://github.com/robotoD/GenoVi
- pyGenomeViz: https://github.com/moshi4/pyGenomeViz
- GeneViewer: Custom Python script provided in this repository.
- clinker: https://github.com/gamcil/clinker
- Panaroo: https://github.com/gtonkinhill/panaroo
- Snippy: https://github.com/tseemann/snippy
