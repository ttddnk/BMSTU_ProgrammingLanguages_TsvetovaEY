# tests/check.py — самопроверка парсера (запуск: python3 tests/check.py)
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lexer import lexer, LexError
from parser import Parser, ParseError

OK, FAIL = 0, 0


def line_col(src, idx):
    line = src.count("\n", 0, idx) + 1
    col = idx - (src.rfind("\n", 0, idx) + 1) + 1
    return line, col


def run(src):
    try:
        toks = lexer(src).tokenize()
    except LexError as e:
        return None, f"LexError {e.where()}: {e.msg}"
    try:
        tree = Parser(toks).parse_program()
    except ParseError as e:
        return None, f"ParseError {e.where()}: {e.msg}"
    return tree, None


def walk(n):
    yield n
    for k in ("left", "right", "operand", "cond", "init", "expr"):
        v = getattr(n, k, None)
        if v is not None:
            yield from walk(v)
    for attr in ("body", "then", "els", "args"):
        v = getattr(n, attr, None)
        if isinstance(v, list):
            for s in v:
                yield from walk(s)


def decls(tree):
    return {n.name: n for n in walk(tree) if n.kind == "Decl"}


def check(num, cond, actual=""):
    global OK, FAIL
    if cond:
        OK += 1
        print(f"[{num:02d}] PASS {actual}")
    else:
        FAIL += 1
        print(f"[{num:02d}] FAIL {actual}")


# 1. полная программа даёт корень Program
t, err = run("программа Т { x : целое = 2 + 3; } конец")
check(1, t is not None and t.kind == "Program", "Program")

# 2. объявление с инициализацией и без
t, err = run('программа Т { x : целое; y : строка = "текст"; } конец')
d = decls(t) if t else {}
check(2, t and d["x"].init is None and d["y"].init.kind == "String", "Decl")

# 3. литералы: 3.14, 0x1F=31, 0b1010=10, 1e-5
t, err = run("программа Т { a : вещ = 3.14; b : целое = 0x1F; c : целое = 0b1010; d : вещ = 1e-5; } конец")
d = decls(t) if t else {}
check(3, t and d["a"].init.value == 3.14 and d["b"].init.value == 31
      and d["c"].init.value == 10 and d["d"].init.value == 1e-5, "литералы")

# 4. приоритеты: 2 + x * 3 -> корень '+', правая ветвь '*'
t, err = run("программа Т { s = 2 + x * 3; } конец")
st = t.body[0] if t else None
ok = (st and st.kind == "Assign" and st.expr.kind == "BinOp" and st.expr.op == "+"
      and st.expr.left.kind == "Number" and st.expr.left.value == 2
      and st.expr.right.kind == "BinOp" and st.expr.right.op == "*")
check(4, ok, "2 + x * 3")

# 5. левая ассоциативность: 1 - 2 - 3 -> ((1-2)-3)
t, err = run("программа Т { s = 1 - 2 - 3; } конец")
st = t.body[0] if t else None
check(5, st and st.expr.op == "-" and st.expr.left.kind == "BinOp" and st.expr.left.op == "-", "1-2-3")

# 6. скобки меняют приоритет: (2 + 3) * 4
t, err = run("программа Т { s = (2 + 3) * 4; } конец")
st = t.body[0] if t else None
check(6, st and st.expr.op == "*" and st.expr.left.kind == "BinOp" and st.expr.left.op == "+", "(2+3)*4")

# 7. унарные операции: -x + !y
t, err = run("программа Т { s = -x + !y; } конец")
st = t.body[0] if t else None
check(7, st and st.expr.op == "+" and st.expr.left.kind == "UnOp" and st.expr.left.op == "-"
      and st.expr.right.kind == "UnOp" and st.expr.right.op == "!", "унарные")

# 8. уровни || / && / сравнение: корень '||'
t, err = run("программа Т { если x != 3 && y > 0 || 1 == 2 { печать; } } конец")
e = t.body[0] if t else None
check(8, e and e.kind == "If" and e.cond.op == "||", "|| выше &&")

# 9. если/иначе: обе ветви разобраны
t, err = run('программа Т { если x < 10 { печать(x); } иначе { печать("много"); } } конец')
e = t.body[0] if t else None
check(9, e and e.kind == "If" and len(e.then) == 1 and e.els is not None and len(e.els) == 1, "если/иначе")

# 10. пока с телом
t, err = run("программа Т { пока i < 5 { i += 1; } } конец")
e = t.body[0] if t else None
check(10, e and e.kind == "While" and len(e.body) == 1, "пока")

# 11. печать без скобок и со скобками
t, err = run("программа Т { печать; печать(x); } конец")
ok = (t and t.body[0].kind == "Print" and t.body[0].args == []
      and t.body[1].kind == "Print" and t.body[1].args[0].kind == "Name")
check(11, ok, "печать; / печать(x);")

# 12. возврат с выражением
t, err = run("программа Т { возврат x * 2; } конец")
check(12, t and t.body[0].kind == "Return" and t.body[0].expr.op == "*", "возврат")

# 13. составные присваивания
t, err = run("программа Т { s += 1; s -= 2; } конец")
check(13, t and t.body[0].op == "+=" and t.body[1].op == "-=", "+= и -=")

# 14. строковый литерал с корректной escape-последовательностью
t, err = run('программа Т { печать("привет\\n"); } конец')
check(14, t and t.body[0].args[0].value == "привет\n", "escape \\n")

# 15. LexError: неизвестный символ $, координаты — на самом символе
src = "программа Т {\n $\n} конец"
l, c = line_col(src, src.index("$"))
t, err = run(src)
check(15, err is not None and err.startswith("LexError") and f"[{l}:{c}]" in err, f"$ -> [{l}:{c}]")

# 16. LexError: незакрытый строковый литерал
t, err = run('программа Т { s : строка = "абв; } конец')
check(16, err is not None and err.startswith("LexError") and "незакрытый" in err, "незакрытая строка")

# 17. LexError: escape-ошибка указывает на обратный слэш
src = 'программа Т { s : строка = "а\\qб"; } конец'
l, c = line_col(src, src.index("\\"))
t, err = run(src)
check(17, err is not None and "escape" in err and f"[{l}:{c}]" in err, f"escape -> [{l}:{c}]")

# 18. ParseError: пропущенная точка с запятой — на токене «}»
src = "программа Т {\n x : целое = 2\n} конец"
l, c = line_col(src, src.rindex("}"))
t, err = run(src)
check(18, err is not None and err.startswith("ParseError") and "ожидалось ;" in err
      and f"[{l}:{c}]" in err, f"нет ; -> [{l}:{c}]")

print(f"итог: {OK}/{OK+FAIL}, код возврата {1 if FAIL else 0}")
sys.exit(1 if FAIL else 0)
