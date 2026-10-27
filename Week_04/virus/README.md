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

## 3. Build the viral database

Run these commands only once, unless you need to update the database.

```bash
mkdir -p ~/databases/kraken2_viral

kraken2-build \
  --download-taxonomy \
  --db ~/databases/kraken2_viral

kraken2-build \
  --download-library viral \
  --db ~/databases/kraken2_viral

kraken2-build \
  --build \
  --db ~/databases/kraken2_viral \
  --threads 16
```

## 4. Classify one FASTA file

```bash
mkdir -p results

kraken2 \
  --db ~/databases/kraken2_viral \
  --threads 16 \
  --report results/HIV_report.txt \
  --output results/HIV_results.txt \
  fasta/HIV.fasta
```

## 5. Classify multiple FASTA files automatically

If all your FASTA files are in the same directory, use this Bash loop:

```bash
mkdir -p results

for file in fasta/*.fasta; do
    name=$(basename "$file" .fasta)

    kraken2 \
      --db ~/databases/kraken2_viral \
      --threads 16 \
      --report "results/${name}_report.txt" \
      --output "results/${name}_results.txt" \
      "$file"
done
```

If your files use `.fa` or `.fna` extensions, adjust the file pattern accordingly.

## 6. Interpret the results

For each FASTA file, Kraken 2 generates:

- `*_report.txt`: Taxonomic classification summary.
- `*_results.txt`: Classification of individual FASTA sequences.

The report lists taxonomic assignments, taxonomic IDs, sequence counts, and percentages.

