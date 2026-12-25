from tokens import Token
from ast_nodes import (Program, Decl, Assign, If, While, Print, Return,
                       Block, BinOp, UnOp, Number, String, Name)

TYPES = {"целое", "цел", "вещ", "вещественное", "строка"}
ASSIGN_OPS = ("=", "+=", "-=")
CMP_OPS = ("==", "!=", "<", ">", "<=", ">=")


class ParseError(Exception):
    def __init__(self, msg, tok):
        super().__init__(f"строка {tok.line}, столбец {tok.col}: {msg}")


class Parser:
    def __init__(self, tokens):
        self.tokens = list(tokens)
        self.pos = 0

    def peek(self, k=0):
        j = self.pos + k
        return self.tokens[j] if j < len(self.tokens) else self.tokens[-1]

    def next(self):
        tok = self.peek()
        if tok.type != "EOF":
            self.pos += 1
        return tok

    def match(self, type_, value=None):
        tok = self.peek()
        if tok.type == type_ and (value is None or tok.value == value):
            self.pos += 1
            return tok
        return None

    def expect(self, type_, value=None):
        tok = self.match(type_, value)
        if tok is None:
            want = value if value is not None else type_
            got = self.peek()
            raise ParseError(f"ожидалось {want}, получено {got.value!r}", got)
        return tok

    def is_op(self, *values):
        tok = self.peek()
        return tok.type == "OP" and tok.value in values

    def is_sep(self, *values):
        tok = self.peek()
        return tok.type == "SEP" and tok.value in values

    def parse_program(self):
        self.expect("KW", "программа")
        name = self.expect("ID")
        self.expect("SEP", "{")
        body = self.parse_statements()
        self.expect("SEP", "}")
        self.expect("KW", "конец")
        return Program(name=name.value, body=body)

    def parse_statements(self):
        out = []
        while True:
            t = self.peek()
            if t.type == "EOF" or (t.type == "SEP" and t.value == "}") or (t.type == "KW" and t.value == "конец"):
                break
            out.append(self.parse_statement())
        return out

    def parse_statement(self):
        t = self.peek()
        if t.type == "KW":
            if t.value == "если":
                return self.parse_if()
            if t.value == "пока":
                return self.parse_while()
            if t.value == "печать":
                return self.parse_print()
            if t.value == "возврат":
                return self.parse_return()
        elif t.type == "SEP" and t.value == "{":
            return self.parse_block()
        elif t.type == "ID":
            nxt = self.peek(1)
            if nxt.type == "SEP" and nxt.value == ":":
                return self.parse_decl()
            return self.parse_assign()
        raise ParseError(f"неожиданный токен {t.value!r}", t)

    def parse_block(self):
        self.expect("SEP", "{")
        body = self.parse_statements()
        self.expect("SEP", "}")
        return Block(body=body)

    def parse_decl(self):
        name = self.expect("ID")
        self.expect("SEP", ":")
        t = self.peek()
        if t.type in ("KW", "ID") and t.value in TYPES:
            self.pos += 1
        else:
            raise ParseError(f"ожидался тип, получено {t.value!r}", t)
        init = self.parse_expression() if self.match("OP", "=") else None
        self.expect("SEP", ";")
        return Decl(name=name.value, typ=t.value, init=init)

    def parse_assign(self):
        name = self.expect("ID")
        t = self.peek()
        if t.type == "OP" and t.value in ASSIGN_OPS:
            self.pos += 1
            expr = self.parse_expression()
            self.expect("SEP", ";")
            return Assign(name=name.value, op=t.value, expr=expr)
        raise ParseError(f"ожидался оператор присваивания, получено {t.value!r}", t)

    def parse_if(self):
        self.next()
        cond = self.parse_expression()
        self.expect("SEP", "{")
        then = self.parse_statements()
        self.expect("SEP", "}")
        els = None
        if self.match("KW", "иначе"):
            self.expect("SEP", "{")
            els = self.parse_statements()
            self.expect("SEP", "}")
        return If(cond=cond, then=then, els=els)

    def parse_while(self):
        self.next()
        cond = self.parse_expression()
        self.expect("SEP", "{")
        body = self.parse_statements()
        self.expect("SEP", "}")
        return While(cond=cond, body=body)

    def parse_print(self):
        self.next()
        args = []
        if self.match("SEP", "("):
            args.append(self.parse_expression())
            while self.match("SEP", ","):
                args.append(self.parse_expression())
            self.expect("SEP", ")")
        self.expect("SEP", ";")
        return Print(args=args)

    def parse_return(self):
        self.next()
        expr = None if self.is_sep(";") else self.parse_expression()
        self.expect("SEP", ";")
        return Return(expr=expr)

    def parse_expression(self):
        return self.parse_or()

    def parse_or(self):
        node = self.parse_and()
        while self.is_op("||"):
            op = self.next().value
            node = BinOp(op=op, left=node, right=self.parse_and())
        return node

    def parse_and(self):
        node = self.parse_cmp()
        while self.is_op("&&"):
            op = self.next().value
            node = BinOp(op=op, left=node, right=self.parse_cmp())
        return node

    def parse_cmp(self):
        node = self.parse_sum()
        while self.is_op(*CMP_OPS):
            op = self.next().value
            node = BinOp(op=op, left=node, right=self.parse_sum())
        return node

    def parse_sum(self):
        node = self.parse_term()
        while self.is_op("+", "-"):
            op = self.next().value
            node = BinOp(op=op, left=node, right=self.parse_term())
        return node

    def parse_term(self):
        node = self.parse_unary()
        while self.is_op("*", "/", "%"):
            op = self.next().value
            node = BinOp(op=op, left=node, right=self.parse_unary())
        return node

    def parse_unary(self):
        if self.is_op("!", "-", "+"):
            op = self.next().value
            return UnOp(op=op, operand=self.parse_unary())
        return self.parse_primary()

    def parse_primary(self):
        t = self.peek()
        if t.type == "INT":
            self.pos += 1
            return Number(value=self._int(t.value))
        if t.type == "FLOAT":
            self.pos += 1
            return Number(value=float(t.value))
        if t.type == "STR":
            self.pos += 1
            return String(value=t.value)
        if t.type == "ID":
            self.pos += 1
            return Name(name=t.value)
        if t.type == "SEP" and t.value == "(":
            self.pos += 1
            node = self.parse_expression()
            self.expect("SEP", ")")
            return node
        raise ParseError(f"неожиданный токен {t.value!r}", t)

    @staticmethod
    def _int(text):
        if text[:2] in ("0x", "0X"):
            return int(text, 16)
        if text[:2] in ("0b", "0B"):
            return int(text, 2)
        return int(text)