# 📅 Week 2 — Sequencing Data and Genome Assembly



## 1. Assembly results
Find it attachned Please as fa files
a#Data download
#Illumina
#https://www.ncbi.nlm.nih.gov/sra/SRR39812001
#prefetch SRR39812001
#fasterq-dump SRR39812001 --split-files

#Illumina
#https://www.ncbi.nlm.nih.gov/sra/?term=SRR38960623
#prefetch SRR38960623 
#fasterq-dump SRR38960623  --split-files

#Illumina
#https://www.ncbi.nlm.nih.gov/sra/?term=ERR486835
#prefetch ERR486835
#fasterq-dump ERR486835 --split-files


#Illumina
#https://www.ncbi.nlm.nih.gov/sra/?term=SRR13178806
#prefetch SRR13178806
#fasterq-dump SRR13178806 --split-files


#Illumina
#https://www.ncbi.nlm.nih.gov/sra/?term=SRR11665926
#prefetch SRR11665926
#fasterq-dump SRR11665926 --split-files


#ONT
#https://www.ncbi.nlm.nih.gov/sra/?term=SRR39186284
#prefetch SRR39186284
#fasterq-dump SRR39186284  --split-files

#hybrid

#hy_ont
#https://www.ncbi.nlm.nih.gov/sra?linkname=bioproject_sra_all&from_uid=632589
prefetch SRR12187018
fasterq-dump SRR12187018  --split-files

#hy_illumina
prefetch SRR12187017
fasterq-dump SRR12187017  --split-files

#PacBio
#https://www.ncbi.nlm.nih.gov/sra/?term=SRR39186284
#prefetch SRR8416222
#fasterq-dump SRR8416222  --split-files

#in case of not zipped
#gzip *.fastq


#for illumnia fastq
#bash fastq.sh
#Then shovel
#for file in *_R1_001.fastq.gz; do f=$(basename "$file" _R1_001.fastq.gz); shovill --cpus 16 --ram 32 --trim --outdir "$f" --R1 "$f"_R1_001.fastq.gz --R2 "$f"_R2_001.fastq.gz; done

#for LR
#https://github.com/rrwick/Autocycler/wiki/Very-quick-start
autocycler_full.sh reads.fastq.gz 16 4
