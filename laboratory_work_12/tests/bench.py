import io, time, contextlib
from lexer import lexer
from parser import Parser
from compiler import Compiler
from vm import run
from interpreter import interpret

SRC = ("программа Б { s : целое = 0; i : целое = 0; "
       "пока i < {n} { s += i * 2 % 7; i += 1; } печать(s); } конец")


def python_run(n):
    s = 0
    i = 0
    while i < n:
        s += i * 2 % 7
        i += 1
    print(s)


def timed(func, *args):
    total = 0
    for _ in range(3):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            start = time.perf_counter()
            func(*args)
            total += time.perf_counter() - start
    return total / 3


print("   N | инструкций | CPython, с | дерево, с |   ВМ, с")
print("-----+------------+------------+-----------+---------")
for n in [1000, 10000, 100000]:
    tree = Parser(lexer(SRC.replace("{n}", str(n))).tokenize()).parse_program()
    compiler = Compiler()
    compiler.compile_program(tree)
    print("{0:>6} | {1:>10} | {2:>10.4f} | {3:>9.4f} | {4:>7.4f}".format(
        n, len(compiler.code), timed(python_run, n), timed(interpret, tree), timed(run, compiler)))
