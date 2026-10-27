# Kraken 2: Viral Taxonomy Identification from FASTA Files

## 1. Input files

The input consists of FASTA files containing complete or partial viral genomes or assembled contigs.

Example directory:

```text
project/
├── fasta/
│   ├── HIV.fasta
│   ├── SARS_CoV_2.fasta
│   ├── HBV.fasta
│   └── Ebola.fasta
└── results/
```

## 2. Activate the Conda environment

```bash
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

## 7. Important considerations

- A viral-only database is appropriate for classifying sequences suspected to be viral. It cannot reliably exclude nonviral origins.
- If the FASTA files contain unknown sequences, validate important matches using BLAST against a broader reference database.
- If a FASTA file contains a complete viral genome, Kraken 2 can classify its sequence, but it does not replace detailed genome-level taxonomic or phylogenetic analysis.
- Classification accuracy depends on sequence quality and the representation of related viruses in the database.
