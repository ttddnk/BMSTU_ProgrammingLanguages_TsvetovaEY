import sys
from lexer import lexer, LexError
from parser import Parser, ParseError
from compiler import Compiler
from vm import run
from disasm import disasm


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

    compiler = Compiler()
    compiler.compile_program(tree)
    print(disasm(compiler))
    print(f"глубина стека по симуляции компилятора: {compiler.max_depth}")
    print("--- вывод программы ---")
    deepest = run(compiler)
    print("--- конец вывода ---")
    print(f"глубина стека при исполнении: {deepest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
