import io, random, contextlib
from lexer import lexer
from parser import Parser
from compiler import Compiler
from vm import run
from interpreter import interpret

OK, FAIL = 0, 0


def build(src):
    tree = Parser(lexer(src).tokenize()).parse_program()
    compiler = Compiler()
    compiler.compile_program(tree)
    return tree, compiler


def capture(func, *args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        func(*args)
    return buf.getvalue()


def vm_output(src):
    tree, compiler = build(src)
    return capture(run, compiler)


def raises(exc, func, *args):
    try:
        func(*args)
    except exc:
        return True
    return False


def check(num, cond, actual=""):
    global OK, FAIL
    if cond:
        OK += 1
        print(f"[{num:02d}] PASS {actual}")
    else:
        FAIL += 1
        print(f"[{num:02d}] FAIL {actual}")


def rand_expr(depth):
    if depth == 0 or random.random() < 0.3:
        return random.choice(["a", "b", "c", str(random.randint(0, 9))])
    r = random.random()
    if r < 0.6:
        return f"({rand_expr(depth - 1)} {random.choice(['+', '-', '*'])} {rand_expr(depth - 1)})"
    if r < 0.75:
        return f"({rand_expr(depth - 1)} % {random.randint(2, 7)})"
    if r < 0.9:
        return f"({rand_expr(depth - 1)} / {random.randint(2, 5)})"
    return f"(-{rand_expr(depth - 1)})"


def rand_cond():
    one = f"{rand_expr(2)} {random.choice(['<', '>', '<=', '>=', '==', '!='])} {rand_expr(2)}"
    two = f"{rand_expr(2)} {random.choice(['<', '>', '<=', '>=', '==', '!='])} {rand_expr(2)}"
    r = random.random()
    if r < 0.5:
        return one
    if r < 0.7:
        return f"{one} && {two}"
    if r < 0.9:
        return f"{one} || {two}"
    return f"!({one})"


def rand_stmts(depth, counter):
    out = []
    for _ in range(random.randint(1, 3)):
        r = random.random()
        if depth > 0 and r < 0.2:
            out.append(f"если {rand_cond()} {{ {rand_stmts(depth - 1, counter)} }} "
                       f"иначе {{ {rand_stmts(depth - 1, counter)} }}")
        elif depth > 0 and r < 0.35:
            counter[0] += 1
            k = f"k{counter[0]}"
            out.append(f"{k} : целое = 0; пока {k} < 3 {{ {rand_stmts(depth - 1, counter)} {k} += 1; }}")
        elif r < 0.65:
            out.append(f"{random.choice(['a', 'b', 'c'])} {random.choice(['=', '+=', '-='])} {rand_expr(3)};")
        else:
            out.append(f"печать({rand_expr(3)});")
    return " ".join(out)


def rand_program():
    return ("программа Р { a : целое = 1; b : целое = 2; c : целое = 3; "
            + rand_stmts(2, [0]) + " печать(a); печать(b); печать(c); } конец")


tree, compiler = build("программа Т { x : целое = 3; печать(x * x + 1); } конец")
listing = [(i.op, i.arg) for i in compiler.code]
check(1, listing == [("LOAD_CONST", 0), ("STORE_VAR", 0), ("LOAD_VAR", 0), ("LOAD_VAR", 0), ("MUL", None),
                     ("LOAD_CONST", 1), ("ADD", None), ("PRINT", None), ("HALT", None)], "эталонный листинг")

tree, compiler = build("программа Т { x : целое = 1; если x < 2 { печать(1); } иначе { печать(2); } } конец")
check(2, compiler.code[5].op == "JUMP_IF_FALSE" and compiler.code[5].arg == 9
      and compiler.code[8].op == "JUMP_FWD" and compiler.code[8].arg == 11, "патчи if/else")

src = ("программа Т { i : целое = 0; пока i < 2 { j : целое = 0; "
       "пока j < 2 { печать(i * 10 + j); j += 1; } i += 1; } } конец")
tree, compiler = build(src)
jumps = [(n, i) for n, i in enumerate(compiler.code) if i.op in ["JUMP_IF_FALSE", "JUMP_FWD", "LOOP"]]
check(3, all(0 <= i.arg <= len(compiler.code) for n, i in jumps)
      and capture(run, compiler) == "0\n1\n10\n11\n", "вложенный while")

check(4, vm_output("программа Т { печать(10 - 3); печать(8 / 2); печать(7 % 4); } конец") == "7\n4.0\n3\n",
      "порядок операндов SUB, DIV, MOD")

src = "программа Т { x : целое = 3; y : целое = 5; печать(x < y); печать(x > y); печать(x <= y); печать(x >= y); печать(x == y); печать(x != y); } конец"
check(5, vm_output(src) == "True\nFalse\nTrue\nFalse\nFalse\nTrue\n", "шесть сравнений")

src = "программа Т { печать(1 < 2 && 2 < 1); печать(1 < 2 || 2 < 1); печать(!(1 < 2)); печать(-5 + 2); } конец"
check(6, vm_output(src) == "False\nTrue\nFalse\n-3\n", "&&, ||, !, унарный минус")

src = "программа Т { a : целое = 1; b : целое = 0; c : целое = 0; b = a + 1; c = b * 2; c += 1; c -= 2; печать(c); } конец"
check(7, vm_output(src) == "3\n", "цепочка присваиваний")

check(8, vm_output("программа Т { печать(1); возврат; печать(2); } конец") == "1\n", "возврат останавливает программу")

check(9, raises(ZeroDivisionError, vm_output, "программа Т { печать(1 / 0); } конец"), "деление на ноль")

check(10, raises(NameError, build, "программа Т { печать(y); } конец"), "чтение необъявленной переменной")

compiler = Compiler()
compiler.consts = [1]
compiler.emit("LOAD_CONST", 0)
compiler.emit("HALT")
check(11, raises(RuntimeError, run, compiler), "непустой стек после HALT")

compiler = Compiler()
check(12, raises(RuntimeError, compiler.emit, "ADD"), "симуляция: отрицательная глубина")

tree = Parser(lexer("программа Т { } конец").tokenize()).parse_program()
compiler = Compiler()
compiler.emit("LOAD_CONST", 0)
check(13, raises(RuntimeError, compiler.compile_program, tree), "симуляция: глубина не 0 в конце")

tree, compiler = build("программа Т { x : целое = 1 + 2 * 3; y : целое = (1 + 2) * (3 + 4); } конец")
check(14, compiler.max_depth == 3, "максимальная глубина стека")

tree, compiler = build("программа Т { x : целое = (1 + 2) * (3 + 4); печать(x - 1); } конец")
with contextlib.redirect_stdout(io.StringIO()):
    deepest = run(compiler)
check(15, deepest == compiler.max_depth, f"симуляция {compiler.max_depth} = исполнение {deepest}")

random.seed(27)
same = 0
below = 0
for n in range(50):
    tree, compiler = build(rand_program())
    interpreted = capture(interpret, tree)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        deepest = run(compiler)
    if interpreted == buf.getvalue():
        same += 1
    if deepest <= compiler.max_depth:
        below += 1
check(16, same == 50, f"интерпретатор и ВМ совпали на {same} из 50 программ")
check(17, below == 50, "глубина при исполнении не больше симулированной (50 программ)")

print(f"итог: {OK}/{OK+FAIL}")
