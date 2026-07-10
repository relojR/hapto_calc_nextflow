#!/bin/bash
#SBATCH --job-name=ofnf
#SBATCH --partition=CPU
#SBATCH --account=cs
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --time=3-00:00:00
#SBATCH --output=%x-%j.log

module load anaconda3/2023.09
source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate /home/reloj001/haptophyte_calc/conda/envs/orthofinder-nf
export NXF_OFFLINE=true

cd /data/users/reloj001/orthofinder-nf
nextflow run . -profile slurm \
    -w /scratch/reloj001/nf_work \
    --proteomes /data/users/reloj001/proteins \
    --outdir /data/users/reloj001/results \
    --partition CPU --account cs \
    -resume
