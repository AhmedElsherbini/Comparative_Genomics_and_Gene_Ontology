# 📅 Week 9/10 — Genome mining I,II​ (Antimicrobial Resistance & defense systems)

Below is a GitHub-ready tutorial designed for a bacterial comparative genomics project. It covers four complementary approaches to genome mining:

1. **AMRFinderPlus:** antimicrobial resistance (AMR) genes.
2. **ABRicate:** virulence factors (VF), using VFDB.
3. **antiSMASH:** biosynthetic gene clusters (BGCs), using the online server.
4. **PADLOC:** bacterial antiviral defence systems.

The workflow assumes that you have assembled bacterial genomes in FASTA format and want to analyse at least three genomes per species.

# **Bacterial Genome Mining: AMR, Virulence, BGCs and Defence Systems**

GitHub tutorial · Comparative bacterial genomics · Linux / Ubuntu / HPC

## **1. Overview of the workflow**

| Tool          | Main purpose                   | Input                        |
| ------------- | ------------------------------ | ---------------------------- |
| AMRFinderPlus | Antimicrobial resistance genes | Genome FASTA / protein FASTA |
| ABRicate      | Virulence factors              | Genome FASTA                 |
| antiSMASH     | Biosynthetic gene clusters     | FASTA / GenBank              |
| PADLOC        | Antiviral defence systems      | Protein FASTA + GFF          |

**Overall analysis workflow**

**Bacterial genome assemblies**

Genome 1 · Genome 2 · Genome 3 · ...

**AMRFinderPlus**

AMR genes

**ABRicate**

Virulence factors

**antiSMASH**

BGCs

**PADLOC**

Defence systems

**Comparative genomic analysis**

Compare gene presence/absence, diversity and functional profiles between species.

## **2. Prepare your input data**

Organise your files before starting the analysis.

Recommended directory structure:

```
bacterial_genomics/
│
├── genomes/
│   ├── Species_A/
│   │   ├── A1.fasta
│   │   ├── A2.fasta
│   │   └── A3.fasta
│   │
│   └── Species_B/
│       ├── B1.fasta
│       ├── B2.fasta
│       └── B3.fasta
│
├── annotation/
│
├── results/
│   ├── amrfinder/
│   ├── abricate/
│   ├── antismash/
│   └── padloc/
│
└── README.md
```

**Important input requirements:**

- Use assembled genome sequences, not raw FASTQ reads.
- Use FASTA files with meaningful and consistent genome identifiers.
- Check that assemblies are not contaminated or severely fragmented.
- Ideally, annotate all genomes using the same annotation pipeline, such as Bakta or Prokka.
- Keep the original genome assemblies unchanged.

Check your FASTA files:

```
# Count the number of contigs
grep -c "^>" genomes/Species_A/A1.fasta

# Check genome size
seqkit stats genomes/Species_A/A1.fasta
```

For the annotation-dependent tools, you will need:

- `.faa`: predicted protein sequences.
- `.gff`: genome feature annotations.

These can be generated using Bakta or Prokka.

## **3. AMRFinderPlus – Identification of antimicrobial resistance genes**

[NCBI -  Pathogen Detection - NCBI](https://images.openai.com/static-rsc-4/qZ2F36PJHR2s-liwcrxZiS9ac-SJtruubWsRyOJk9Gh5fu12Tc8Q4vzf7GcfNxM4nWyxnAcd64v9CkOvQZk_6D_RVSYkZNeU-ECnUCOQcNBd3ncvy9AROTOt7JNFMuoKpIhpJhrsFS4ZMAVhUqaftIVcIt5stQEp26MBt7UfYbo?purpose=inline)

**AMRFinderPlus**

NCBI · Antimicrobial resistance detection

[Official GitHub repository](https://github.com/ncbi/amr?utm_source=chatgpt.com)

### **3.1. Introduction**

AMRFinderPlus is a bioinformatics tool developed by NCBI to identify antimicrobial resistance genes and selected resistance-associated mutations in bacterial genomes.

It identifies:

- Acquired antimicrobial resistance genes.
- Resistance-associated point mutations (when supported by the relevant organism-specific database).
- Additional genes associated with virulence and stress responses using the `--plus` option.

**Important:** AMRFinderPlus is primarily an AMR analysis tool. Its `--plus` option does not replace a dedicated virulence-factor analysis using VFDB and ABRicate.

### **3.2. Installation**

We recommend using a dedicated Conda environment.

```
# Create environment
conda create -n amrfinder -c conda-forge -c bioconda ncbi-amrfinderplus -y

# Activate environment
conda activate amrfinder

# Check installation
amrfinder --version
```

### **3.3. Update the database**

Before running the analysis, download the latest AMRFinderPlus database.

```
amrfinder -u
```

Check the database and software versions:

```
amrfinder --database_version
```

Database updates are important because newly characterised resistance genes may be added over time.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://github-wiki-see.page\&sz=32)

ncbi/amr GitHub Wiki+1



### **3.4. Run AMRFinderPlus**

There are two main approaches.

**Option A: Using the nucleotide genome assembly**

This is the simplest approach when you only have genome FASTA files.

```
amrfinder \
    --nucleotide genomes/Species_A/A1.fasta \
    --output results/amrfinder/A1_amrfinder.tsv
```

**Option B: Using nucleotide, protein and GFF files**

This approach provides the relationship between the identified protein and its genomic location.

```
amrfinder \
    --nucleotide genomes/Species_A/A1.fasta \
    --protein annotation/A1.faa \
    --gff annotation/A1.gff \
    --output results/amrfinder/A1_amrfinder.tsv
```

You can also specify the organism when its taxonomy is supported by AMRFinderPlus.

For example:

```
amrfinder \
    --nucleotide genomes/Species_A/A1.fasta \
    --protein annotation/A1.faa \
    --gff annotation/A1.gff \
    --organism Staphylococcus \
    --output results/amrfinder/A1_amrfinder.tsv
```

Use the correct organism name from the available taxonomy list:

```
amrfinder --list_organisms
```

**Note:** Do not guess the organism designation. Use a supported taxonomic group appropriate for your genome.

### **3.5. Run AMRFinderPlus on multiple genomes**

If you have several genomes, you can automate the analysis using a Bash loop.

```
#!/bin/bash

mkdir -p results/amrfinder

for genome in genomes/Species_A/*.fasta
do
    sample=$(basename "$genome" .fasta)

    echo "Processing $sample"

    amrfinder \
        --nucleotide "$genome" \
        --output "results/amrfinder/${sample}_amrfinder.tsv"
done
```

Save the script as:

```
run_amrfinder.sh
```

Execute it:

```
bash run_amrfinder.sh
```

Repeat for Species B, or extend the loop to both species.

### **3.6. Understanding the output**

The output is a tab-separated file (`.tsv`).

Important columns include:

| Column          | Description                     |
| --------------- | ------------------------------- |
| Gene symbol     | Identified resistance gene      |
| Sequence name   | Contig containing the hit       |
| Start / Stop    | Genomic coordinates             |
| Strand          | Gene orientation                |
| Element type    | Gene or mutation classification |
| Element subtype | More specific classification    |
| Class           | Antibiotic class                |
| Subclass        | Antibiotic subclass             |
| Method          | Detection method                |
| Target length   | Reference target length         |
| % Coverage      | Alignment coverage              |
| % Identity      | Sequence identity               |

**Interpretation:**

For example, the detection of a beta-lactam resistance gene in Species A but not Species B may suggest differences in their resistance potential.

However, gene detection does not automatically demonstrate phenotypic antibiotic resistance. Phenotypic susceptibility testing is needed to validate clinically relevant resistance predictions.

## **4. ABRicate – Identification of virulence factors**

[GitHub - tseemann/abricate: :mag_right: Mass screening of contigs for antimicrobial and virulence genes](https://images.openai.com/static-rsc-4/itxQ_K9Vuv2jdl6V8xH2k9MWwfqXW_jrM6pVKEeIyo4KAYWjk6zl1gGGHmPi7X_7pEgM1SadAWvVfT7PSnev2BIxLYCFqVDqQFDc56RTBIF8b82jyjeN0JD5lrc9OIVQuc5s8gI70KQ8yGdj-QsXcaro6yREAFsmXTxdLjy9Snc?purpose=inline)

**ABRicate**

Bacterial genome screening

[Official GitHub repository](https://github.com/tseemann/abricate?utm_source=chatgpt.com)

### **4.1. Introduction**

ABRicate is a command-line tool for screening bacterial genome assemblies against different reference databases.

It can be used to identify:

- Virulence factors.
- Antimicrobial resistance genes.
- Plasmid-associated genes.
- Other selected functional genes.

For this tutorial, our main focus is the identification of **virulence factors using VFDB (Virulence Factors Database)**.

ABRicate supports several databases, including VFDB, NCBI, CARD, ResFinder and others.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://github.com\&sz=32)

GitHub+1



### **4.2. Installation**

```
# Create environment
conda create -n abricate -c conda-forge -c bioconda abricate -y

# Activate environment
conda activate abricate

# Check installation
abricate --version
```

### **4.3. Check available databases**

```
abricate --list
```

This command displays the available databases, their sequence counts and update dates.

### **4.4. Update the databases**

```
abricate --setupdb
```

Always check the database list after updating:

```
abricate --list
```

### **4.5. Run ABRicate using VFDB**

To identify virulence factors in your bacterial genome:

```
abricate \
    --db vfdb \
    genomes/Species_A/A1.fasta \
    > results/abricate/A1_virulence.tsv
```

Here:

- `--db vfdb`: selects the Virulence Factors Database.
- `genomes/Species_A/A1.fasta`: input genome assembly.
- `>`: redirects the output into a TSV file.

### **4.6. Run ABRicate on multiple genomes**

```
#!/bin/bash

mkdir -p results/abricate

for genome in genomes/Species_A/*.fasta
do
    sample=$(basename "$genome" .fasta)

    echo "Processing $sample"

    abricate \
        --db vfdb \
        "$genome" \
        > "results/abricate/${sample}_virulence.tsv"
done
```

### **4.7. Adjust detection thresholds**

ABRicate allows you to define minimum sequence coverage and identity thresholds.

For example:

```
abricate \
    --db vfdb \
    --minid 80 \
    --mincov 80 \
    genomes/Species_A/A1.fasta \
    > results/abricate/A1_virulence.tsv
```

In this example:

- Minimum sequence identity: 80%.
- Minimum sequence coverage: 80%.

These are illustrative thresholds, not universal biological cut-offs. Choose and justify thresholds according to the organism, database and research question. Use the same thresholds for all genomes in your comparison.

### **4.8. Summarise results across genomes**

ABRicate provides a useful command to combine multiple results.

```
abricate --summary results/abricate/*.tsv \
    > results/abricate/virulence_summary.tsv
```

The summary can be used to construct a presence/absence matrix of virulence factors across your genomes.

### **4.9. Understanding the output**

Important output columns:

| Column      | Description                     |
| ----------- | ------------------------------- |
| FILE        | Input genome                    |
| SEQUENCE    | Contig containing the hit       |
| START / END | Genomic coordinates             |
| STRAND      | Gene orientation                |
| GENE        | Identified gene                 |
| COVERAGE    | Alignment coverage map          |
| %COVERAGE   | Percentage of reference covered |
| %IDENTITY   | Sequence identity               |
| DATABASE    | Reference database              |
| ACCESSION   | Reference accession             |
| PRODUCT     | Annotated gene product          |

**Interpretation:**

You can compare the virulence-factor repertoire between Species A and Species B.

For example, you might find:

- Virulence-associated genes present in both species.
- Species-specific virulence-associated genes.
- Differences in adhesion, toxin production or immune evasion-associated genes.

**Important limitations:**

- A sequence match does not necessarily mean that the gene is expressed.
- The presence of a virulence-associated gene does not automatically establish pathogenicity.
- Some genes have multiple biological functions.
- Database annotation and threshold selection can influence the results.

## **5. antiSMASH – Identification of biosynthetic gene clusters**

[BGC0001541 - 1 region(s) - antiSMASH results](https://images.openai.com/static-rsc-4/XWXDjD1Z2jvtDDMa9T5bTBmDZOJHMZ88fUg4HXtRxB8DvYp8zR0J0UTcZc0sOzvCe0i9imNDzeDe19oQpvONBtX9bC-LgSlCTIq9Fsm8UeSETG45gqd6Ztt4753O-pRugWugr7GPmUok-3BYBCX-7KhaFkc3GOUO8utc2L7h2EU?purpose=inline)

**antiSMASH**

Secondary metabolite biosynthetic gene clusters

[Official antiSMASH web server](https://antismash.org/?utm_source=chatgpt.com)

### **5.1. Introduction**

antiSMASH (antibiotics and Secondary Metabolite Analysis SHell) is a widely used tool for identifying and characterising biosynthetic gene clusters (BGCs).

BGCs encode enzymes and other proteins involved in the biosynthesis of specialised metabolites, including:

- Antibiotics.
- Non-ribosomal peptides (NRPs).
- Polyketides (PKs).
- Ribosomally synthesised and post-translationally modified peptides (RiPPs).
- Siderophores.
- Terpenes.
- Other specialised metabolites.

In contrast to the previous tools, we will use the **antiSMASH online server**, so local installation is not necessary.

### **5.2. Prepare your genome file**

You need a bacterial genome assembly in one of the supported formats:

- FASTA (`.fasta`, `.fa`, `.fna`).
- GenBank (`.gbk`, `.gbff`).
- EMBL.



Recommended

&#x20;Use a GenBank file with genome annotations when available.



If you only have FASTA, you can upload it directly. You may also provide a corresponding GFF3 annotation file.

### **5.3. Access the antiSMASH web server**

Open:

[https://antismash.org/](https://antismash.org/?utm_source=chatgpt.com)

[antiSMASHのアップデート antiSMASH7.0 - macでインフォマティクス](https://images.openai.com/static-rsc-4/vJ623Vd0oEzMBTiFjRadH9gD7POAZQIf_ZTgukwz3sSAh3VKVZnvfKNbD_FCrMu3Sm2OWl9OO-6h0Byu425rAHle90MUMvuKDSCARoRKVrVhrBMWB8Vrd8evsGJZa1xCXxDy7DACXMqSeM4rWkWpx0isrK8ZuEoMrgO6v50YSYg?purpose=inline)

[kazumaxneo.hatenablog.com](https://kazumaxneo.hatenablog.com/entry/2023/05/14/022031?utm_source=chatgpt.com)

### **5.4. Upload your genome**

1. Select the option to upload a file.
2. Choose your genome assembly (preferably GenBank).
3. Alternatively, upload your FASTA file.
4. If you have a separate GFF3 annotation file, provide it in the optional annotation field.
5. Check the sequence format and file contents before submission.

### **5.5. Configure the analysis**

The antiSMASH server offers several options.

**Detection strictness**

| Setting | General purpose                  |
| ------- | -------------------------------- |
| Strict  | Focuses on well-defined clusters |
| Relaxed | Also detects partial clusters    |
| Loose   | More permissive detection        |

For comparative genomic exploration, relaxed detection can be useful, provided you carefully inspect the predicted clusters.

**Additional analysis options**

Depending on the research question, consider enabling:

- KnownClusterBlast.
- ClusterBlast.
- SubClusterBlast.
- MIBiG cluster comparison.
- Pfam-based cluster analysis.
- ActiveSiteFinder.

In particular, MIBiG comparison is useful for identifying similarities to previously characterised biosynthetic gene clusters.

### **5.6. Submit the analysis**

Click **Submit** to start the analysis.

The server will process the genome and generate an interactive results page.

[Overview page - antiSMASH Documentation](https://images.openai.com/static-rsc-4/v37Q28AV3d56znVQgeX8p1HqwqPs6r0pyLxYuO8PuPFT3gqjvFB_4vxugN0qcIAQtvF5OhbHWJxMHVl0ZCtpXQ3ZtjeNIgMEQbaTuqRtxTnEiahDRavIXE4VkcPGyqf927Sfw7OMJhKjXozhahGwpZHNFJpjUQveUGzi9Rja4Zg?purpose=inline)

[Results page - antiSMASH Documentation](https://images.openai.com/static-rsc-4/QmSEauNj5_luEzt3mJtEBfq2sDbKutgs50p2aumpSorRNAGCc98Q89Oz2LHyZGiv5aAqDlL6hbYfg_G0wbnJ4HlERImy-yacOpgvuvTkkI7TUlOuqBkqyc7PEKWOwze2ki3PFHkAdGjqIgTPHlhksgEHEPx8MDMJo1m6rEUkIGE?purpose=inline)

[Cluster Compare - antiSMASH Documentation](https://images.openai.com/static-rsc-4/6212YHUnfPPHOHwTxFYBaa-UcFL3fMHaOS5y35HUDlRzSp3NIxwgZY4IYOU5FoBeUXDu2J8h5pN3lbaAxS4N-dlXpPgNo2C4bhYOMIN9ru05xH3dZK3uqRHq8kckMKj4aW1OumDP1OrV2O6KdDAHbXqSifBoxWrRTJh4floYYC0?purpose=inline)

7

### **5.7. Explore the results**

For each predicted BGC, examine:

1. **Region:** genomic coordinates of the predicted cluster.
2. **Cluster type:** for example, NRPS, PKS, RiPP or terpene.
3. **Genes:** genes and predicted functions within the cluster.
4. **Cluster architecture:** arrangement and organisation of biosynthetic genes.
5. **Similarity:** similarities to characterised clusters in MIBiG.
6. **Core biosynthetic genes:** genes responsible for the main biosynthetic machinery.

### **5.8. Download the results**

Download and retain the complete antiSMASH output archive.

Important files generally include:

- HTML results page.
- GenBank output with cluster annotations.
- Region-specific GenBank files.
- JSON output and other supplementary files.

Organise your results as follows:

```
results/
└── antismash/
    ├── A1/
    │   └── antismash_output.zip
    ├── A2/
    │   └── antismash_output.zip
    └── B1/
        └── antismash_output.zip
```

### **5.9. Comparative BGC analysis**

After analysing all genomes, compare:

- Number of predicted BGCs per genome.
- BGC types and diversity.
- Shared BGCs between the two species.
- Species-specific BGCs.
- Similarity to known MIBiG clusters.

For example, Species A may contain a greater diversity of predicted NRPS and siderophore clusters than Species B.

This may suggest differences in their biosynthetic potential, but predicted BGCs do not prove that the corresponding metabolites are produced under the tested conditions.

**Practical note:** The public antiSMASH server asks users to limit themselves to five concurrent jobs. Process genomes in batches rather than submitting too many jobs simultaneously.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://antismash.org\&sz=32)

antismash.org+1



## **6. PADLOC – Identification of bacterial defence systems**

[Checking your browser - reCAPTCHA](https://images.openai.com/static-rsc-4/Gge66-xGnwKDQuh3adhxabGsksJHO9VLk5TXlX0_Ca0BRsGcufpaB4B0XsfL8MtyXHJGaakqhnSeznp3d0ZBd06nFlNFZWAlGsigViUDhRWxv9_7rUZ5u65dW1ZHWWN5dEJ9TgXPIeebVIJ_E-c8v9Ozdr5zfxXauFugb2qOUDE?purpose=inline)

**PADLOC**

Prokaryotic Antiviral Defence LOCator

[Official GitHub repository](https://github.com/padlocbio/padloc?utm_source=chatgpt.com)

### **6.1. Introduction**

PADLOC is a bioinformatics tool designed to identify antiviral defence systems in bacterial and archaeal genomes.

It searches for known defence systems using profile hidden Markov models (HMMs), protein sequence similarities and characteristic genomic organisation.

Examples of defence systems include:

- Restriction-modification (RM) systems.
- CRISPR-Cas systems.
- BREX systems.
- DISARM systems.
- CBASS systems.
- Abi (abortive infection) systems.
- Other characterised antiviral defence systems.

The important difference between PADLOC and the previous tools is that PADLOC identifies **defence systems**, rather than simply screening for individual genes.

It considers gene organisation and system architecture when classifying candidate systems.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://github.com\&sz=32)

GitHub+1



### **6.2. Input requirements**

PADLOC requires:

| File   | Description                 |
| ------ | --------------------------- |
| `.faa` | Predicted protein sequences |
| `.gff` | Genome feature annotations  |

Therefore, you should annotate your genomes before running PADLOC.

For example, if you use Bakta, you will obtain the necessary protein and GFF files.

```
annotation/
├── A1.faa
├── A1.gff
├── A2.faa
├── A2.gff
├── B1.faa
└── B1.gff
```

**Important:** The protein FASTA identifiers and GFF feature identifiers must correspond correctly. Otherwise, PADLOC may not be able to map identified proteins to their genomic locations.

### **6.3. Installation**

PADLOC is available through Bioconda and the PADLOC BioConda channel.

```
# Create a dedicated environment
conda create -n padloc \
    -c conda-forge \
    -c bioconda \
    -c padlocbio \
    padloc=2.0.0 -y

# Activate the environment
conda activate padloc

# Check installation
padloc --help
```

### **6.4. Update the PADLOC database**

After installation, download the appropriate PADLOC database.

```
padloc --db-update
```

**Important compatibility rule:** PADLOC versions above 2.0.0 require PADLOC-DB versions above 2.0.0. Keep the software and database versions compatible.

### **6.5. Run PADLOC on one genome**

```
padloc \
    --faa annotation/A1.faa \
    --gff annotation/A1.gff \
    --outdir results/padloc/A1 \
    --cpu 4
```

Explanation:

| Parameter  | Function               |
| ---------- | ---------------------- |
| `--faa`    | Protein FASTA input    |
| `--gff`    | Genome annotation file |
| `--outdir` | Output directory       |
| `--cpu`    | Number of CPUs         |

### **6.6. Run PADLOC on multiple genomes**

```
#!/bin/bash

mkdir -p results/padloc

for protein in annotation/*.faa
do
    sample=$(basename "$protein" .faa)

    echo "Processing $sample"

    padloc \
        --faa "$protein" \
        --gff "annotation/${sample}.gff" \
        --outdir "results/padloc/${sample}" \
        --cpu 4
done
```

Save the script:

```
run_padloc.sh
```

Execute:

```
bash run_padloc.sh
```

### **6.7. Understanding PADLOC results**

PADLOC produces output files describing predicted defence systems and their associated genes.

The most relevant information includes:

- Predicted defence system.
- System subtype.
- Genes associated with the system.
- Protein hits and their coordinates.
- Confidence and supporting evidence, where provided.
- Genomic organisation.

[Checking your browser - reCAPTCHA](https://images.openai.com/static-rsc-4/Gge66-xGnwKDQuh3adhxabGsksJHO9VLk5TXlX0_Ca0BRsGcufpaB4B0XsfL8MtyXHJGaakqhnSeznp3d0ZBd06nFlNFZWAlGsigViUDhRWxv9_7rUZ5u65dW1ZHWWN5dEJ9TgXPIeebVIJ_E-c8v9Ozdr5zfxXauFugb2qOUDE?purpose=inline)

[Leighton Payne](https://images.openai.com/static-rsc-4/tgHjCFkfTBeghel2XphiDnJ5Py8I7nRjNGRac4yk5dhNn8ZW7zG_7TRb5FlrN5hCLQQ50542qXLmNl1xo6bJjczfWz7QC80pMdxAI3A62o-7AzV3r_ru0ja8eE0VuKil8_NDTnkJCBGH1-ko47Sd3Gy6FZ6pddCmdg96broq46U?purpose=inline)

### **6.8. Comparative analysis of defence systems**

Compare the results between your bacterial species.

Questions to investigate:

1. Which defence systems are shared between the two species?
2. Which systems are species-specific?
3. Which genomes contain the highest diversity of defence systems?
4. Are particular defence systems associated with specific phylogenetic groups?
5. Do some genomes contain multiple defence systems?

For example, you may find that Species A contains more predicted RM and BREX systems, whereas Species B contains a greater diversity of other defence-associated systems.

**Important:** PADLOC predictions represent genomic potential. They do not establish that a defence system is functional or actively expressed.

## **8. Important recommendations**

For a scientifically meaningful comparative analysis, follow these recommendations:

1. **Use the same genome quality standards:** Check completeness, contamination and assembly quality before analysis.
2. **Use consistent annotation:** Ideally, annotate all genomes using the same software and database versions.
3. **Use consistent databases:** Record the database versions and update dates.
4. **Use identical thresholds:** Particularly for ABRicate, apply the same identity and coverage cut-offs to all genomes.
5. **Avoid overinterpretation:** Gene presence does not necessarily imply gene expression or biological activity.
6. **Consider phylogeny:** Differences in gene content may reflect evolutionary relationships rather than species-specific adaptation.
7. **Keep raw results:** Never retain only summary tables. Preserve the original output files for reproducibility.

## **9. Final directory structure**

At the end of the project, your directory should look something like this:

```
bacterial_genomics/
│
├── genomes/
│
├── annotation/
│   ├── A1.faa
│   ├── A1.gff
│   ├── A2.faa
│   └── A2.gff
│
├── scripts/
│   ├── run_amrfinder.sh
│   ├── run_abricate.sh
│   └── run_padloc.sh
│
├── results/
│   │
│   ├── amrfinder/
│   │   ├── A1_amrfinder.tsv
│   │   └── A2_amrfinder.tsv
│   │
│   ├── abricate/
│   │   ├── A1_virulence.tsv
│   │   ├── A2_virulence.tsv
│   │   └── virulence_summary.tsv
│   │
│   ├── antismash/
│   │   ├── A1/
│   │   └── A2/
│   │
│   └── padloc/
│       ├── A1/
│       └── A2/
│
└── comparative_analysis/
    ├── AMR_matrix.tsv
    ├── virulence_matrix.tsv
    ├── BGC_matrix.tsv
    └── defence_matrix.tsv
```

## **10. References and official documentation**

Always consult the official documentation when using these tools, particularly when selecting database versions and interpreting predictions.

| Tool          | Documentation                                                                    |
| ------------- | -------------------------------------------------------------------------------- |
| AMRFinderPlus | [NCBI AMRFinderPlus](https://github.com/ncbi/amr?utm_source=chatgpt.com)         |
| ABRicate      | [ABRicate GitHub](https://github.com/tseemann/abricate?utm_source=chatgpt.com)   |
| VFDB          | [Virulence Factors Database](http://www.mgc.ac.cn/VFs/?utm_source=chatgpt.com)   |
| antiSMASH     | [antiSMASH web server](https://antismash.org/?utm_source=chatgpt.com)            |
| MIBiG         | [MIBiG database](https://mibig.secondarymetabolites.org/?utm_source=chatgpt.com) |
| PADLOC        | [PADLOC GitHub](https://github.com/padlocbio/padloc?utm_source=chatgpt.com)      |
| PADLOC-DB     | [PADLOC database](https://github.com/padlocbio/padloc-db?utm_source=chatgpt.com) |


