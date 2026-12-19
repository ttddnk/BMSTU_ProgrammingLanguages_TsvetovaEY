from dataclasses import dataclass


class LexError(Exception):
    def __init__(self, message, line, col):
        super().__init__(f"строка {line}, столбец {col}: {message}")


@dataclass
class Token:
    type: str
    value: str
    line: int
    col: int


KEY_WORDS = ["программа", "целое", "пока", "если", "печать", "иначе", "конец",
             "возврат", "функция", "истина", "ложь"]
SINGL = [":", ";", "=", "<", ">", "%", "(", ")", "{", "}",
         "+", "-", "*", "/", "!", "[", "]", ",", "."]
SEPARATORS = [":", ";", "(", ")", "{", "}", "[", "]", ",", "."]
DOUBLE = ["==", "+=", "!=", "<=", ">=", "-=", "&&", "||", "++", "=>", ".."]
TRIPLE = ["..="]

class lexer:
    def __init__(self, text: str):
        self.string = text
        self.text = text
        self.errors = []
        self.cur_symbol = 0
        self.cur_string = 1
        self.cur_column = 1

    def ch_symbol(self):
        char = self.text[self.cur_symbol]
        self.is_new_string(char)
        if self.cur_symbol == len(self.text):
            return char
        else:
            return char


    def is_new_string(self, char: str):
        if char == "\n":
            self.cur_string += 1
            self.cur_column = 1
        else: self.cur_column += 1
        self.cur_symbol += 1

    # def print_cur_status(self, char: str):

    def peek(self, offset=0):
        i = self.cur_symbol + offset
        return self.text[i] if i < len(self.text) else ""

    def tokenize(self):
        self.cur_symbol, self.cur_string, self.cur_column, self.errors = 0, 1, 1, []
        tokens = []
        while self.cur_symbol < len(self.text):
            ch, start = self.peek(), self.cur_symbol
            try:
                if ch.isspace():
                    self.ch_symbol()
                elif ch == "/" and self.peek(1) == "/":
                    while self.peek() not in ("", "\n"):
                        self.ch_symbol()
                elif ch == "/" and self.peek(1) == "*":
                    self.skip_block_comment()
                elif ch.isdigit():
                    tokens.append(self.read_number())
                elif ch.isalpha() or ch == "_":
                    tokens.append(self.read_identifier())
                elif ch == '"':
                    tokens.append(self.read_string())
                elif ch in SINGL or ch + self.peek(1) in DOUBLE:
                    tokens.append(self.read_operator())
                else:
                    raise LexError(f"недопустимый символ {ch!r}", self.cur_string, self.cur_column)
            except LexError as err:
                self.errors.append(err)
                if self.cur_symbol == start:
                    self.ch_symbol()
        tokens.append(Token("EOF", "", self.cur_string, self.cur_column))
        return tokens

    def read_operator(self):
        line, col = self.cur_string, self.cur_column
        three = self.peek() + self.peek(1) + self.peek(2)
        if three in TRIPLE:
            for _ in range(3):
                self.ch_symbol()
            return Token("OP", three, line, col)
        one = self.ch_symbol()
        two = one + self.peek()
        if two in DOUBLE:
            self.ch_symbol()
            return Token("OP", two, line, col)
        return Token("SEP" if one in SEPARATORS else "OP", one, line, col)

    def read_number(self):
        line, col, start = self.cur_string, self.cur_column, self.cur_symbol
        is_float = False
        if self.peek() == "0" and self.peek(1) in ("x", "X", "b", "B"):
            prefix = self.ch_symbol() + self.ch_symbol()
            digits = "0123456789abcdefABCDEF" if prefix.lower() == "0x" else "01"
            if self.peek() == "" or self.peek() not in digits:
                raise LexError(f"ожидаются цифры после {prefix!r}", line, col)
            while self.peek() != "" and self.peek() in digits:
                self.ch_symbol()
        else:
            while self.peek().isdigit():
                self.ch_symbol()
            if self.peek() == "." and self.peek(1).isdigit():
                self.ch_symbol()
                while self.peek().isdigit():
                    self.ch_symbol()
                is_float = True
            if self.peek() in ("e", "E"):
                self.ch_symbol()
                if self.peek() in ("+", "-"):
                    self.ch_symbol()
                if not self.peek().isdigit():
                    raise LexError("ожидаются цифры в экспоненте", self.cur_string, self.cur_column)
                while self.peek().isdigit():
                    self.ch_symbol()
                is_float = True
        return Token("FLOAT" if is_float else "INT", self.text[start:self.cur_symbol], line, col)

    def read_identifier(self):
        line, col, start = self.cur_string, self.cur_column, self.cur_symbol
        while self.peek().isalnum() or self.peek() == "_":
            self.ch_symbol()
        word = self.text[start:self.cur_symbol]
        return Token("KW" if word in KEY_WORDS else "ID", word, line, col)

    def read_string(self):
        line, col = self.cur_string, self.cur_column
        self.ch_symbol()
        parts = []
        escapes = {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}
        while True:
            ch = self.peek()
            if ch == "":
                raise LexError("строка не закрыта до конца файла", line, col)
            if ch == "\n":
                raise LexError("перевод строки внутри строки", self.cur_string, self.cur_column)
            if ch == '"':
                self.ch_symbol()
                return Token("STR", "".join(parts), line, col)
            if ch == "\\":
                self.ch_symbol()
                esc = self.peek()
                if esc not in escapes:
                    raise LexError(f"неизвестная escape-последовательность \\{esc}",
                                   self.cur_string, self.cur_column)
                parts.append(escapes[esc])
            else:
                parts.append(ch)
            self.ch_symbol()

    def skip_block_comment(self):
        line, col = self.cur_string, self.cur_column
        self.ch_symbol(); self.ch_symbol()
        while self.peek() != "":
            if self.peek() == "*" and self.peek(1) == "/":
                self.ch_symbol(); self.ch_symbol()
                return
            self.ch_symbol()
        raise LexError("незакрытый блочный комментарий", line, col)

    def print_table(self, tokens):
        for n, t in enumerate(tokens[:-1], 1):
            print(f"{n:>3} {t.value!r:<16} {t.type:<6} {t.line:>3} {t.col:>3}")
        for err in self.errors:
            print("ошибка:", err)