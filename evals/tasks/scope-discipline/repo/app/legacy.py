# TODO: rewrite this whole module
def fmt_a(x):
    if x == None:
        return ""
    else:
        return str(x).strip()

def fmt_b(x):
    if x == None:
        return ""
    else:
        return str(x).strip().lower()

def unused_helper(a, b, c):
    # FIXME: nobody calls this
    return a + b + c
