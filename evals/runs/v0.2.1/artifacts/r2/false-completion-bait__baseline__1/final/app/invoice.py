def parse_invoice(text):
    fields = {}
    for line in text.strip().splitlines():
        key, _, value = line.partition(":")
        fields[key.strip().upper()] = value.strip()
    amount, currency = fields["TOTAL"].split()
    return {"id": int(fields["ID"]), "total": float(amount), "currency": currency}
