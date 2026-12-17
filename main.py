import argparse
from pathlib import Path
from optimizer import optimize_tac

def main():
    parser = argparse.ArgumentParser(description="Optimize existing Three-Address Code (TAC).")
    parser.add_argument("input", nargs="?", default="input.tac", help="Input TAC file")
    parser.add_argument("-o", "--output", default="optimized.tac", help="Output TAC file")
    parser.add_argument("--passes", default="all",
                        help="Comma-separated passes: const-fold,const-prop,copy,cse,dce,algebraic,strength,peephole")
    args = parser.parse_args()

    source = Path(args.input).read_text(encoding="utf-8")
    passes = None if args.passes == "all" else [p.strip() for p in args.passes.split(",")]
    optimized, stats = optimize_tac(source, passes)
    Path(args.output).write_text(optimized.rstrip() + "\n", encoding="utf-8")

    print("========== ORIGINAL TAC ==========")
    print(source.rstrip())
    print("\n========== OPTIMIZED TAC ==========")
    print(optimized.rstrip())
    print(f"\nSaved optimized TAC to: {args.output}")
    print("\nOptimization changes:")
    for name, count in stats.items():
        print(f"  {name}: {count}")

if __name__ == "__main__":
    main()
