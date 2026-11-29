"""Analizador léxico de FI-Lang con ply.lex .
Pareja 1: Sanchez Carmona Irving Yael
Nieto Cabrera David Alberto
Uso:
    tokens, errores = tokenize(codigo)   # lista de TokenInfo + lista de CompileError
"""
from collections import namedtuple
import ply.lex as lex

# Tipo, lexema, línea y columna (1-based) -> directo a la tabla de Flet
TokenInfo = namedtuple("TokenInfo", "type lexeme line column")


class CompileError:
    """Error léxico o sintáctico con posición."""
    def __init__(self, kind, message, line, column):
        self.kind = kind          # 'léxico' | 'sintáctico'
        self.message = message
        self.line = line
        self.column = column

    def __str__(self):
        return f"Error {self.kind} [línea {self.line}, columna {self.column}]: {self.message}"

    __repr__ = __str__


reserved = {
    "if": "IF", "else": "ELSE", "while": "WHILE",
    "read": "READ", "print": "PRINT",
    "int": "TYPE_INT", "float": "TYPE_FLOAT", "bool": "TYPE_BOOL",
    "true": "TRUE", "false": "FALSE",
}

tokens = (
    "ID", "INTLIT", "FLOATLIT",
    "PLUS", "MINUS", "TIMES", "DIVIDE", "MOD",
    "EQ", "NEQ", "LT", "LE", "GT", "GE",
    "AND", "OR", "NOT", "ASSIGN",
    "LPAREN", "RPAREN", "LBRACE", "RBRACE", "SEMI",
) + tuple(reserved.values())

t_PLUS = r"\+"
t_MINUS = r"-"
t_TIMES = r"\*"
t_DIVIDE = r"/"
t_MOD = r"%"
t_EQ = r"=="
t_NEQ = r"!="
t_LE = r"<="
t_GE = r">="
t_LT = r"<"
t_GT = r">"
t_AND = r"&&"
t_OR = r"\|\|"
t_NOT = r"!"
t_ASSIGN = r"="
t_LPAREN = r"\("
t_RPAREN = r"\)"
t_LBRACE = r"\{"
t_RBRACE = r"\}"
t_SEMI = r";"

t_ignore = " \t\r"

# Errores del último análisis léxico (se reinician en build_lexer)
lex_errors = []


def t_COMMENT(t):
    r"//[^\n]*"
    pass  # los comentarios de línea se descartan


def t_newline(t):
    r"\n+"
    t.lexer.lineno += len(t.value)


# FLOATLIT debe ir ANTES que INTLIT (ply respeta el orden de las funciones)
def t_FLOATLIT(t):
    r"\d+\.\d+"
    return t


def t_INTLIT(t):
    r"\d+"
    return t


def t_ID(t):
    r"[a-zA-Z_][a-zA-Z0-9_]*"
    t.type = reserved.get(t.value, "ID")
    return t


def find_column(data, lexpos):
    """Columna (1-based) usando el último salto de línea anterior a lexpos."""
    ultimo_salto = data.rfind("\n", 0, lexpos)
    return lexpos - ultimo_salto  # si no hay salto, ultimo_salto = -1 -> lexpos + 1


def t_error(t):
    col = find_column(t.lexer.lexdata, t.lexpos)
    lex_errors.append(CompileError("léxico", f"carácter no reconocido '{t.value[0]}'", t.lexer.lineno, col))
    t.lexer.skip(1)


def build_lexer():
    """Crea un lexer nuevo (línea 1) y limpia la lista de errores."""
    lex_errors.clear()
    lx = lex.lex(module=__import__(__name__, fromlist=["x"]))
    lx.lineno = 1
    return lx


def tokenize(source):
    """Devuelve ([TokenInfo...], [CompileError...]) para la pestaña de tokens de Flet."""
    lx = build_lexer()
    lx.input(source)
    resultado = []
    for tok in lx:
        resultado.append(TokenInfo(tok.type, tok.value, tok.lineno, find_column(source, tok.lexpos)))
    return resultado, list(lex_errors)


if __name__ == "__main__":
    import sys
    texto = open(sys.argv[1], encoding="utf-8").read() if len(sys.argv) > 1 else "int x = 10; // hola\nx = x + 1;"
    toks, errs = tokenize(texto)
    for t in toks:
        print(t)
    for e in errs:
        print(e)
