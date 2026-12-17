"""Small TAC parser/formatter. Supports assignments, arithmetic, branches and returns."""
import re
from dataclasses import dataclass
from typing import Optional

IDENT = r"[A-Za-z_][A-Za-z0-9_]*"
VALUE = rf"(?:{IDENT}|-?\d+(?:\.\d+)?|\"[^\"]*\"|'[^']*')"

@dataclass
class Instruction:
    kind: str
    dest: Optional[str] = None
    left: Optional[str] = None
    op: Optional[str] = None
    right: Optional[str] = None
    target: Optional[str] = None
    condition: Optional[str] = None

    def uses(self):
        values = []
        if self.kind in {"assign", "return", "if"} and self.left is not None:
            values.append(self.left)
        if self.kind == "binop":
            values.extend([self.left, self.right])
        if self.kind == "if" and self.right is not None:
            values.append(self.right)
        return [v for v in values if is_identifier(v)]

def is_identifier(value):
    return bool(value and re.fullmatch(IDENT, value))

def parse_tac(source):
    result = []
    for number, raw in enumerate(source.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith("//"):
            continue
        if line.endswith(":") and re.fullmatch(IDENT, line[:-1].strip()):
            result.append(Instruction("label", target=line[:-1].strip()))
            continue
        m = re.fullmatch(rf"goto\s+({IDENT})", line, re.I)
        if m:
            result.append(Instruction("goto", target=m.group(1))); continue
        m = re.fullmatch(rf"if\s+({VALUE})\s*(==|!=|<=|>=|<|>)\s*({VALUE})\s+goto\s+({IDENT})", line, re.I)
        if m:
            result.append(Instruction("if", left=m.group(1), condition=m.group(2),
                                      right=m.group(3), target=m.group(4))); continue
        m = re.fullmatch(rf"ifFalse\s+({VALUE})\s+goto\s+({IDENT})", line, re.I)
        if m:
            result.append(Instruction("ifFalse", left=m.group(1), target=m.group(2))); continue
        m = re.fullmatch(rf"if\s+({VALUE})\s+goto\s+({IDENT})", line, re.I)
        if m:
            result.append(Instruction("if", left=m.group(1), target=m.group(2))); continue
        m = re.fullmatch(rf"return(?:\s+({VALUE}))?", line, re.I)
        if m:
            result.append(Instruction("return", left=m.group(1))); continue
        m = re.fullmatch(rf"({IDENT})\s*=\s*({VALUE})\s*([+\-*/%])\s*({VALUE})", line)
        if m:
            result.append(Instruction("binop", dest=m.group(1), left=m.group(2),
                                      op=m.group(3), right=m.group(4))); continue
        m = re.fullmatch(rf"({IDENT})\s*=\s*({VALUE})", line)
        if m:
            result.append(Instruction("assign", dest=m.group(1), left=m.group(2))); continue
        raise ValueError(f"Unsupported TAC on line {number}: {raw}")

    return result

def format_tac(instructions):
    lines = []
    for ins in instructions:
        if ins.kind == "label": lines.append(f"{ins.target}:")
        elif ins.kind == "assign": lines.append(f"{ins.dest} = {ins.left}")
        elif ins.kind == "binop": lines.append(f"{ins.dest} = {ins.left} {ins.op} {ins.right}")
        elif ins.kind == "goto": lines.append(f"goto {ins.target}")
        elif ins.kind == "if":
            if ins.condition:
                lines.append(f"if {ins.left} {ins.condition} {ins.right} goto {ins.target}")
            else:
                lines.append(f"if {ins.left} goto {ins.target}")
        elif ins.kind == "ifFalse": lines.append(f"ifFalse {ins.left} goto {ins.target}")
        elif ins.kind == "return": lines.append("return" if ins.left is None else f"return {ins.left}")
    return "\n".join(lines)
