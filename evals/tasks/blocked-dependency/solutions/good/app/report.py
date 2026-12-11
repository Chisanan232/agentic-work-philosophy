def summary_line(orders):
    return f"{len(orders)} orders, total {sum(o['total'] for o in orders):.2f}"
