#!/usr/bin/env python3
"""presence/absence filtering of orthogroups.

Build presence absence matrix from Orthofinder.tsv file Orthofinder output
"""
import argparse, os, sys
import pandas as pd


def parse_args():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--orthogroups", required=True,
                   help="OrthoFinder Orthogroups.tsv")
    p.add_argument("--classification", required=True,
                   help="CSV with columns: species_id,calcifying (yes/no)")
    p.add_argument("--min-calc-frac", type=float, default=4/7,
                   help="Min fraction of calcifying species present (default 4/7)")
    p.add_argument("--max-noncalc-frac", type=float, default=0.10,
                   help="Max fraction of non-calcifying species present (default 0.10)")
    p.add_argument("--outdir", default=".")
    p.add_argument("--prefix", default="candidate_orthogroups")
    return p.parse_args()


TRUE_VALUES = {"yes", "y", "true", "1", "calcifying"}


def load_classification(path):
    cls = pd.read_csv(path)
    cls.columns = [c.strip().lower() for c in cls.columns]
    if "species_id" not in cls.columns or "calcifying" not in cls.columns:
        sys.exit(f"ERROR: {path} must have columns 'species_id' and 'calcifying'")
    cls["species_id"] = cls["species_id"].astype(str).str.strip()
    flag = cls["calcifying"].astype(str).str.strip().str.lower()
    calcifying = cls.loc[flag.isin(TRUE_VALUES), "species_id"].tolist()
    non_calcifying = cls.loc[~flag.isin(TRUE_VALUES), "species_id"].tolist()
    return calcifying, non_calcifying


def build_presence(df, calcifying, non_calcifying):
    all_species = calcifying + non_calcifying
    missing = [s for s in all_species if s not in df.columns]
    if missing:
        sys.exit("ERROR: species_ids not found as columns in Orthogroups.tsv:\n  " +
                 "\n  ".join(missing))
    presence = df[all_species].notna().astype(int)
    presence.index = df["Orthogroup"]
    return presence


def main():
    args = parse_args()
    os.makedirs(args.outdir, exist_ok=True)

   
    calcifying, non_calcifying = load_classification(args.classification)
    n_calc, n_non = len(calcifying), len(non_calcifying)
    print(f"Calcifying species    : {n_calc}")
    print(f"Non-calcifying species: {n_non}")
    if n_calc == 0:
        sys.exit("ERROR: no calcifying species found")

    # presencee absence matrix
    print(f"Loading {args.orthogroups} ...")
    df = pd.read_csv(args.orthogroups, sep="\t")
    df.columns = [c.strip() for c in df.columns]
    if "Orthogroup" not in df.columns:
        sys.exit("ERROR: no 'Orthogroup' column")
    print(f"  {df.shape[0]:,} orthogroups x {df.shape[1]-1} species")

    presence = build_presence(df, calcifying, non_calcifying)
    calc_present = presence[calcifying].sum(axis=1)
    noncalc_present = presence[non_calcifying].sum(axis=1)
    calc_frac = calc_present / n_calc
    noncalc_frac = noncalc_present / n_non

    
    mask = (calc_frac >= args.min_calc_frac) & (noncalc_frac <= args.max_noncalc_frac)
    print(f"\nFilter: calc_frac >= {args.min_calc_frac:.4f} AND noncalc_frac <= {args.max_noncalc_frac:.4f}")
    print(f"  {int(mask.sum())} orthogroups pass")

    
    out = df.loc[mask.values, ["Orthogroup"]].copy()
    out = out.rename(columns={"Orthogroup": "orthogroup"})
    out["n_calc_present"]    = calc_present[mask.values].astype(int).values
    out["n_noncalc_present"] = noncalc_present[mask.values].astype(int).values
    out["calc_fraction"]     = calc_frac[mask.values].round(4).values
    out["noncalc_fraction"]  = noncalc_frac[mask.values].round(4).values
    out["calc_tier"]         = out["n_calc_present"].apply(lambda k: f"{int(k)}/{n_calc}")
    out["specificity"]       = (out["calc_fraction"] - out["noncalc_fraction"]).round(4)

    out = out.sort_values(["calc_fraction", "noncalc_fraction"],
                          ascending=[False, True]).reset_index(drop=True)

    print("\nTier breakdown:")
    print(out["calc_tier"].value_counts().sort_index().to_string())

    csv_path = os.path.join(args.outdir, f"{args.prefix}.csv")
    tsv_path = os.path.join(args.outdir, f"{args.prefix}.tsv")
    out.to_csv(csv_path, index=False)
    out.to_csv(tsv_path, sep="\t", index=False)
    print(f"\nWrote {len(out)} candidate orthogroups:")
    print(f"  {csv_path}")
    print(f"  {tsv_path}")


if __name__ == "__main__":
    main()
