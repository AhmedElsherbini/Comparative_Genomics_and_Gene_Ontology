# P3: Kraken 2: Viral Taxonomy Identification from FASTA Files

## 1. Input files

The input consists of FASTA files containing complete or partial viral genomes or assembled contigs.

Example directory:

```text
project/
├── fasta/
│   ├── S.fasta
│   ├── D.fasta
│   ├── E.fasta
│   
└── results/
```

## 2.Make and activate the Conda environment

```bash
mamba create -n virus_taxonomy -c conda-forge -c bioconda kraken2 -y
conda activate virus_taxonomy
```

## 3. Build the (pre-bulit indexed) viral database

Run these commands only once, unless you need to update the database.

```bash
mkdir -p ~/databases/kraken2_viral
cd ~/databases/kraken2_viral
wget https://genome-idx.s3.amazonaws.com/kraken/k2_viral_20240112.tar.gz
tar -xzvf k2_viral_20240112.tar.gz
```


## 4. Classify multiple FASTA files automatically

If all your FASTA files are in the same directory, use this Bash loop:

```bash
mkdir -p results logs; for f in *.fasta; do n=$(basename "$f" .fasta); kraken2 --db ~/databases/kraken2_viral --threads 16 --use-names --report "results/${n}_report.txt" --output "results/${n}_results.txt" "$f" 2> "logs/${n}.log"; done


```

If your files use `.fa` or `.fna` extensions, adjust the file pattern accordingly.

## 6. Interpret the results

For each FASTA file, Kraken 2 generates:

- `*_report.txt`: Taxonomic classification summary.
- `*_results.txt`: Classification of individual FASTA sequences.

The report lists taxonomic assignments, taxonomic IDs, sequence counts, and percentages.

