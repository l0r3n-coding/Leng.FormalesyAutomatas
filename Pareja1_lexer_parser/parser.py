"""Analizador sintáctico de FI-Lang con ply.yacc (Pareja 1).

Uso desde otros módulos (Pareja 2 y 3):
    from parser import parse
    res = parse(codigo)          # res.ast, res.tokens, res.errors
    if res.errors: ...mostrar en la pestaña 3...
    # res.ast puede ser un AST PARCIAL cuando hay errores sintácticos recuperados.

Regenerar parser.out (documenta estados y conflictos):
    python parser.py --debug
"""
import os
import sys
from collections import namedtuple

import ply.yacc as yacc

from ast_nodes import (ProgramNode, DeclNode, AssignNode, BinOpNode, UnaryOpNode,
                       LiteralNode, VarNode, IfNode, WhileNode, ReadNode, PrintNode)
from lexer import tokens, build_lexer, tokenize, lex_errors, find_column, CompileError  # noqa: F401

ParseResult = namedtuple("ParseResult", "ast tokens errors")

# ------------------------------------------------------------------
# Precedencia (de menor a mayor). IFX/ELSE resuelven el "dangling else".
# ------------------------------------------------------------------
precedence = (
    ("left", "OR"),
    ("left", "AND"),
    ("nonassoc", "EQ", "NEQ", "LT", "LE", "GT", "GE"),
    ("left", "PLUS", "MINUS"),
    ("left", "TIMES", "DIVIDE", "MOD"),
    ("right", "UMINUS", "NOT"),
    ("nonassoc", "IFX"),
    ("nonassoc", "ELSE"),
)

syntax_errors = []


# ------------------------------------------------------------------
# Programa y sentencias
# ------------------------------------------------------------------
def p_program(p):
    """program : stmt_list"""
    p[0] = ProgramNode(p[1])


def p_stmt_list(p):
    """stmt_list : stmt_list stmt
                 | empty"""
    if len(p) == 2:
        p[0] = []
    else:
        p[0] = p[1] + ([p[2]] if p[2] is not None else [])  # None = sentencia con error recuperado


def p_empty(p):
    """empty :"""
    p[0] = None


def p_type(p):
    """type : TYPE_INT
            | TYPE_FLOAT
            | TYPE_BOOL"""
    p[0] = p[1]


def p_stmt_decl(p):
    """stmt : type ID SEMI"""
    p[0] = DeclNode(p[1], p[2], None, p.lineno(2))


def p_stmt_decl_init(p):
    """stmt : type ID ASSIGN expr SEMI"""
    p[0] = DeclNode(p[1], p[2], p[4], p.lineno(2))


def p_stmt_assign(p):
    """stmt : ID ASSIGN expr SEMI"""
    p[0] = AssignNode(p[1], p[3], p.lineno(1))


def p_stmt_if(p):
    """stmt : IF LPAREN expr RPAREN block %prec IFX"""
    p[0] = IfNode(p[3], p[5], None, p.lineno(1))


def p_stmt_if_else(p):
    """stmt : IF LPAREN expr RPAREN block ELSE block"""
    p[0] = IfNode(p[3], p[5], p[7], p.lineno(1))


def p_stmt_while(p):
    """stmt : WHILE LPAREN expr RPAREN block"""
    p[0] = WhileNode(p[3], p[5], p.lineno(1))


def p_stmt_read(p):
    """stmt : READ LPAREN ID RPAREN SEMI"""
    p[0] = ReadNode(p[3], p.lineno(1))


def p_stmt_print(p):
    """stmt : PRINT LPAREN expr RPAREN SEMI"""
    p[0] = PrintNode(p[3], p.lineno(1))


def p_stmt_error(p):
    """stmt : error SEMI"""
    p.parser.errok()  # sale del modo error ya: el siguiente error SÍ se reporta
    p[0] = None       # recuperación: descarta hasta el próximo ';'


def p_block(p):
    """block : LBRACE stmt_list RBRACE"""
    p[0] = p[2]


# ------------------------------------------------------------------
# Expresiones
# ------------------------------------------------------------------
def p_expr_binop(p):
    """expr : expr OR expr
            | expr AND expr
            | expr EQ expr
            | expr NEQ expr
            | expr LT expr
            | expr LE expr
            | expr GT expr
            | expr GE expr
            | expr PLUS expr
            | expr MINUS expr
            | expr TIMES expr
            | expr DIVIDE expr
            | expr MOD expr"""
    p[0] = BinOpNode(p[2], p[1], p[3], p.lineno(2))


def p_expr_uminus(p):
    """expr : MINUS expr %prec UMINUS"""
    p[0] = UnaryOpNode("-", p[2], p.lineno(1))


def p_expr_not(p):
    """expr : NOT expr"""
    p[0] = UnaryOpNode("!", p[2], p.lineno(1))


def p_expr_group(p):
    """expr : LPAREN expr RPAREN"""
    p[0] = p[2]


def p_expr_int(p):
    """expr : INTLIT"""
    p[0] = LiteralNode(p[1], "int", p.lineno(1))


def p_expr_float(p):
    """expr : FLOATLIT"""
    p[0] = LiteralNode(p[1], "float", p.lineno(1))


def p_expr_bool(p):
    """expr : TRUE
            | FALSE"""
    p[0] = LiteralNode(p[1], "bool", p.lineno(1))


def p_expr_var(p):
    """expr : ID"""
    p[0] = VarNode(p[1], p.lineno(1))


# ------------------------------------------------------------------
# Manejo de errores: se GUARDAN en una lista (no solo se imprimen)
# ------------------------------------------------------------------
_SIMBOLO = {
    "SEMI": ";", "LPAREN": "(", "RPAREN": ")", "LBRACE": "{", "RBRACE": "}", "ASSIGN": "=",
    "PLUS": "+", "MINUS": "-", "TIMES": "*", "DIVIDE": "/", "MOD": "%", "EQ": "==", "NEQ": "!=",
    "LT": "<", "LE": "<=", "GT": ">", "GE": ">=", "AND": "&&", "OR": "||", "NOT": "!",
    "ID": "identificador", "INTLIT": "entero", "FLOATLIT": "flotante", "$end": "fin de archivo",
}


def _esperados():
    try:
        estado = parser.statestack[-1]
        nombres = [t for t in parser.action[estado] if t not in ("error",)]
        if 0 < len(nombres) <= 6:
            return " (se esperaba: " + ", ".join(_SIMBOLO.get(n, n.lower()) for n in sorted(nombres)) + ")"
    except Exception:
        pass
    return ""


def p_error(p):
    if p is None:
        dato = _datos_actuales[0]
        syntax_errors.append(CompileError("sintáctico", "fin de archivo inesperado" + _esperados(),
                                          dato.count("\n") + 1, find_column(dato, len(dato))))
        return
    col = find_column(p.lexer.lexdata, p.lexpos)
    syntax_errors.append(CompileError("sintáctico",
                                      f"token inesperado '{p.value}' ({p.type})" + _esperados(),
                                      p.lineno, col))


_datos_actuales = [""]
parser = yacc.yacc(module=sys.modules[__name__], debug=False, write_tables=False)


def parse(source):
    """Tokeniza y parsea. Devuelve ParseResult(ast, tokens, errors)."""
    toks, _ = tokenize(source)          # solo para la tabla de tokens
    syntax_errors.clear()
    _datos_actuales[0] = source
    lx = build_lexer()                  # lexer nuevo: linea=1 y lex_errors vacío
    ast = parser.parse(source, lexer=lx)
    if ast is None:                     # error irrecuperable (p. ej. fin de archivo): AST vacío, nunca None
        ast = ProgramNode([])
    errores = sorted(list(lex_errors) + list(syntax_errors), key=lambda e: (e.line, e.column))
    return ParseResult(ast, toks, errores)


def generar_parser_out(carpeta=None):
    """Regenera parser.out (estados + conflictos) para la entrega."""
    carpeta = carpeta or os.path.dirname(os.path.abspath(__file__))
    yacc.yacc(module=sys.modules[__name__], debug=True, debugfile="parser.out",
              outputdir=carpeta, write_tables=False)


if __name__ == "__main__":
    if "--debug" in sys.argv:
        generar_parser_out()
        print("parser.out generado")
    elif len(sys.argv) > 1:
        r = parse(open(sys.argv[1], encoding="utf-8").read())
        print(r.ast)
        for e in r.errors:
            print(e)
