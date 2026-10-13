Week 2 — Sequencing Data and Genome Assembly
1. Assembly Results
The genome assembly results are provided as FASTA files (.fa or .fasta).

Input data: Raw sequencing reads in FASTQ format (.fastq or .fastq.gz)
Output data: Assembled genome sequences in FASTA format
Objective: Download sequencing data, perform genome assembly, and compare the assembly results obtained using different sequencing technologies.
2. Download Sequencing Data from NCBI SRA
Sequencing datasets can be downloaded from the NCBI Sequence Read Archive (SRA).

2.1. Install or load the SRA Toolkit
The following commands use prefetch to download SRA data and fasterq-dump to convert it into FASTQ files.

# Download an SRA run
prefetch SRR39812001

# Convert the downloaded data into FASTQ files
fasterq-dump SRR39812001 --split-files
Note: --split-files separates paired-end reads into R1 and R2 files when applicable. Single-end datasets may produce only one FASTQ file.

2.2. Illumina datasets
Run accession	NCBI SRA link
SRR39812001	Open in NCBI SRA
SRR38960623	Open in NCBI SRA
ERR486835	Open in NCBI SRA
SRR13178806	Open in NCBI SRA
SRR11665926	Open in NCBI SRA
Download and convert each dataset:

prefetch SRR39812001
fasterq-dump SRR39812001 --split-files

prefetch SRR38960623
fasterq-dump SRR38960623 --split-files

prefetch ERR486835
fasterq-dump ERR486835 --split-files

prefetch SRR13178806
fasterq-dump SRR13178806 --split-files

prefetch SRR11665926
fasterq-dump SRR11665926 --split-files
2.3. Oxford Nanopore Technologies (ONT)
Run accession	NCBI SRA link
SRR39186284	Open in NCBI SRA
prefetch SRR39186284
fasterq-dump SRR39186284 --split-files
Important: Confirm the sequencing platform and library layout in the SRA metadata before assembly. The same accession should not automatically be assumed to represent ONT and PacBio data.

2.4. Hybrid sequencing datasets
Hybrid assembly combines short reads (Illumina) with long reads (e.g., ONT) to improve genome reconstruction.

Dataset	Run accession	NCBI link
Hybrid long reads (ONT)	SRR12187018	Open project SRA records
Hybrid short reads (Illumina)	SRR12187017	Search NCBI SRA
# ONT long reads
prefetch SRR12187018
fasterq-dump SRR12187018 --split-files

# Illumina short reads
prefetch SRR12187017
fasterq-dump SRR12187017 --split-files
2.5. PacBio sequencing
Run accession	NCBI SRA link
SRR8416222	Search NCBI SRA
prefetch SRR8416222
fasterq-dump SRR8416222 --split-files
Important: Verify that SRR8416222 contains the intended PacBio dataset. For PacBio HiFi data, use the available HiFi reads or the appropriate SRA conversion workflow.

3. Compress FASTQ Files
If the output files are uncompressed FASTQ files, they can be compressed using gzip.

gzip *.fastq
The resulting files will have the .fastq.gz extension.

Note: Run this command only on uncompressed FASTQ files. It is not necessary to decompress or recompress files that are already gzipped.

4. Illumina Genome Assembly Using Shovill
Shovill — GitHub repository

Shovill is a pipeline for assembling bacterial genomes from Illumina paired-end reads. It wraps SPAdes and includes read-processing steps.

4.1. Prepare the input files
The paired-end reads should follow a consistent naming convention, for example:

sample1_R1_001.fastq.gz
sample1_R2_001.fastq.gz
sample2_R1_001.fastq.gz
sample2_R2_001.fastq.gz
Here, R1 and R2 represent the forward and reverse reads, respectively.

4.2. Assemble all paired-end datasets
for file in *_R1_001.fastq.gz; do
    sample=$(basename "$file" _R1_001.fastq.gz)

    shovill \
        --cpus 16 \
        --ram 32 \
        --trim \
        --outdir "$sample" \
        --R1 "${sample}_R1_001.fastq.gz" \
        --R2 "${sample}_R2_001.fastq.gz"
done
Parameters

Parameter	Meaning
--cpus 16	Use 16 CPU threads
--ram 32	Set the memory limit to 32 GB
--trim	Trim reads before assembly
--outdir	Output directory for each sample
--R1	Forward reads
--R2	Reverse reads
4.3. Expected output
Each sample will have its own output directory containing assembly files and supporting results.

The main assembly file is generally:

sample1/contigs.fa
These FASTA files can subsequently be evaluated using QUAST.

Before running: Ensure that every R1 file has a matching R2 file and that sufficient RAM and CPU resources are available.

5. Long-Read Genome Assembly Using Autocycler
Autocycler — Very Quick Start

Autocycler is a pipeline for generating and reconciling multiple long-read assemblies to produce a consensus assembly.

5.1. Run the Autocycler workflow
The original workflow command is:

autocycler_full.sh reads.fastq.gz 16 4
Arguments

Argument	Meaning
reads.fastq.gz	Input long-read FASTQ file
16	Number of CPU threads, as intended by this example
4	Additional pipeline parameter, as intended by this example
Important: Check the current Autocycler documentation and the installed script's usage instructions to confirm the exact argument meanings and requirements. Autocycler requires multiple long-read assemblies as input to its clustering and reconciliation stages; its full workflow handles these steps.

5.2. Long-read assembly considerations
Use an appropriate long-read assembler for the sequencing technology and read type.
Check read quality and length distributions before assembly.
Ensure sufficient computational resources.
Evaluate the final assembly for completeness, contiguity, and potential contamination.
6.
To run QUAST

for f in *.fa *.fasta; do [ -f "$f" ] && quast.py "$f" -o "quast_results/$(basename "${f%.*}")"; done
