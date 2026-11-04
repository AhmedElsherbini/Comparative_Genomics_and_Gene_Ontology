
# P3. Phylogenetic Analysis of Genomes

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
