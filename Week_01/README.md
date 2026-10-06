# Comparative Genomics and Gene Ontology

---

## 📅 Week 1 — Computational Setup

### 1. Install Genome Analysis Software

Install one of the following graphical genome analysis platforms:
* [CLC Gx]( https://resources.qiagenbioinformatics.com/manuals/clcgenomicsworkbench/900/index.php?manual=Download_installation.html)
    Using CLC Gx, let them preview a closed Genome and a plasmid in GenBank format.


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

Why Mamba is faster than Conda?

---

### 4. Cloning GitHub Repositories

Clone bioinformatics tools and course repositories from GitHub.

```bash
git clone https://github.com/USERNAME/REPOSITORY.git
cd REPOSITORY
```

---
