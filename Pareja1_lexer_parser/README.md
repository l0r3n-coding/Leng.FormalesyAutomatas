# Pareja 1: Análisis léxico, gramática y AST

Módulos de FI-Lang con PLY (ply.lex y ply.yacc).

## Archivos
- ast_nodes.py: contrato de nodos del AST (todos tienen lineno, children() y label()).
- lexer.py: tokenizador con línea y columna.
- parser.py: gramática LALR, recuperación de errores y parse().
- parser.out: tabla de estados, 0 conflictos.
- pruebas/: programas .fi válidos y con errores, más probar_parser.py.

## Uso
```python
from parser import parse
res = parse(codigo)   # res.ast, res.tokens, res.errors
```
- res.tokens: lista de TokenInfo(type, lexeme, line, column).
- res.errors: lista de CompileError(kind, message, line, column).
- res.ast nunca es None; con errores puede ser un AST parcial.

## Contratos para las otras parejas
- Los cuerpos de if, else y while son listas de nodos; else_body es None sin else.
- LiteralNode.value es siempre un str con el lexema.
- VarNode usa el atributo name.

## Cómo probar
```
cd Pareja1_lexer_parser
pip install ply
python pruebas/probar_parser.py
python parser.py --debug
```

## Estado
- [x] Contrato AST, lexer y parser sin conflictos
- [x] Casos de prueba .fi
- [x] Integración probada con el generador TAC (Pareja 2) y la interfaz Flet (Pareja 3)
- [x] Pruebas cruzadas: 3 programas .fi con errores (p1_error_1, p1_error_2, p1_error_3)

## Limitaciones conocidas
- La recuperación de errores en modo pánico puede generar errores en cascada.
- Un error al final del archivo devuelve un programa vacío (ProgramNode([])).

