import sys
from lexer import lexer, LexError
from parser import Parser, ParseError


def dump(node, indent=0):
    pad = "    " * indent
    k = node.kind
    if k == "Number":
        print(f"{pad}Число[{node.value}]")
    elif k == "String":
        print(f"{pad}Строка[{node.value!r}]")
    elif k == "Name":
        print(f"{pad}Имя[{node.name}]")
    elif k == "BinOp":
        print(f"{pad}БинОп[{node.op}]")
        dump(node.left, indent + 1)
        dump(node.right, indent + 1)
    elif k == "UnOp":
        print(f"{pad}УнОп[{node.op}]")
        dump(node.operand, indent + 1)
    elif k == "Program":
        print(f"{pad}Программа[{node.name}]")
        for s in node.body:
            dump(s, indent + 1)
    elif k == "Decl":
        print(f"{pad}Объявление[{node.name} : {node.typ}]")
        if node.init is not None:
            dump(node.init, indent + 1)
    elif k == "Assign":
        print(f"{pad}Присваивание[{node.name} {node.op}]")
        dump(node.expr, indent + 1)
    elif k == "If":
        print(f"{pad}Если")
        dump(node.cond, indent + 1)
        for s in node.then:
            dump(s, indent + 1)
        if node.els is not None:
            print(f"{pad}иначе")
            for s in node.els:
                dump(s, indent + 1)
    elif k == "While":
        print(f"{pad}Пока")
        dump(node.cond, indent + 1)
        for s in node.body:
            dump(s, indent + 1)
    elif k == "Print":
        print(f"{pad}Печать")
        for a in node.args:
            dump(a, indent + 1)
    elif k == "Return":
        print(f"{pad}Возврат")
        if node.expr is not None:
            dump(node.expr, indent + 1)
    elif k == "Block":
        print(f"{pad}Блок")
        for s in node.body:
            dump(s, indent + 1)
    else:
        print(f"{pad}{k}")


def main():
    if len(sys.argv) < 2:
        print("использование: python3 main.py <файл.src>")
        return 2
    try:
        with open(sys.argv[1], encoding="utf-8") as f:
            src = f.read()
    except OSError as e:
        print(f"не удалось открыть файл: {e}")
        return 2

    try:
        tokens = lexer(src).tokenize()
    except LexError as e:
        print(e)
        return 1

    try:
        tree = Parser(tokens).parse_program()
    except ParseError as e:
        print(e)
        return 1

    print("разбор завершён без ошибок")
    dump(tree)
    return 0


if __name__ == "__main__":
    sys.exit(main())