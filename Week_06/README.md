# 📅 Week 6 — Pan-genome Analysis

# Bacterial Pangenome & Core-Genome Phylogeny Tutorial

A step-by-step workflow, from public genomes to a core-genome tree:

```
BV-BRC genomes (.fna) → ANI clustering (fastANI) → annotation (Prokka)
      → pangenome (Panaroo) → core-genome tree (IQ-TREE 3 / FastTree)
```

## Contents
1. [Setup](#1-setup)
2. [Download genomes from BV-BRC](#2-download-genomes-from-bv-brc)
3. [Cluster genomes by ANI](#3-cluster-genomes-by-ani)
4. [Annotate with Prokka](#4-annotate-with-prokka)
5. [Pangenome analysis with Panaroo](#5-pangenome-analysis-with-panaroo)
6. [Build the core-genome tree](#6-build-the-core-genome-tree)
7. [Visualise](#7-visualise-the-tree)
8. [Troubleshooting](#troubleshooting)
9. [Run everything at once](#run-everything-at-once)

---

## 1. Setup

```bash
git clone https://github.com/<your-username>/bacterial-pangenome-tutorial.git
cd bacterial-pangenome-tutorial

conda env create -f environment.yml    # or: mamba env create -f environment.yml
conda activate pangenome
```

Check the installs:
```bash
fastANI --version; prokka --version; panaroo --version; iqtree3 --version; FastTree 2>&1 | head -1
```

> If `iqtree3` isn't available from your conda channel yet, install the binary from
> <https://github.com/iqtree/iqtree3/releases> or use `iqtree2` (same options below).

Project layout after running:
```
data/genome_ids.txt      # your BV-BRC genome IDs
genomes_raw/  genomes/   # downloaded / contig-renamed FASTAs
fastani.out  ani_clusters_*.tsv/txt
prokka/  gff/            # annotations
panaroo_out/             # pangenome + core alignment
core_iqtree.treefile  core_fasttree.nwk
```

---

## 2. Download genomes from BV-BRC

### 2a. Get a list of genome IDs
Go to [BV-BRC](https://www.bv-brc.org/) → **Genomes** → search your taxon (e.g. *Klebsiella pneumoniae*).
Filter (recommended): **Genome Quality = Good**, **Genome Status = Complete/WGS**, host/country/date as needed.
Select genomes → **Download → IDs** (or copy the *Genome ID* column, e.g. `573.12345`) and save to `data/genome_ids.txt`, one per line.

*Optional — BV-BRC command-line tools:*
```bash
# Good-quality genomes for a species, IDs only
p3-all-genomes --eq genome_name,"Klebsiella pneumoniae" --eq genome_quality,Good --attr genome_id > data/genome_ids.txt
```
(Install: <https://www.bv-brc.org/docs/cli_tutorial/>. Remove any header line.)

### 2b. Download the FASTA files
Genomes are served from the BV-BRC FTP at `ftp://ftp.bvbrc.org/genomes/<ID>/<ID>.fna`.

```bash
bash scripts/01_download_genomes.sh data/genome_ids.txt genomes_raw
```

### 2c. Rename contigs
BV-BRC contig headers are long (`accn|NZ_xxx ...`), which breaks Prokka (≤20 chars) and can confuse downstream tools. Give every contig a short unique name:

```bash
mkdir -p genomes
for f in genomes_raw/*.fna; do
  b=$(basename "$f" .fna)
  seqkit replace -p '.*' -r "${b}_c{nr}" "$f" > "genomes/$b.fna"
done
```

Quick QC (sanity check size/N50 and drop outliers):
```bash
seqkit stats -a genomes/*.fna -T > genome_stats.tsv
```

---

## 3. Cluster genomes by ANI

Why: removes redundant/near-identical genomes and shows whether all your genomes are one species (≥95% ANI).

### 3a. All-vs-all ANI
```bash
ls genomes/*.fna > genome_list.txt
fastANI --ql genome_list.txt --rl genome_list.txt -t 8 -o fastani.out
```
Output columns: `query  reference  ANI  mapped_fragments  total_fragments`.
(fastANI doesn't report pairs below ~80% ANI.)

### 3b. Cluster
```bash
python scripts/02_cluster_ani.py fastani.out --threshold 95 --outprefix ani_clusters
```

| Threshold | Meaning |
|-----------|---------|
| 95%       | Species boundary: confirm all genomes are the same species, one cluster |
| 99–99.9%  | Dereplicate near-clonal genomes, keep one representative each |

Outputs:
- `ani_clusters_clusters.tsv` — genome, cluster, mean ANI, representative flag
- `ani_clusters_representatives.txt` — one genome per cluster, used in the next steps

**Which threshold should I use?** If you want a species-level tree, first run at 95% to check that your set is a single cluster (remove strays), then rerun at ~99.9% to dereplicate if you have hundreds of near-identical genomes. For outbreak-scale work, skip dereplication and use all genomes.

> Alternatives: [skani](https://github.com/bluenote-1577/skani) (much faster for thousands of genomes), [dRep](https://drep.readthedocs.io/), [pyani](https://github.com/widdowquinn/pyani).

---

## 4. Annotate with Prokka

Prokka produces the `.gff` files with embedded FASTA that Panaroo expects.

```bash
mkdir -p prokka gff
while read -r g; do
  prokka --outdir "prokka/$g" --prefix "$g" \
         --locustag "${g//./_}" \
         --kingdom Bacteria --cpus 8 --force \
         "genomes/$g.fna"
  cp "prokka/$g/$g.gff" gff/
done < ani_clusters_representatives.txt
```

Notes:
- `--locustag` must be **unique per genome** (otherwise gene IDs collide in Panaroo).
- Add `--genus Klebsiella --species pneumoniae` (or `--usegenus`) for a species-specific BLAST database.
- To run many genomes in parallel, use GNU parallel with `--cpus 1` per job:
  ```bash
  cat ani_clusters_representatives.txt | parallel -j 8 \
    'prokka --outdir prokka/{} --prefix {} --locustag {= s/\./_/g =} --cpus 1 --force genomes/{}.fna'
  ```
- Prokka is no longer actively developed; [Bakta](https://github.com/oschwengers/bakta) is a modern alternative whose GFF3 also works with Panaroo.

---

## 5. Pangenome analysis with Panaroo

```bash
panaroo -i gff/*.gff -o panaroo_out \
        --clean-mode strict \
        -a core --aligner mafft --core_threshold 0.98 \
        -t 8
```

| Option | Purpose |
|--------|---------|
| `--clean-mode strict` | Aggressive removal of likely annotation errors/contamination; use `moderate` for diverse sets or `sensitive` to keep rare genes |
| `-a core` | Build a core gene alignment |
| `--aligner mafft` | Alignment program (`mafft` is fast; `clustal` is an alternative) |
| `--core_threshold 0.98` | A gene is "core" if present in ≥98% of genomes |

Key outputs in `panaroo_out/`:
- `core_gene_alignment.aln` — concatenated core-gene alignment (**used for the tree**)
- `gene_presence_absence.csv` — the pangenome matrix (Roary-compatible)
- `summary_statistics.txt` — core / soft-core / shell / cloud gene counts
- `final_graph.gml` — pangenome graph (view in Cytoscape)

Check how many core genes you have:
```bash
cat panaroo_out/summary_statistics.txt
```
Very few core genes usually means a mixed-species set or poor assemblies: go back to Step 3 and tighten the ANI filter.

---

## 6. Build the core-genome tree

### Option A: IQ-TREE 3 (maximum likelihood, recommended)
```bash
iqtree3 -s panaroo_out/core_gene_alignment.aln \
        -m MFP -B 1000 --bnni -T AUTO \
        --prefix core_iqtree
```
- `-m MFP` — ModelFinder picks the best substitution model (slow on big alignments; use `-m GTR+G` to skip).
- `-B 1000 --bnni` — 1000 ultrafast bootstraps.
- Result: `core_iqtree.treefile` (Newick with support values), `core_iqtree.iqtree` (report).

**Large alignment? Use SNP-only input** (much faster, with ascertainment-bias correction):
```bash
snp-sites -c panaroo_out/core_gene_alignment.aln > core_snps.aln
iqtree3 -s core_snps.aln -m GTR+G+ASC -B 1000 --bnni -T AUTO --prefix core_snps_iqtree
```
> With `snp-sites -c` (ACGT-only sites) add the ascertainment correction, or branch lengths will be inflated. For exact correction use `-fconst` with the counts of constant sites (`snp-sites` → `iqtree -fconst A,C,G,T`).

### Option B: FastTree (quick draft, thousands of genomes)
```bash
FastTree -nt -gtr -gamma < panaroo_out/core_gene_alignment.aln > core_fasttree.nwk
```

| | IQ-TREE 3 | FastTree |
|---|---|---|
| Speed | Slower | Very fast |
| Accuracy | Best | Good approximation |
| Support values | UFBoot | Local (SH-like) |
| Use for | Publication tree | Exploration, very large datasets |

---

## 7. Visualise the tree

- **iTOL** (<https://itol.embl.de>): upload `core_iqtree.treefile`, add metadata (ANI cluster, country, host) as annotation files.
- **FigTree / Dendroscope** for quick desktop viewing.
- **R / ggtree:**
  ```r
  library(ggtree)
  tr <- read.tree("core_iqtree.treefile")
  ggtree(tr) + geom_tiplab(size = 2) + geom_treescale()
  ```
- Root with an outgroup or midpoint rooting (`phangorn::midpoint()` in R).
- Pair the tree with `gene_presence_absence.csv` using [Phandango](https://jameshadfield.github.io/phandango/) to display accessory-gene patterns alongside phylogeny.

---

## Run everything at once

```bash
bash scripts/run_pipeline.sh data/genome_ids.txt 8 95
#                             ids list             threads  ANI cutoff
```

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| Prokka: `contig name too long` | Rename contigs (step 2c) or use `--compliant` |
| Panaroo: duplicate gene IDs / missing sequences | Make sure `--locustag` is unique per genome; use Prokka GFFs with the `##FASTA` section |
| Very few core genes | Mixed species or low-quality assemblies. Re-check ANI (step 3), filter on genome quality/contig count |
| FTP download fails | Check ID format (`taxon.version`); rerun the script, since it skips completed files |
| IQ-TREE too slow | Use `snp-sites` input, fix model (`-m GTR+G`), or use FastTree |
| Out of memory in Panaroo | Dereplicate harder in Step 3 or use `--clean-mode moderate` and fewer threads |

## Citations
- **BV-BRC**: Olson et al., *Nucleic Acids Res* 2023
- **fastANI**: Jain et al., *Nat Commun* 2018
- **Prokka**: Seemann, *Bioinformatics* 2014
- **Panaroo**: Tonkin-Hill et al., *Genome Biol* 2020
- **IQ-TREE**: Minh et al., *Mol Biol Evol* 2020 (IQ-TREE 2); see the IQ-TREE 3 release for the newest citation
- **FastTree 2**: Price et al., *PLoS One* 2010
- **MAFFT**: Katoh & Standley, *Mol Biol Evol* 2013

## License
MIT
