\# Pareja 1: Análisis léxico, gramática y AST



Módulos de FI-Lang con PLY (ply.lex y ply.yacc).



\## Archivos

\- ast\_nodes.py: contrato de nodos del AST (todos tienen lineno, children() y label()).

\- lexer.py: tokenizador con línea y columna.

\- parser.py: gramática LALR, recuperación de errores y parse().

\- parser.out: tabla de estados, 0 conflictos.

\- pruebas/: programas .fi válidos y con errores, más probar\_parser.py.



\## Uso

```python

from parser import parse

res = parse(codigo)   # res.ast, res.tokens, res.errors

```

\- res.tokens: lista de TokenInfo(type, lexeme, line, column).

\- res.errors: lista de CompileError(kind, message, line, column).

\- res.ast nunca es None; con errores puede ser un AST parcial.



\## Contratos para las otras parejas

\- Los cuerpos de if, else y while son listas de nodos; else\_body es None sin else.

\- LiteralNode.value es siempre un str con el lexema.

\- VarNode usa el atributo name.



\## Cómo probar

```

cd Pareja1\_lexer\_parser

pip install ply

python pruebas/probar\_parser.py

python parser.py --debug

```



\## Estado

\- \[x] Contrato AST, lexer y parser sin conflictos

\- \[x] Casos de prueba .fi

\- \[ ] Pendiente: por definir con la otra persona de la pareja

