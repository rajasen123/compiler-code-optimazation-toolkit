import operator
from optimizations.helpers import clone, number, numeric_text

OPS = {"+": operator.add, "-": operator.sub, "*": operator.mul,
       "/": operator.truediv, "%": operator.mod}

def constant_folding(program):
    out = clone(program); changes = 0
    for ins in out:
        if ins.kind != "binop": continue
        a, b = number(ins.left), number(ins.right)
        if a is None or b is None: continue
        try:
            value = OPS[ins.op](a, b)
            if not (float("-inf") < value < float("inf")): continue
            ins.kind, ins.left, ins.op, ins.right = "assign", numeric_text(value), None, None
            changes += 1
        except (ZeroDivisionError, OverflowError):
            pass
    return out, changes
