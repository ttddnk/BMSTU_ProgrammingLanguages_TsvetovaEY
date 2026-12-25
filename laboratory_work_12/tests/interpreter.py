OPS = {"+": lambda a, b: a + b,
       "-": lambda a, b: a - b,
       "*": lambda a, b: a * b,
       "/": lambda a, b: a / b,
       "%": lambda a, b: a % b,
       "==": lambda a, b: a == b,
       "!=": lambda a, b: a != b,
       "<": lambda a, b: a < b,
       ">": lambda a, b: a > b,
       "<=": lambda a, b: a <= b,
       ">=": lambda a, b: a >= b,
       "&&": lambda a, b: a and b,
       "||": lambda a, b: a or b}


class Halt(Exception):
    pass


def calc(node, variables):
    k = node.kind
    if k == "Number" or k == "String":
        return node.value
    if k == "Name":
        return variables[node.name]
    if k == "UnOp":
        value = calc(node.operand, variables)
        if node.op == "-":
            return -value
        if node.op == "!":
            return not value
        return value
    return OPS[node.op](calc(node.left, variables), calc(node.right, variables))


def execute(statements, variables):
    for node in statements:
        k = node.kind
        if k == "Decl":
            variables[node.name] = None if node.init is None else calc(node.init, variables)
        elif k == "Assign":
            value = calc(node.expr, variables)
            if node.op == "+=":
                value = variables[node.name] + value
            elif node.op == "-=":
                value = variables[node.name] - value
            variables[node.name] = value
        elif k == "Print":
            for arg in node.args:
                print(calc(arg, variables))
        elif k == "If":
            if calc(node.cond, variables):
                execute(node.then, variables)
            elif node.els is not None:
                execute(node.els, variables)
        elif k == "While":
            while calc(node.cond, variables):
                execute(node.body, variables)
        elif k == "Block":
            execute(node.body, variables)
        elif k == "Return":
            raise Halt


def interpret(tree):
    try:
        execute(tree.body, {})
    except Halt:
        pass
