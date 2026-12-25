def disasm(compiler):
    names = list(compiler.names)
    lines = []
    for index, instr in enumerate(compiler.code):
        arg = "" if instr.arg is None else instr.arg
        note = ""
        if instr.op == "LOAD_CONST":
            note = f" ; {compiler.consts[instr.arg]!r}"
        elif instr.op in ["LOAD_VAR", "STORE_VAR"]:
            note = f" ; {names[instr.arg]}"
        lines.append(f"{index:2d} {instr.op:<14}{arg}{note}".rstrip())
    return "\n".join(lines)
