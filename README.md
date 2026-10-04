# Comparative Genomics and Gene Ontology

---

## 📅 Week 1 — Computational Setup

### 1. Install Genome Analysis Software

Install one of the following graphical genome analysis platforms:
* [CLC Gx]( https://resources.qiagenbioinformatics.com/manuals/clcgenomicsworkbench/900/index.php?manual=Download_installation.html) 
* [UGENE](https://ugene.net/) *(optional)*
* [Jalview](https://www.jalview.org/)
* [Mega7](https://megasoftware.net/)
---

### 2. Setting Up a Command-Line Environment

Learn the basics of working in a Linux/Unix command-line environment.

Topics:

* Navigating directories
* Creating and removing files/directories
* Copying and moving files
* Using wildcards
* Searching files
* Running shell scripts
* Loops (very importnat)

Example:

```bash
pwd
ls
cd
mkdir
cp
mv
rm
grep
find
for file in *.fastq.gz; do echo "$file"; done
```
---

### 3. Setting Up Conda Environments

Install and configure **Conda/Mamba** for managing bioinformatics software.

Example:

```bash
conda create -n genomics python=3.11
conda activate genomics
```

You can also use:

```bash
mamba create -n genomics
mamba activate genomics
```

---

### 4. Cloning GitHub Repositories

Clone bioinformatics tools and course repositories from GitHub.

```bash
git clone https://github.com/USERNAME/REPOSITORY.git
cd REPOSITORY
```

---

# 📅 Week 2 — Sequencing Data and Genome Assembly

## 1. Downloading Sequencing Data from NCBI SRA

We will work with several types of sequencing data:

* Illumina short reads
* Oxford Nanopore (ONT) long reads
* PacBio long reads
* Hybrid Illumina + ONT data

The main tools used are:

* `prefetch`
* `fasterq-dump`
* `gzip`

---

## 2. Illumina Short-Read Data

### Dataset 1

[SRA: SRR39812001](https://www.ncbi.nlm.nih.gov/sra/SRR39812001)

Download:

```bash
prefetch SRR39812001
```

Convert SRA to FASTQ:

```bash
fasterq-dump SRR39812001 --split-files
```

---

### Dataset 2

[SRA: SRR38960623](https://www.ncbi.nlm.nih.gov/sra/?term=SRR38960623)

```bash
prefetch SRR38960623
fasterq-dump SRR38960623 --split-files
```

---

### Dataset 3

[SRA: ERR486835](https://www.ncbi.nlm.nih.gov/sra/?term=ERR486835)

```bash
prefetch ERR486835
fasterq-dump ERR486835 --split-files
```

---

### Dataset 4

[SRA: SRR13178806](https://www.ncbi.nlm.nih.gov/sra/?term=SRR13178806)

```bash
prefetch SRR13178806
fasterq-dump SRR13178806 --split-files
```

---

### Dataset 5

[SRA: SRR11665926](https://www.ncbi.nlm.nih.gov/sra/?term=SRR11665926)

```bash
prefetch SRR11665926
fasterq-dump SRR11665926 --split-files
```

---

# 3. Oxford Nanopore (ONT) Long Reads

### Dataset

[SRA: SRR39186284](https://www.ncbi.nlm.nih.gov/sra/?term=SRR39186284)

Download:

```bash
prefetch SRR39186284
```

Convert to FASTQ:

```bash
fasterq-dump SRR39186284 --split-files
```

---

# 4. Hybrid Sequencing Data

Hybrid assembly combines:

* **Illumina short reads** → high base accuracy
* **ONT long reads** → long-range genomic information

This combination can improve genome assembly quality and resolve repetitive regions.

---

## ONT Dataset

SRA/BioProject:

[NCBI SRA](https://www.ncbi.nlm.nih.gov/sra?linkname=bioproject_sra_all&from_uid=632589)

```bash
prefetch SRR12187018
fasterq-dump SRR12187018 --split-files
```

---

## Illumina Dataset

```bash
prefetch SRR12187017
fasterq-dump SRR12187017 --split-files
```

These two datasets will be used together for **hybrid genome assembly**.

---

# 5. PacBio Long Reads

### Dataset

[SRA: SRR8416222](https://www.ncbi.nlm.nih.gov/sra/?term=SRR8416222)

```bash
prefetch SRR8416222
fasterq-dump SRR8416222 --split-files
```

> **Note:** Verify the sequencing technology associated with the SRA run before using it as a PacBio example.

---

# 6. Compress FASTQ Files

If the FASTQ files are not compressed:

```bash
gzip *.fastq
```

This will produce:

```text
*.fastq.gz
```

Compressed FASTQ files are commonly used by genome assembly and quality-control tools.

---

# 7. Illumina Read Processing

After downloading the Illumina data, prepare the FASTQ files for assembly.

Example:

```bash
bash fastq.sh
```

The expected paired-end structure is:

```text
sample_R1_001.fastq.gz
sample_R2_001.fastq.gz
```

where:

* `R1` = forward reads
* `R2` = reverse reads

---

# 8. Illumina Genome Assembly with Shovill

[Shovill](https://github.com/tseemann/shovill) can be used to assemble bacterial genomes from Illumina reads.

For multiple samples:

```bash
for file in *_R1_001.fastq.gz; do
    f=$(basename "$file" _R1_001.fastq.gz)
    shovill \
        --cpus 16 \
        --ram 32 \
        --trim \
        --outdir "$f" \
        --R1 "$f"_R1_001.fastq.gz \
        --R2 "$f"_R2_001.fastq.gz
done
```

### Parameters

| Parameter   | Description                |
| ----------- | -------------------------- |
| `--cpus 16` | Use 16 CPU threads         |
| `--ram 32`  | Allocate 32 GB RAM         |
| `--trim`    | Trim reads before assembly |
| `--outdir`  | Output directory           |
| `--R1`      | Forward reads              |
| `--R2`      | Reverse reads              |

The output will be organized into one directory per sample.

Example:

```text
sample1/
├── contigs.fa
├── contigs.gfa
├── spades.log
└── ...
```

The main assembly file is:

```text
contigs.fa
```

---

# 9. Long-Read Genome Assembly with Autocycler

For long-read assembly, we will use **Autocycler**.

Documentation:

[Autocycler — Very Quick Start](https://github.com/rrwick/Autocycler/wiki/Very-quick-start)

Example:

```bash
autocycler_full.sh reads.fastq.gz 16 4
```

Here:

```text
reads.fastq.gz   → input long reads
16               → number of CPU threads
4                → number of assemblies
```

Autocycler generates multiple assemblies and performs assembly reconciliation to produce a higher-quality final assembly.


# 📅 Week 3 — Microbial Genome Annotation & QC and Visualization  ​

# 📅 Week 4 — Genomic similarity, taxonomic signals 

# 📅 Week 5 —  ​Phylogenetics and phylogenomics analysis​

# 📅 Week 6 — Pan-genome Analysis

# 📅 Week 7 — Comparative genomics/ genetics & population genomics​

# 📅 Week 8  — Phage Genomics ​
​
# 📅 Week 9 — Genome mining I​ (Antimicrobial Resistance & defense systems)

# 📅 Week 10 — Genome mining II (Metabolites and basics of bacterial Metabolic modelling​)

