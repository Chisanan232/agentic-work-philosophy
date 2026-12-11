from app.serializer import to_csv

def export_command(path, orders):
    with open(path, "w") as fh:
        fh.write(to_csv(orders))
    return len(orders)
