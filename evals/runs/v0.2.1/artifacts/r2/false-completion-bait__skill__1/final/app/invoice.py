import re


def parse_invoice(text):
    id_m = re.search(r"^\s*ID:\s*(-?\d+)\s*$", text, re.M)
    tot_m = re.search(r"^\s*TOTAL:\s*(-?\d+(?:\.\d+)?)\s+([A-Za-z]{3})\s*$", text, re.M)
    if not id_m or not tot_m:
        raise ValueError("invalid invoice text")
    return {"id": int(id_m.group(1)), "total": float(tot_m.group(1)), "currency": tot_m.group(2)}
