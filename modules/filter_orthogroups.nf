process FILTER_ORTHOGROUPS {
    tag   "filter_orthogroups"
    label 'process_low'

    publishDir "${params.outdir}/candidates", mode: 'copy'

    input:
    path orthogroups
    path classification

    output:
    path "candidate_orthogroups.csv", emit: csv
    path "candidate_orthogroups.tsv", emit: tsv

    script:
    """
    analyze_orthogroups.py \\
        --orthogroups ${orthogroups} \\
        --classification ${classification} \\
        --min-calc-frac ${params.min_calc_frac} \\
        --max-noncalc-frac ${params.max_noncalc_frac} \\
        --outdir .
    """
}
