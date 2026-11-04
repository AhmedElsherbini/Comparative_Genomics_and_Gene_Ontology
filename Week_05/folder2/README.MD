

# 📅 Week 5 —  ​Phylogenetics and phylogenomics analysis​
* [Mega7](https://megasoftware.net/)


## 2. Bacterial genomes: 16S rRNA phylogenetic analysis

**Objective:** Compare bacterial genomes using their 16S rRNA gene sequences.

### Workflow

`Bacterial genomes → 16S extraction → MAFFT → trimAl → IQ-TREE 3`

### Step 1. Extract 16S rRNA sequences

Extract the 16S rRNA sequences from bacterial genome assemblies.

Possible tools:
- Barrnap
- RNAmmer

Example using Barrnap:

```bash
barrnap genome.fasta > genome_16S.gff
```

Extract the corresponding 16S sequences from the genome using the GFF coordinates.

Repeat for all bacterial genomes and combine the extracted sequences into one FASTA file.

**Output:** `bacterial_16S.fasta`

### Step 2. Align sequences using MAFFT

```bash
mafft --auto bacterial_16S.fasta > bacterial_16S_aligned.fasta
```

### Step 3. Trim the alignment using trimAl

```bash
trimal -in bacterial_16S_aligned.fasta \
       -out bacterial_16S_trimmed.fasta \
       -automated1
```

### Step 4. Construct a phylogenetic tree using IQ-TREE 3

```bash
iqtree3 -s bacterial_16S_trimmed.fasta \
        -m MFP \
        -B 1000 \
        -alrt 1000 \
        -T AUTO
```

**Output:** Bacterial 16S phylogenetic tree.

---


**The main objective:** Understand how sequence alignment, trimming, evolutionary models, and tree-building algorithms influence phylogenetic relationships.
