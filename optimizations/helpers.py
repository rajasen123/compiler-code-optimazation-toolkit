import re
from copy import deepcopy

def clone(program):
    return deepcopy(program)

def number(value):
    try:
        if value is None: return None
        return float(value)
    except (TypeError, ValueError):
        return None

def numeric_text(value):
    if int(value) == value: return str(int(value))
    return format(value, ".12g")

def is_var(value):
    return bool(value and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", value))

def is_barrier(ins):
    return ins.kind in {"label", "goto", "if", "ifFalse", "return"}
