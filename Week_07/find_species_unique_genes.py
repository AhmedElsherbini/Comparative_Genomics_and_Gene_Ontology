#!/usr/bin/env python3
"""
Find genes unique to either of two species in a gene presence/absence CSV.

Default interpretation:
  - A gene is present in a species if it occurs in at least one isolate
    belonging to that species.
  - A gene is species-specific if it is present in one species and absent
    from every isolate of the other species.

Example for the supplied file:
  python find_species_unique_genes.py gene_presence_absence.csv \
      --group-a-prefix Species_a --group-b-prefix Species_b

Requires:
  pip install pandas
"""

import argparse
from pathlib import Path
import sys

import pandas as pd


def is_present(value):
    """Return True if a sample cell contains a gene/locus tag."""
    if pd.isna(value):
        return False
    value = str(value).strip()
    return value.lower() not in {"", "nan", "none", "na", "n/a", "-"}


def find_sample_columns(columns, prefix=None, explicit_columns=None):
    """Find sample columns using either an explicit list or a column prefix."""
    if explicit_columns:
        selected = [x.strip() for x in explicit_columns.split(",") if x.strip()]
        missing = [x for x in selected if x not in columns]
        if missing:
            raise ValueError(f"These requested sample columns were not found: {missing}")
        return selected

    if not prefix:
        raise ValueError("Provide a group prefix or an explicit list of sample columns.")

    return [
        col for col in columns
        if str(col).lower().startswith(prefix.lower())
    ]


def main():
    parser = argparse.ArgumentParser(
        description="Extract genes present in Species A but absent from B, and vice versa."
    )
    parser.add_argument("input_csv", help="Input gene_presence_absence CSV file")
    parser.add_argument("--group-a-prefix", default="Species_a",
                        help="Prefix identifying Species A sample columns (default: Species_a)")
    parser.add_argument("--group-b-prefix", default="Species_b",
                        help="Prefix identifying Species B sample columns (default: Species_b)")
    parser.add_argument("--group-a-cols", default=None,
                        help="Optional comma-separated explicit Species A sample column names")
    parser.add_argument("--group-b-cols", default=None,
                        help="Optional comma-separated explicit Species B sample column names")
    parser.add_argument("--outdir", default="species_unique_genes",
                        help="Output directory (default: species_unique_genes)")
    args = parser.parse_args()

    input_path = Path(args.input_csv)
    if not input_path.is_file():
        sys.exit(f"ERROR: Input file not found: {input_path}")

    # Keep gene IDs as strings and interpret empty cells as missing.
    df = pd.read_csv(input_path, dtype=str, low_memory=False)
    df.columns = [str(c).strip() for c in df.columns]

    if "Gene" not in df.columns:
        sys.exit("ERROR: Could not find a 'Gene' column in the input CSV.")

    try:
        a_cols = find_sample_columns(
            df.columns, args.group_a_prefix, args.group_a_cols
        )
        b_cols = find_sample_columns(
            df.columns, args.group_b_prefix, args.group_b_cols
        )
    except ValueError as exc:
        sys.exit(f"ERROR: {exc}")

    if not a_cols or not b_cols:
        sys.exit(
            "ERROR: No sample columns found for one or both groups. "
            "Check the column names or provide --group-a-cols and --group-b-cols."
        )

    overlap = set(a_cols) & set(b_cols)
    if overlap:
        sys.exit(f"ERROR: Sample columns assigned to both groups: {sorted(overlap)}")

    # A gene is present in a group if at least one isolate has a non-empty cell.
    a_presence = df[a_cols].apply(lambda col: col.map(is_present))
    b_presence = df[b_cols].apply(lambda col: col.map(is_present))

    present_a = a_presence.any(axis=1)
    present_b = b_presence.any(axis=1)

    unique_a = df.loc[present_a & ~present_b].copy()
    unique_b = df.loc[present_b & ~present_a].copy()

    # Add transparent summary columns to the output.
    def add_group_details(result, group_presence, sample_columns, label):
        result[f"{label}_isolates_with_gene"] = group_presence.loc[result.index].apply(
            lambda row: ";".join(row.index[row].tolist()), axis=1
        )
        result[f"{label}_n_isolates_present"] = group_presence.loc[result.index].sum(axis=1)
        result[f"{label}_total_isolates"] = len(sample_columns)
        return result

    unique_a = add_group_details(unique_a, a_presence, a_cols, "Species_A")
    unique_a["Absent_from"] = "Species_B"

    unique_b = add_group_details(unique_b, b_presence, b_cols, "Species_B")
    unique_b["Absent_from"] = "Species_A"

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    file_a = outdir / "Species_A_unique_genes.csv"
    file_b = outdir / "Species_B_unique_genes.csv"
    file_summary = outdir / "unique_gene_summary.txt"

    unique_a.to_csv(file_a, index=False)
    unique_b.to_csv(file_b, index=False)

    with file_summary.open("w", encoding="utf-8") as handle:
        handle.write("SPECIES-SPECIFIC GENE SUMMARY\n")
        handle.write("============================\n\n")
        handle.write(f"Input file: {input_path}\n")
        handle.write(f"Species A samples ({len(a_cols)}): {', '.join(a_cols)}\n")
        handle.write(f"Species B samples ({len(b_cols)}): {', '.join(b_cols)}\n\n")
        handle.write(f"Genes unique to Species A: {len(unique_a)}\n")
        handle.write(f"Genes unique to Species B: {len(unique_b)}\n")
        handle.write(f"Total species-specific genes: {len(unique_a) + len(unique_b)}\n\n")
        handle.write(
            "Definition: present in at least one isolate of one group and "
            "absent from all isolates of the other group.\n"
        )

    print("\nAnalysis completed.")
    print(f"Species A samples: {len(a_cols)}")
    print(f"Species B samples: {len(b_cols)}")
    print(f"Genes unique to Species A: {len(unique_a)}")
    print(f"Genes unique to Species B: {len(unique_b)}")
    print(f"\nResults saved in: {outdir.resolve()}")
    print(f"  - {file_a.name}")
    print(f"  - {file_b.name}")
    print(f"  - {file_summary.name}")


if __name__ == "__main__":
    main()
