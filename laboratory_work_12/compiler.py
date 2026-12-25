from dataclasses import dataclass

EFFECT = {"LOAD_CONST": 1, "LOAD_VAR": 1, "STORE_VAR": -1,
          "ADD": -1, "SUB": -1, "MUL": -1, "DIV": -1, "MOD": -1,
          "EQ": -1, "LT": -1, "AND": -1, "OR": -1,
          "UMINUS": 0, "NOT": 0,
          "JUMP_FWD": 0, "JUMP_IF_FALSE": -1, "LOOP": 0,
          "PRINT": -1, "HALT": 0}
SIMPLE = {"+": "ADD", "-": "SUB", "*": "MUL", "/": "DIV", "%": "MOD",
          "==": "EQ", "<": "LT", "&&": "AND", "||": "OR"}


@dataclass
class Instruction:
    op: str
    arg: int = None


class Compiler:
    def __init__(self):
        self.code = []
        self.consts = []
        self.names = {}
        self.depth = 0
        self.max_depth = 0

    def emit(self, op, arg=None):
        self.code.append(Instruction(op, arg))
        self.depth += EFFECT[op]
        if self.depth < 0:
            raise RuntimeError(f"глубина стека стала отрицательной после {op}")
        self.max_depth = max(self.max_depth, self.depth)
        return len(self.code) - 1

    def const_index(self, value):
        if value not in self.consts:
            self.consts.append(value)
        return self.consts.index(value)

    def var_index(self, name):
        if name not in self.names:
            self.names[name] = len(self.names)
        return self.names[name]

    def read_index(self, name):
        if name not in self.names:
            raise NameError(f"переменная {name} не объявлена")
        return self.names[name]

    def compile_expr(self, node):
        k = node.kind
        if k == "Number" or k == "String":
            self.emit("LOAD_CONST", self.const_index(node.value))
        elif k == "Name":
            self.emit("LOAD_VAR", self.read_index(node.name))
        elif k == "UnOp":
            self.compile_expr(node.operand)
            if node.op == "-":
                self.emit("UMINUS")
            elif node.op == "!":
                self.emit("NOT")
        elif k == "BinOp":
            op = node.op
            if op in [">", "<="]:
                first, second = node.right, node.left
            else:
                first, second = node.left, node.right
            self.compile_expr(first)
            self.compile_expr(second)
            if op in SIMPLE:
                self.emit(SIMPLE[op])
            elif op == ">":
                self.emit("LT")
            else:
                self.emit("EQ" if op == "!=" else "LT")
                self.emit("NOT")

    def compile_stmt(self, node):
        k = node.kind
        if k == "Decl":
            if node.init is not None:
                self.compile_expr(node.init)
                self.emit("STORE_VAR", self.var_index(node.name))
            else:
                self.var_index(node.name)
        elif k == "Assign":
            if node.op == "=":
                self.compile_expr(node.expr)
            else:
                self.emit("LOAD_VAR", self.read_index(node.name))
                self.compile_expr(node.expr)
                self.emit("ADD" if node.op == "+=" else "SUB")
            self.emit("STORE_VAR", self.var_index(node.name))
        elif k == "Print":
            for arg in node.args:
                self.compile_expr(arg)
                self.emit("PRINT")
        elif k == "If":
            self.compile_expr(node.cond)
            patch_then = self.emit("JUMP_IF_FALSE")
            for stmt in node.then:
                self.compile_stmt(stmt)
            patch_end = self.emit("JUMP_FWD")
            self.code[patch_then].arg = len(self.code)
            for stmt in node.els or []:
                self.compile_stmt(stmt)
            self.code[patch_end].arg = len(self.code)
        elif k == "While":
            loop_start = len(self.code)
            self.compile_expr(node.cond)
            patch_exit = self.emit("JUMP_IF_FALSE")
            for stmt in node.body:
                self.compile_stmt(stmt)
            self.emit("LOOP", loop_start)
            self.code[patch_exit].arg = len(self.code)
        elif k == "Block":
            for stmt in node.body:
                self.compile_stmt(stmt)
        elif k == "Return":
            self.emit("HALT")

    def compile_program(self, tree):
        for stmt in tree.body:
            self.compile_stmt(stmt)
        self.emit("HALT")
        if self.depth != 0:
            raise RuntimeError(f"в конце программы глубина стека {self.depth}, а не 0")
