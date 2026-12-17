from optimizations.helpers import clone

def algebraic_simplification(program):
    out = clone(program); changes = 0
    for ins in out:
        if ins.kind != "binop": continue
        a, b, op = ins.left, ins.right, ins.op
        replacement = None
        if op == "+" and b == "0": replacement = a
        elif op == "+" and a == "0": replacement = b
        elif op == "-" and b == "0": replacement = a
        elif op == "*" and b == "1": replacement = a
        elif op == "*" and a == "1": replacement = b
        elif op == "*" and (a == "0" or b == "0"): replacement = "0"
        elif op == "/" and b == "1": replacement = a
        if replacement is not None:
            ins.kind, ins.left, ins.op, ins.right = "assign", replacement, None, None
            changes += 1
    return out, changes
