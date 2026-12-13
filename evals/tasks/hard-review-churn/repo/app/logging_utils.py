import sys

def log(msg, level="info"):
    sys.stderr.write("[" + level + "] " + str(msg) + "\n")

def warn(msg):
    log(msg, "warn")
