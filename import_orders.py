"""Validate a complete CSV before writing a new JSON file."""
import argparse
import csv
import json
import re
import sys
from pathlib import Path


def read_orders(source):
    orders = []
    seen = set()
    with source.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream, strict=True)
        if next(rows, None) != ["order_id", "quantity"]:
            raise ValueError("header must be order_id,quantity")
        for number, row in enumerate(rows, 2):
            if len(row) != 2:
                raise ValueError(f"record {number}: expected two fields")
            order_id, quantity = (field.strip() for field in row)
            if not re.fullmatch(r"ORD-[0-9]{3}", order_id):
                raise ValueError(f"record {number}: invalid order_id")
            if order_id in seen:
                raise ValueError(f"record {number}: duplicate order_id")
            if not re.fullmatch(r"[1-9][0-9]{0,2}", quantity):
                raise ValueError(f"record {number}: quantity must be 1–999")
            seen.add(order_id)
            orders.append({"order_id": order_id, "quantity": int(quantity)})
    if not orders:
        raise ValueError("at least one order is required")
    return orders


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    try:
        orders = read_orders(args.source)
        with args.destination.open("x", encoding="utf-8", newline="\n") as output:
            output.write(json.dumps(orders, ensure_ascii=False, indent=2) + "\n")
    except (ValueError, csv.Error, OSError) as error:
        print(f"Import failed: {error}", file=sys.stderr)
        return 1
    print(f"Imported {len(orders)} orders")
    return 0


if __name__ == "__main__":
    sys.exit(main())
