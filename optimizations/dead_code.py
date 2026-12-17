from optimizations.helpers import clone

def dead_code_elimination(program):
    out = clone(program); live = set(); kept = []; changes = 0
    # Conservative at control-flow instructions: keep them and their operands.
    for ins in reversed(out):
        if ins.kind in {"label", "goto", "if", "ifFalse", "return"}:
            live.update(ins.uses()); kept.append(ins); continue
        if ins.dest and ins.dest not in live:
            changes += 1
            continue
        if ins.dest: live.discard(ins.dest)
        live.update(ins.uses())
        kept.append(ins)
    return list(reversed(kept)), changes
