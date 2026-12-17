# TAC Optimization Only

This project accepts **already-generated Three-Address Code (TAC)** and outputs optimized TAC.
It does not include a C parser, compiler frontend, code generator, GUI, or Docker setup.

## Requirements
- Python 3.10 or newer
- No external Python packages

## Run
```bash
python main.py input.tac
```

Choose optimization passes:
```bash
python main.py input.tac --passes const-fold,const-prop,copy,cse,dce
```

Choose output file:
```bash
python main.py input.tac -o optimized.tac
```

## Passes
- `const-fold`: evaluates constant arithmetic expressions
- `const-prop`: substitutes known numeric constants
- `copy`: substitutes simple variable copies
- `cse`: reuses repeated expressions within straight-line code
- `dce`: removes dead assignments using a conservative linear liveness scan
- `algebraic`: simplifies identities such as `x + 0` and `x * 1`
- `strength`: reserved safe no-op; shift-based lowering is not enabled in this TAC subset
- `peephole`: removes self-assignments and overwritten adjacent assignments

## Supported input
```text
x = 12
y = x
t1 = x + y
if x < y goto L1
ifFalse x goto L2
goto L3
L1:
return t1
```
Arithmetic operators: `+ - * / %`.
Conditional comparisons: `== != < <= > >=`.

## Scope and correctness notes
This is an educational, straight-line TAC optimizer. The initial passes treat labels,
branches and returns as optimization barriers. It does not build a control-flow graph,
perform global data-flow analysis, or optimize across branches/loops. Do not use this
as a production compiler optimizer without adding CFG-aware analyses and tests.


## Web interface (uses this Python optimizer)

The `web/` folder contains a dark, split-pane editor and terminal interface inspired by the supplied SQL compiler screenshot. The browser sends entered TAC to `server.py`, which calls the existing `optimizer.py` and optimization modules. The optimization logic remains in Python; there is no duplicate JavaScript optimizer.

### Run the website on Windows

1. Install Python 3.10 or newer.
2. Extract the project ZIP.
3. Open the project folder in File Explorer.
4. Click the address bar, type `cmd`, and press Enter.
5. Run:

   ```bash
   python server.py
   ```

6. Open **http://127.0.0.1:8000** in Chrome.
7. Keep the terminal window open while using the website. Press Ctrl+C to stop.

No external Python packages are required. The server listens only on your own
computer (localhost); it is not publicly hosted on the internet.


### One-click launch on Windows

Double-click `launch.bat` in the project folder. It starts the Python server
and opens the website in your default browser at http://127.0.0.1:8000.
Keep the terminal window open while using the website. Press Ctrl+C in that
window to stop the server.

If Windows cannot find Python, install Python 3.10+ and enable **Add Python
to PATH** during installation.
