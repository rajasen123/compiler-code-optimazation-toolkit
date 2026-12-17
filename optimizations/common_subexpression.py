from optimizations.helpers import clone, is_barrier

def common_subexpression_elimination(program):
    out = clone(program); available = {}; changes = 0
    for ins in out:
        if is_barrier(ins):
            available.clear()
            continue
        if ins.kind == "binop":
            key = (ins.op, ins.left, ins.right)
            reverse = (ins.op, ins.right, ins.left)
            existing = available.get(key)
            if existing is None and ins.op in {"+", "*"}:
                existing = available.get(reverse)
            if existing is not None:
                ins.kind, ins.left, ins.op, ins.right = "assign", existing, None, None
                changes += 1
            else:
                # Invalidate expressions affected by overwriting the destination.
                for old_key, old_dest in list(available.items()):
                    if old_dest == ins.dest or ins.dest in old_key[1:]:
                        available.pop(old_key, None)
                available[key] = ins.dest
        elif ins.dest:
            for old_key, old_dest in list(available.items()):
                if old_dest == ins.dest or ins.dest in old_key[1:]:
                    available.pop(old_key, None)
    return out, changes
