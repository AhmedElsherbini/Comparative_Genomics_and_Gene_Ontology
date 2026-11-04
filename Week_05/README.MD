# 📅 Week 5 —  Phylogenetic Analysis Tutorial


A practical guide to multiple sequence alignment, phylogenetic tree construction, and visualization using different bioinformatics tools.

## Overview

This tutorial is divided into three parts:

| Part | Topic | Main tools |
|---|---|---|
| P1 | Gene and protein sequence alignment | Jalview, MEGA |
| P2 | Phylogenetic analysis of viral and bacterial genomes | MAFFT, trimAl, IQ-TREE 3, PhyloPhlAn 3 |
| P3 | Phylogenetic tree visualization | iTOL |

---

# P1. Gene and Protein Sequence Alignment

## 1. Alignment and phylogenetic analysis using Jalview

**Objective:** Align gene sequences and protein sequences and construct Neighbor-Joining (NJ) trees.

### Steps

1. Open Jalview.
2. Import your gene sequences in FASTA format.
3. Perform multiple sequence alignment.
4. Repeat the process with your protein sequences.
5. Calculate a Neighbor-Joining (NJ) tree for each alignment.
6. Inspect and compare the resulting trees.

**Input files:**
- `genes.fasta`
- `proteins.fasta`

**Expected outputs:**
- Aligned gene sequences.
- Aligned protein sequences.
- Gene NJ tree.
- Protein NJ tree.

## 2. Compare alignment algorithms using MEGA

**Objective:** Understand how different alignment algorithms affect sequence alignment and phylogenetic reconstruction.

### Steps

1. Open MEGA.
2. Import five gene sequences.
3. Perform multiple sequence alignment using different available algorithms.
4. Repeat the analysis with five protein sequences.
5. Compare the resulting alignments.
6. Construct Neighbor-Joining trees and compare their topologies.

**Things to investigate:**
- Differences in alignment positions.
- Conserved and variable regions.
- Gaps and sequence similarity.
- Differences in the resulting phylogenetic trees.

**Expected outputs:**
- Different gene alignments.
- Different protein alignments.
- NJ trees for comparison.

---

# P2. Phylogenetic Analysis of Genomes

## 1. Viral genomes

**Objective:** Construct a phylogenetic tree using complete viral genome sequences.

### Workflow

`FASTA genomes → MAFFT → trimAl → IQ-TREE 3 → Phylogenetic tree`

### Step 1. Multiple sequence alignment using MAFFT

Install MAFFT:

```bash
conda install -c bioconda mafft
```

Run the alignment:

```bash
mafft --auto viral_genomes.fasta > viral_aligned.fasta
```

**Output:** `viral_aligned.fasta`

### Step 2. Trim the alignment using trimAl

Install trimAl:

```bash
conda install -c bioconda trimal
```

Run:

```bash
trimal -in viral_aligned.fasta \
       -out viral_aligned_trimmed.fasta \
       -automated1
```

**Output:** `viral_aligned_trimmed.fasta`

### Step 3. Construct a phylogenetic tree using IQ-TREE 3

Install IQ-TREE 3:

```bash
conda install -c bioconda iqtree
```

Run:

```bash
iqtree3 -s viral_aligned_trimmed.fasta \
        -m MFP \
        -B 1000 \
        -alrt 1000 \
        -T AUTO
```

**Output:** A phylogenetic tree in Newick format, together with model selection and branch-support results.

---

