class Node:
    def __init__(self, **fields):
        self.kind = type(self).__name__
        for name, value in fields.items():
            setattr(self, name, value)


class Program(Node): pass
class Decl(Node): pass
class Assign(Node): pass
class If(Node): pass
class While(Node): pass
class Print(Node): pass
class Return(Node): pass
class Block(Node): pass
class BinOp(Node): pass
class UnOp(Node): pass
class Number(Node): pass
class String(Node): pass
class Name(Node): pass