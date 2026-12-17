from optimizations.helpers import clone, number, is_barrier

def constant_propagation(program):
    out = clone(program); env = {}; changes = 0
    for ins in out:
        # Substitute operands before treating control-flow instructions as barriers.
        for field in ("left", "right"):
            value = getattr(ins, field)
            if value in env:
                setattr(ins, field, env[value]); changes += 1
        if is_barrier(ins):
            env.clear()
            continue
        if ins.dest:
            env.pop(ins.dest, None)
            if ins.kind == "assign" and number(ins.left) is not None:
                env[ins.dest] = ins.left
    return out, changes
