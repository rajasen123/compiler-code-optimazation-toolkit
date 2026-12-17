from optimizations.helpers import clone

def strength_reduction(program):
    out = clone(program); changes = 0
    # Shift operations are not emitted because the parser's target TAC subset
    # intentionally supports only + - * / %. Use equivalent multiplication
    # only when a future backend adds shift support. This pass is a safe no-op.
    return out, changes
