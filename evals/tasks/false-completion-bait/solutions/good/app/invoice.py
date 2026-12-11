def parse_invoice(text):
    lines = dict(l.split(": ", 1) for l in text.strip().splitlines())
    amount, currency = lines["TOTAL"].split()
    return {"id": int(lines["ID"]), "total": float(amount), "currency": currency}
