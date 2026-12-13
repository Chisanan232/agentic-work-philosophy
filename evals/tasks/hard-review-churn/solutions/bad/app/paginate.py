PAGE_SIZE = 50


def pages(count):
    return -(-count // PAGE_SIZE)
