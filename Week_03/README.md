
# 📅 Week 3 — Microbial Genome Annotation & QC and Visualization  ​

## 1. Genome annoation


- **Input data:** The bacterial and viral genomes assembly results are provided as FASTA files (`.fa` or `.fasta`).
- **Output data:** GenBank files or embll or GFF files from
- **Objective:** annoataing files 

---

## 2. Download Sequencing Data from NCBI SRA

Sequencing datasets can be downloaded from the [NCBI Sequence Read Archive (SRA)](https://www.ncbi.nlm.nih.gov/sra).


Download the genomes' IDs in a text file from the [BV-BRC website](https://www.bv-brc.org/) and the respective metadata.


Then,
```Bash
xargs -n 1 -I {} curl -s "https://www.bv-brc.org/api/genome_sequence/?eq(genome_id,{})&http_accept=application/dna+fasta" -o {}.fna < genome_ids.txt
```


### 2.1. Install or prokka and bakta 
The following commands use `prefetch` to download SRA data and `fasterq-dump` to convert it into FASTQ files.



## 6. 

To run [QUAST](https://github.com/ablab/quast)


```bash
for f in *.fa *.fasta; do [ -f "$f" ] && quast.py "$f" -o "quast_results/$(basename "${f%.*}")"; done
```
