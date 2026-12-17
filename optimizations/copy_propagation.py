from optimizations.helpers import clone, is_barrier, is_var

def copy_propagation(program):
    out = clone(program); copies = {}; changes = 0
    for ins in out:
        for field in ("left", "right"):
            value = getattr(ins, field)
            visited = set()
            while value in copies and value not in visited:
                visited.add(value); value = copies[value]
            if value != getattr(ins, field):
                setattr(ins, field, value); changes += 1
        if is_barrier(ins):
            copies.clear()
            continue
        if ins.dest:
            copies.pop(ins.dest, None)
            if ins.kind == "assign" and is_var(ins.left):
                copies[ins.dest] = ins.left
    return out, changes
