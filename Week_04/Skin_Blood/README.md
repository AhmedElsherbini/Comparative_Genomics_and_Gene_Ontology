# Tutorial: Genome Comparison Using ANIclustermap and Species Identification Using KmerFinder

## 1. Install ANIclustermap

Install ANIclustermap using Conda:

```bash
conda create -n aniclustermap -c conda-forge -c bioconda aniclustermap -y
conda activate aniclustermap
```

## 2. Prepare the genome FASTA files

Place all genome FASTA files in one directory.

Example:

```text
project/
├── genomes/
│   ├── isolate1.fasta
│   ├── isolate2.fasta
│   ├── reference_skin.fasta
│   └── reference_blood.fasta
```

## 3. Run all-against-all ANI analysis

Compare all genomes using ANIclustermap:

```bash
ANIclustermap -i genomes/ -o ANI_results/
```

This performs pairwise Average Nucleotide Identity (ANI) comparisons, hierarchical clustering, and visualization of genome similarities.

**Interpretation:**
- ANI ≥95–96% generally supports assignment to the same bacterial species.
- ANI below 95% generally suggests different species.

These thresholds are guidelines for bacterial and archaeal genomes.

## 4. Identify the two reference genomes using KmerFinder

Open the official DTU KmerFinder website:

https://cge.food.dtu.dk/services/KmerFinder/

For each reference genome:

1. Upload `reference` FASTA 1 and 2.


