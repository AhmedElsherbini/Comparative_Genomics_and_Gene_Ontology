#!/usr/bin/env python3

import argparse
import json
import sys
import colorsys

from pathlib import Path
from html import escape

import geneviewer as gv


# ============================================================
# GENERATE A UNIQUE COLOR FOR EVERY GENE
# ============================================================

def generate_unique_colors(number_of_genes):

    colors = {}

    # Golden angle gives well-distributed hues
    golden_angle = 137.508

    for i in range(number_of_genes):

        hue = (i * golden_angle) % 360

        # Convert HSV to RGB
        rgb = colorsys.hsv_to_rgb(
            hue / 360,
            0.70,
            0.90
        )

        # Convert RGB to HEX
        hex_color = "#{:02X}{:02X}{:02X}".format(
            int(rgb[0] * 255),
            int(rgb[1] * 255),
            int(rgb[2] * 255)
        )

        colors[f"gene_{i + 1}"] = hex_color

    return colors


# ============================================================
# MAIN FUNCTION
# ============================================================

def main():

    parser = argparse.ArgumentParser(
        description="Visualize GenBank files using geneviewer. "
                    "Every gene receives a unique color and the "
                    "legend displays protein names."
    )

    parser.add_argument(
        "-i", "--input",
        required=True,
        help="Input GenBank file (.gbk)"
    )

    parser.add_argument(
        "-o", "--output",
        default="geneviewer_output.html",
        help="Output HTML file"
    )

    parser.add_argument(
        "--height",
        default="350px",
        help="Chart height (default: 350px)"
    )

    parser.add_argument(
        "--width",
        default="100%",
        help="Chart width (default: 100%%)"
    )

    parser.add_argument(
        "--title",
        default="Gene cluster visualization",
        help="Figure title"
    )

    args = parser.parse_args()

    gbk_file = Path(args.input)

    if not gbk_file.exists():
        parser.error(f"Input file does not exist: {gbk_file}")

    print("\n======================================")
    print("       GENEVIEWER VISUALIZATION")
    print("======================================")

    # --------------------------------------------------------
    # 1. Read GenBank file
    # --------------------------------------------------------

    print("\n[1/5] Reading GenBank file...")

    gbk = gv.read_gbk(str(gbk_file))

    # --------------------------------------------------------
    # 2. Extract CDS features
    # --------------------------------------------------------

    print("[2/5] Extracting CDS features...")

    df = gv.gbk_features_to_df(
        gbk,
        feature="CDS",
        keys=[
            "gene",
            "product",
            "gene_kind",
            "region",
            "locus_tag",
            "protein_id"
        ],
        process_region=True
    )

    if df.empty:
        sys.exit("ERROR: No CDS features were found.")

    print(f"      Number of CDS features: {len(df)}")

    print("\n      Available columns:")
    print("     ", df.columns.tolist())

    # --------------------------------------------------------
    # 3. Prepare gene information
    # --------------------------------------------------------

    print("\n[3/5] Preparing gene information...")

    # --------------------------------------------------------
    # Gene names for labels displayed on the chart
    # --------------------------------------------------------

    if "gene" in df.columns:
        df["name"] = df["gene"]
    else:
        df["name"] = None

    # Use locus_tag if gene name is missing
    if "locus_tag" in df.columns:
        df["name"] = df["name"].fillna(df["locus_tag"])

    # Use protein_id if locus_tag is also missing
    if "protein_id" in df.columns:
        df["name"] = df["name"].fillna(df["protein_id"])

    df["name"] = df["name"].fillna("Unknown")

    # --------------------------------------------------------
    # Protein names for the legend
    # --------------------------------------------------------

    if "product" in df.columns:
        df["protein_name"] = (
            df["product"].fillna("Unknown protein")
        )
    else:
        df["protein_name"] = "Unknown protein"

    # Locus tags
    if "locus_tag" in df.columns:
        df["locus_tag"] = (
            df["locus_tag"].fillna("No locus tag")
        )
    else:
        df["locus_tag"] = "No locus tag"

    # --------------------------------------------------------
    # Create readable legend entries
    # Protein name + locus tag + CDS number
    # --------------------------------------------------------

    df["legend_name"] = [
        f"{protein} [{locus}] (CDS {i + 1})"
        for i, (protein, locus) in enumerate(
            zip(
                df["protein_name"],
                df["locus_tag"]
            )
        )
    ]

    # --------------------------------------------------------
    # Check required columns
    # --------------------------------------------------------

    required_columns = [
        "name",
        "start",
        "end",
        "strand"
    ]

    missing = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing:
        sys.exit(
            f"ERROR: Missing columns: {missing}\n"
            f"Available columns: {df.columns.tolist()}"
        )

    # --------------------------------------------------------
    # Remove features without coordinates
    # --------------------------------------------------------

    df = df.dropna(
        subset=["start", "end"]
    ).copy()

    df["start"] = df["start"].astype(int)
    df["end"] = df["end"].astype(int)

    # Reset index
    df = df.reset_index(drop=True)

    # --------------------------------------------------------
    # Assign a unique color group to every gene
    # --------------------------------------------------------

    df["gene_id"] = [
        f"gene_{i + 1}"
        for i in range(len(df))
    ]

    # Generate unique colors
    base_colors = generate_unique_colors(len(df))

    # --------------------------------------------------------
    # Use protein name as the legend category
    # --------------------------------------------------------

    df["color_group"] = [
        f"{protein} [{locus}] (CDS {i + 1})"
        for i, (protein, locus) in enumerate(
            zip(
                df["protein_name"],
                df["locus_tag"]
            )
        )
    ]

    # Map unique colors to protein legend names
    COLORS = {
        df.loc[i, "color_group"]: base_colors[f"gene_{i + 1}"]
        for i in range(len(df))
    }

    # --------------------------------------------------------
    # Select columns for plotting
    # --------------------------------------------------------

    df = df[
        [
            "name",
            "strand",
            "start",
            "end",
            "color_group"
        ]
    ].copy()

    print(f"\n      Genes assigned unique colors: {len(df)}")

    print("\n      Gene-color assignments:")

    for gene_name, group in zip(
        df["name"],
        df["color_group"]
    ):

        print(
            f"      {gene_name:<25} "
            f"{COLORS[group]}"
        )

    # --------------------------------------------------------
    # 4. Create geneviewer chart
    # --------------------------------------------------------

    print("\n[4/5] Creating geneviewer chart...")

    chart = gv.GC(
        df,
        group="color_group",
        strand="strand",
        width=args.width,
        height=args.height
    )

    chart = (
        chart

        # Gene labels
        .labels(
            label="name",
            size=15,
            font_size="20px",
            font_weight="bold"
        )

        # Gene arrow appearance
        .genes(
            marker="boxarrow",
            marker_size="large"
        )

        # Individual colors
        .color(
            custom_colors=COLORS
        )

        # Protein legend
        .legend(
            group="color_group",
            position="bottom",
            orientation="vertical",
            legend_text_options={
                "fontSize": "12px"
            }
        )

        # Scale bar
        .scale_bar(
            title="1 kb",
            scale_bar_unit=1000
        )

        # Figure title
        .title(
            args.title
        )
    )

    # --------------------------------------------------------
    # 5. Export HTML
    # --------------------------------------------------------

    print("\n[5/5] Exporting HTML visualization...")

    spec = chart.to_spec()

    output_file = Path(args.output)

    # Create output directory if necessary
    output_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    html = f"""<!DOCTYPE html>

<html lang="en">

<head>

<meta charset="UTF-8">

<meta name="viewport"
content="width=device-width, initial-scale=1.0">

<title>{escape(args.title)}</title>

<style>

body {{
    font-family: Arial, sans-serif;
    margin: 20px;
    background-color: white;
}}

h2 {{
    text-align: center;
}}

#chart {{
    width: 100%;
    min-height: 350px;
}}

</style>

</head>

<body>

<h2>{escape(args.title)}</h2>

<div id="chart"></div>

<script src="https://cdn.jsdelivr.net/npm/geneviewer-js@0.3/dist/geneviewer.min.js"></script>

<script>

const spec = {json.dumps(spec, ensure_ascii=False)};

geneviewer.newChart("#chart", spec);

</script>

</body>

</html>
"""

    output_file.write_text(
        html,
        encoding="utf-8"
    )

    # --------------------------------------------------------
    # Summary
    # --------------------------------------------------------

    print("\n======================================")
    print("       SUCCESS!")
    print("======================================")

    print(f"\nInput file : {gbk_file}")
    print(f"Output file: {output_file.resolve()}")

    print(f"\nTotal genes: {len(df)}")
    print("Each gene has its own unique color.")
    print("Legend displays protein product + locus tag.")

    print("\nOpen the HTML file using:")

    print(f"firefox '{output_file.resolve()}'")


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":
    main()
