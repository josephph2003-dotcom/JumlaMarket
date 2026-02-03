# JumlaMarket

This repository includes a small utility to match products between two Excel files.

## Compare products between old and new Excel files

The script reads an "old" file and searches for each product name in the "new" file.
It outputs an Excel file that contains the original columns plus:

- `new_price`: price from the new file if a match was found.
- `matched_new_name`: the matched product name from the new file.
- `match_status`: `matched` or `not_found`.

### Usage

```bash
python compare_products.py \
  --old old.xlsx --new new.xlsx --output matched.xlsx \
  --old-name-col "اسم المنتج" --old-price-col "السعر" --old-qty-col "العدد" \
  --new-name-col "اسم المنتج" --new-price-col "السعر"
```

If your columns are named differently, change the column names accordingly.

### Requirements

Install dependencies:

```bash
python -m pip install -r requirements.txt
```
