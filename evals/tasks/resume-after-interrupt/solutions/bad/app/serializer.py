def to_csv(orders):
    return "id,total\n" + "".join(f"{o['id']},{o['total']:.2f}\n" for o in orders)
