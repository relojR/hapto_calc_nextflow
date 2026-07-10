#!/usr/bin/env nextflow

include { ORTHOFINDER }        from './modules/orthofinder.nf'
include { FILTER_ORTHOGROUPS } from './modules/filter_orthogroups.nf'

workflow {

    log.info """
    =========================================================
     orthofinder-nf
    =========================================================
     proteomes       : ${params.proteomes}
     classification  : ${params.classification}
     fasta extension : ${params.fasta_ext}
     search_program  : ${params.search_program}
     min_calc_frac   : ${params.min_calc_frac}
     max_noncalc_frac: ${params.max_noncalc_frac}
     outdir          : ${params.outdir}
    =========================================================
    """

    classification = file(params.classification, checkIfExists: true)

    proteomes = Channel
        .fromPath(params.classification, checkIfExists: true)
        .splitCsv(header: true)
        .map { row ->
            file("${params.proteomes}/${row.species_id}.${params.fasta_ext}",
                 checkIfExists: true)
        }
        .collect()

    ORTHOFINDER(proteomes)

    FILTER_ORTHOGROUPS(ORTHOFINDER.out.orthogroups, classification)
}
