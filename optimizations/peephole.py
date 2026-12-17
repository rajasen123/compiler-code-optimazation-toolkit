from optimizations.helpers import clone

def peephole_optimization(program):
    out = clone(program); result = []; changes = 0
    for ins in out:
        if ins.kind == "assign" and ins.dest == ins.left:
            changes += 1; continue
        if result and ins.kind == "assign" and result[-1].kind == "assign":
            previous = result[-1]
            if previous.dest == ins.dest:
                result[-1] = ins; changes += 1; continue
        result.append(ins)
    return result, changes
