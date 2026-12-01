from parser import parse
from ast_visualizer import render_ast_image

codigo = """
int x = 5
int y = 10;
x = y @ 2;
"""

# Analizar el codigo fuente
res = parse(codigo)

# Mostrar los tokens
print("TOKENS:")

for token in res.tokens:
    print(token.type, token.lexeme,
          token.line, token.column)

# Comprobar si existen errores
if res.errors:
    print("\nERRORES:")

    for error in res.errors:
        print(error)

else:
    print("\nAnalisis correcto")

    # Generar la imagen del AST
    ruta = render_ast_image(res.ast)

    print("Imagen generada:", ruta)