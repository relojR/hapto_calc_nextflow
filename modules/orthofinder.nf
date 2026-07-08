process ORTHOFINDER {
    tag   "orthofinder_${proteomes.size()}_species"
    label 'process_high'

    publishDir "${params.outdir}/orthofinder", mode: 'copy'

    input:
    path proteomes, stageAs: 'input/*'

    output:
    path "Orthogroups.tsv", emit: orthogroups
    path "orthofinder_out", emit: results

    script:
    """
    orthofinder \\
        -f input \\
        -t ${task.cpus} \\
        -a ${task.cpus} \\
        -S ${params.search_program} \\
        ${params.orthofinder_args} \\
        -og \\
        -o orthofinder_out

    cp \$(find orthofinder_out -name 'Orthogroups.tsv' | head -n 1) Orthogroups.tsv
    """
}
