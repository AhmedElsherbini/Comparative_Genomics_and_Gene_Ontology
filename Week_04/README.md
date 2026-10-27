# 📅 Week 4 — Genomic similarity, taxonomic signals 

# Basic (16S rRNA Classification from Bacterial Genomes)
(Barrnap + BLAST)


## Overview

```
genomes/*.fna  -->  Barrnap  -->  16S sequences  -->  BLAST vs 16S RefSeq  -->  best hits table
```

## Folder structure

```
project/
├── genomes/            # your input .fna files
├── barrnap_out/        # barrnap results (created by the pipeline)
├── 16S_out/            # per-genome 16S FASTA files
├── db/                 # BLAST database
├── all_16S_unique.fasta
├── blast_hits.tsv
└── best_hits.tsv
```

Create the working folders:

```bash
mkdir -p genomes barrnap_out 16S_out db
```

## Step 1: Install the tools

```bash
conda create -n 16s_pipeline -c conda-forge -c bioconda barrnap blast seqkit parallel
conda activate 16s_pipeline
```

Check the installation:

```bash
barrnap --version
blastn -version
seqkit version
```

## Step 2: Extract rRNA genes with Barrnap

Barrnap predicts 5S, 16S and 23S rRNA genes in a genome. Loop over every `.fna` file:

```bash
for f in genomes/*.fna; do
    name=$(basename "$f" .fna)
    barrnap --kingdom bac --threads 4 --quiet \
        --outseq barrnap_out/${name}_rRNA.fasta \
        "$f" > barrnap_out/${name}.gff
done
```

- `--kingdom bac` selects bacterial models.
- `--outseq` writes the rRNA sequences to a FASTA file.
- The GFF annotation goes to standard output, so it is redirected to a file.



## Step 2: Keep only 16S sequences

This step keeps only 16S records, simplifies the headers, and adds the genome name as a prefix so sequences from different genomes can be told apart.

```bash
for f in barrnap_out/*_rRNA.fasta; do
    name=$(basename "$f" _rRNA.fasta)
    seqkit grep -r -p "16S_rRNA" "$f" \
      | seqkit replace -p "\s.+" -r "" \
      | seqkit replace -p "^" -r "${name}|" \
      > 16S_out/${name}_16S.fasta
done

# Combine all genomes into one file
cat 16S_out/*_16S.fasta > all_16S.fasta

# Make sure every header is unique
seqkit rename all_16S.fasta > all_16S_unique.fasta

# Summary statistics
seqkit stats all_16S_unique.fasta
```

### Remove partial or short sequences (recommended)

A complete 16S gene is about 1,600 bp. Remove anything much shorter:

```bash
seqkit seq -m 1300 all_16S_unique.fasta > all_16S_filtered.fasta
```

If you use the filtered file, replace `all_16S_unique.fasta` with `all_16S_filtered.fasta` in the next steps.


## Step 3: Download the BLAST database

NCBI provides a curated 16S rRNA database built from type strains in RefSeq (Targeted Loci project).

```bash
mkdir db
cd db
update_blastdb.pl --decompress 16S_ribosomal_RNA
cd ..
```

Alternatively, download it manually:

```bash
cd db
wget https://ftp.ncbi.nlm.nih.gov/blast/db/16S_ribosomal_RNA.tar.gz
tar -xzvf 16S_ribosomal_RNA.tar.gz
cd ..
```


You should see files such as `16S_ribosomal_RNA.nhr`, `.nin`, `.nsq`, and the info command should report the number of sequences.


## Step 4: Run BLAST

```bash
blastn -query all_16S_unique.fasta \
  -db 16S_ribosomal_RNA \
  -outfmt "6 qseqid sseqid pident length qcovs evalue bitscore stitle" \
  -max_target_seqs 10 \
  -num_threads 8 \
  -out blast_hits.tsv
```

The output columns are:

| # | Column | Meaning |
|---|--------|---------|
| 1 | `qseqid` | Your query sequence ID |
| 2 | `sseqid` | Database hit ID |
| 3 | `pident` | Percent identity |
| 4 | `length` | Alignment length |
| 5 | `qcovs` | Query coverage (%) |
| 6 | `evalue` | E-value |
| 7 | `bitscore` | Bit score |
| 8 | `stitle` | Hit description (organism name) |

Add a header row:

```bash
echo -e "query\tsubject\tpident\tlength\tqcov\tevalue\tbitscore\tdescription" \
  | cat - blast_hits.tsv > blast_hits_with_header.tsv
```

## Step 5: Get the best hit per sequence

```bash
sort -k1,1 -k7,7nr blast_hits.tsv | awk '!seen[$1]++' > best_hits.tsv
```

This sorts by query name and then by bit score (column 7, descending), and keeps the first line (best hit) for each query.



