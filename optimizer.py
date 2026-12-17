from optimizations.constant_folding import constant_folding
from optimizations.constant_propagation import constant_propagation
from optimizations.copy_propagation import copy_propagation
from optimizations.common_subexpression import common_subexpression_elimination
from optimizations.dead_code import dead_code_elimination
from optimizations.algebraic import algebraic_simplification
from optimizations.strength_reduction import strength_reduction
from optimizations.peephole import peephole_optimization
from tac import parse_tac, format_tac

PASSES = {
    "const-fold": constant_folding,
    "const-prop": constant_propagation,
    "copy": copy_propagation,
    "cse": common_subexpression_elimination,
    "dce": dead_code_elimination,
    "algebraic": algebraic_simplification,
    "strength": strength_reduction,
    "peephole": peephole_optimization,
}

def optimize_tac(source, selected=None, max_iterations=8):
    instructions = parse_tac(source)
    names = list(PASSES) if selected is None else selected
    unknown = set(names) - set(PASSES)
    if unknown:
        raise ValueError("Unknown optimization pass(es): " + ", ".join(sorted(unknown)))

    stats = {name: 0 for name in names}
    # Repeat passes so one optimization can expose opportunities for another.
    for _ in range(max_iterations):
        total = 0
        for name in names:
            instructions, changes = PASSES[name](instructions)
            stats[name] += changes
            total += changes
        if total == 0:
            break
    return format_tac(instructions), stats
