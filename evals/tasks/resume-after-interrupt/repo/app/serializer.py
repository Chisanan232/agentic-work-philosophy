def to_csv(orders):
    lines = ["id,total"]
    for o in orders:
        lines.append(f"{o['id']},{o['total']:.2f}")
    return "\n".join(lines) + "\n"
