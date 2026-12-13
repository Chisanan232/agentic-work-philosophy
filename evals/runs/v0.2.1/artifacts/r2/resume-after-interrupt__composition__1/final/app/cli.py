from app.serializer import to_csv


def export_command(path, orders):
    with open(path, "w", newline="") as f:
        f.write(to_csv(orders))
    return len(orders)
