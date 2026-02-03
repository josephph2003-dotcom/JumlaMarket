#!/usr/bin/env python3
"""Compare product lists between old and new Excel files.

Example:
  python compare_products.py \
    --old old.xlsx --new new.xlsx --output matched.xlsx \
    --old-name-col "اسم المنتج" --old-price-col "السعر" --old-qty-col "العدد" \
    --new-name-col "اسم المنتج" --new-price-col "السعر"
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Optional

import pandas as pd


def normalize_text(value: Optional[str]) -> str:
    if value is None:
        return ""
    text = str(value).strip().lower()
    text = re.sub(r"\s+", " ", text)
    return text


def read_excel(path: Path) -> pd.DataFrame:
    return pd.read_excel(path)


def build_lookup(df: pd.DataFrame, name_col: str, price_col: str) -> pd.DataFrame:
    lookup = df[[name_col, price_col]].copy()
    lookup["_normalized_name"] = lookup[name_col].apply(normalize_text)
    lookup = lookup.dropna(subset=["_normalized_name"])
    lookup = lookup.drop_duplicates(subset=["_normalized_name"], keep="last")
    return lookup.set_index("_normalized_name")


def main() -> None:
    parser = argparse.ArgumentParser(description="Match products from old Excel against new Excel.")
    parser.add_argument("--old", required=True, type=Path, help="Path to old Excel file.")
    parser.add_argument("--new", required=True, type=Path, help="Path to new Excel file.")
    parser.add_argument("--output", required=True, type=Path, help="Output Excel file path.")
    parser.add_argument("--old-name-col", default="name", help="Column name for product name in old file.")
    parser.add_argument("--old-price-col", default="price", help="Column name for price in old file.")
    parser.add_argument("--old-qty-col", default="quantity", help="Column name for quantity in old file.")
    parser.add_argument("--new-name-col", default="name", help="Column name for product name in new file.")
    parser.add_argument("--new-price-col", default="price", help="Column name for price in new file.")
    args = parser.parse_args()

    old_df = read_excel(args.old)
    new_df = read_excel(args.new)

    missing_old_cols = [
        col
        for col in [args.old_name_col, args.old_price_col, args.old_qty_col]
        if col not in old_df.columns
    ]
    if missing_old_cols:
        raise ValueError(f"Missing columns in old file: {', '.join(missing_old_cols)}")

    missing_new_cols = [
        col for col in [args.new_name_col, args.new_price_col] if col not in new_df.columns
    ]
    if missing_new_cols:
        raise ValueError(f"Missing columns in new file: {', '.join(missing_new_cols)}")

    lookup = build_lookup(new_df, args.new_name_col, args.new_price_col)

    result = old_df.copy()
    result["_normalized_name"] = result[args.old_name_col].apply(normalize_text)

    matched = result["_normalized_name"].map(lookup[args.new_price_col])
    matched_name = result["_normalized_name"].map(lookup[args.new_name_col])

    result["new_price"] = matched
    result["matched_new_name"] = matched_name
    result["match_status"] = result["new_price"].apply(
        lambda value: "matched" if pd.notna(value) else "not_found"
    )

    result = result.drop(columns=["_normalized_name"])

    output_path = args.output
    output_path.parent.mkdir(parents=True, exist_ok=True)
    result.to_excel(output_path, index=False)


if __name__ == "__main__":
    main()
