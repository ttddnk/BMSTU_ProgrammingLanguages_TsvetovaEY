BINARY = {"ADD": lambda a, b: a + b,
          "SUB": lambda a, b: a - b,
          "MUL": lambda a, b: a * b,
          "DIV": lambda a, b: a / b,
          "MOD": lambda a, b: a % b,
          "EQ": lambda a, b: a == b,
          "LT": lambda a, b: a < b,
          "AND": lambda a, b: a and b,
          "OR": lambda a, b: a or b}


def run(compiler):
    stack = []
    push = stack.append
    pop = stack.pop
    consts = compiler.consts
    variables = [None] * len(compiler.names)
    code = [(instr.op, instr.arg) for instr in compiler.code]
    ip = 0
    deepest = 0
    while ip < len(code):
        op, arg = code[ip]
        ip += 1
        if op == "LOAD_VAR":
            push(variables[arg])
        elif op == "LOAD_CONST":
            push(consts[arg])
        elif op == "STORE_VAR":
            variables[arg] = pop()
        elif op in BINARY:
            right = pop()
            left = pop()
            push(BINARY[op](left, right))
        elif op == "JUMP_IF_FALSE":
            if not pop():
                ip = arg
        elif op == "JUMP_FWD" or op == "LOOP":
            ip = arg
        elif op == "UMINUS":
            push(-pop())
        elif op == "NOT":
            push(not pop())
        elif op == "PRINT":
            print(pop())
        elif op == "HALT":
            break
        if len(stack) > deepest:
            deepest = len(stack)
    if stack:
        raise RuntimeError(f"после HALT на стеке осталось {len(stack)} знач.")
    return deepest
