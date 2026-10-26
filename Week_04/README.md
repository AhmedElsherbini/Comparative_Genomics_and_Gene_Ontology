# 📅 Week 4 — Genomic similarity, taxonomic signals 
* [Jalview](https://www.jalview.org/)
# 16S rRNA Classification from Bacterial Genomes
(Barrnap + BLAST)

## Table of Contents
---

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

### Faster: run genomes in parallel

```bash
ls genomes/*.fna | parallel -j 8 '
    name=$(basename {} .fna)
    barrnap --kingdom bac --threads 1 --quiet \
        --outseq barrnap_out/${name}_rRNA.fasta {} > barrnap_out/${name}.gff
'
```

Use `--threads 1` per job so you do not oversubscribe your CPUs.

### Check which genomes have no 16S

```bash
for f in barrnap_out/*_rRNA.fasta; do
    n=$(grep -c "16S_rRNA" "$f")
    [ "$n" -eq 0 ] && echo "No 16S: $(basename "$f")"
done
```

## Step 3: Keep only 16S sequences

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

A complete 16S gene is about 1,500 bp. Remove anything much shorter:

```bash
seqkit seq -m 1300 all_16S_unique.fasta > all_16S_filtered.fasta
```

If you use the filtered file, replace `all_16S_unique.fasta` with `all_16S_filtered.fasta` in the next steps.

### Optional: keep only one 16S per genome 
Many genomes contain several 16S copies. To keep only the longest per genome:

```bash
for f in 16S_out/*_16S.fasta; do
    seqkit sort --by-length --reverse "$f" | seqkit head -n 1
done > all_16S_longest.fasta
```

## Step 4: Download the BLAST database

NCBI provides a curated 16S rRNA database built from type strains in RefSeq (Targeted Loci project).

```bash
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

Verify the database:

```bash
ls db/
blastdbcmd -db db/16S_ribosomal_RNA -info
```

You should see files such as `16S_ribosomal_RNA.nhr`, `.nin`, `.nsq`, and the info command should report the number of sequences.

Tell BLAST where the database lives (this avoids path errors):

```bash
export BLASTDB=$PWD/db
```

## Step 5: Run BLAST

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

## Step 6: Get the best hit per sequence

```bash
sort -k1,1 -k7,7nr blast_hits.tsv | awk '!seen[$1]++' > best_hits.tsv
```

This sorts by query name and then by bit score (column 7, descending), and keeps the first line (best hit) for each query.

Preview the result:

```bash
column -t -s $'\t' best_hits.tsv | head
```

## Interpreting the results

| Percent identity | Typical interpretation |
|------------------|------------------------|
| ≥ 98.7% | Likely the same species |
| ≥ 97% | Likely the same genus |
| < 97% | Possibly a different genus; check carefully |

These are rough guides and vary between bacterial groups. Also keep in mind:

- **Check query coverage (`qcov`).** A high identity with low coverage is not a reliable match. Aim for > 95%.
- **Look at more than the top hit.** If several different species have nearly identical scores, 16S alone cannot resolve them. Genome-level methods (ANI, e.g. with `fastANI` or `pyani`) are better for species assignment.
- **Multiple 16S copies per genome** should all point to the same species. If they do not, check for contamination or misassembly.
- **`-max_target_seqs` caveat:** BLAST returns the first N hits found, which are not always the best. Using 10 or more and then selecting by bit score (Step 6) is more reliable.

## Troubleshooting

### `BLAST Database error: No alias or index file found for nucleotide database`

BLAST cannot find the database files.

1. Check that the files exist: `ls db/` (you should see `16S_ribosomal_RNA.*` files).
2. If empty, redownload (Step 4).
3. Use `export BLASTDB=$PWD/db` and call `-db 16S_ribosomal_RNA`, or give the absolute path to `-db`.
4. Confirm with `blastdbcmd -db db/16S_ribosomal_RNA -info`.

If `update_blastdb.pl` fails, use the manual `wget` download. To see which databases are available:

```bash
update_blastdb.pl --showall | grep -i 16S
```

### Empty Barrnap output for a genome

The assembly may be too fragmented to contain a complete 16S gene, or the file may not be bacterial. Check the GFF:

```bash
grep -c "16S" barrnap_out/${name}.gff
```

## Tools and references

- Barrnap: <https://github.com/tseemann/barrnap>
- SeqKit: <https://bioinf.shenwei.me/seqkit/>
- NCBI BLAST+: <https://blast.ncbi.nlm.nih.gov/doc/blast-help/>
- NCBI 16S RefSeq (Targeted Loci): <https://www.ncbi.nlm.nih.gov/refseq/targetedloci/>
- MAFFT: <https://mafft.cbrc.jp/alignment/software/>
- IQ-TREE: <http://www.iqtree.org/>
