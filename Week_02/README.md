# 📅 Week 2 — Sequencing Data and Genome Assembly



## 1. Downloading Sequencing Data from NCBI SRA

SRA Toolkit — Downloading & Processing Sequencing Data
 [SRA Toolkit](https://www.ncbi.nlm.nih.gov/sra)


How to download genomes from  the [BV-BRC database](https://github.com/ncbi/sra-tools)

using 

```bash
xargs -n 1 -I {} curl -s "https://www.bv-brc.org/api/genome_sequence/?eq(genome_id,{})&http_accept=application/dna+fasta" -o {}.fna < genome_ids.txt
```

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

This combination improves genome assembly quality and resolves repetitive regions.




###hy_long

SRA/BioProject:

[NCBI SRA](https://www.ncbi.nlm.nih.gov/sra?linkname=bioproject_sra_all&from_uid=632589)

```bash
prefetch SRR12187018
fasterq-dump SRR12187018 --split-files
```

---

#hy_illumina

```bash
prefetch SRR12187017
fasterq-dump SRR12187017 --split-files
```

These two datasets will be used together for **hybrid genome assembly**.

```bash
unicycler -1 SRR12187017_1.fastq.gz -2 SRR12187017_2.fastq.gz -l SRR12187018.fastq.gz -o output_dir
```
*Please remember that [Unicycler](https://github.com/rrwick/unicycler)  can be used for short-read only or for hybrid short-read/long-read*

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


# 10. Run [QUAST](https://github.com/ablab/quast) for Assembly evaluation

```bash
for f in *.fa *.fasta; do [ -f "$f" ] && quast.py "$f" -o "quast_results/$(basename "${f%.*}")"; done
```




