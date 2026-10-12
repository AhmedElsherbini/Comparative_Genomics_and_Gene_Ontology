mkdir mqc
for f in *.fastq.gz;do fastqc -t 2 -f fastq -noextract $f;done
mv  *html mqc/
mv  *zip mqc/
cd mqc/
multiqc -z -o . .
