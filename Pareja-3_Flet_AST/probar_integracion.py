
from pathlib import Path
import sys

# Rutas del proyecto
CARPETA = Path(__file__).resolve().parent
PAREJA1 = CARPETA.parent / "Pareja1_lexer_parser"

sys.path.insert(0, str(PAREJA1))

from parser import parse
from ast_visualizer import ASTVisualizer

# Carpeta de evidencias
EVIDENCIAS = CARPETA / "evidencias_ast" / "02_pruebas_integracion"
EVIDENCIAS.mkdir(parents=True, exist_ok=True)

PRUEBAS = PAREJA1 / "pruebas"


def probar_archivo(archivo):

    codigo = archivo.read_text(encoding="utf-8")

    print("\n" + "=" * 50)
    print("ARCHIVO:", archivo.name)

    # Analizar codigo fuente
    res = parse(codigo)

    # Mostrar tokens
    print("\nTOKENS:")

    for token in res.tokens:
        print(token.type, token.lexeme,
              token.line, token.column)

    # Mostrar errores
    print("\nERRORES:")

    if res.errors:
        for error in res.errors:
            print(error)
    else:
        print("Analisis correcto")

    # Generar AST completo o parcial
    if res.ast is not None:

        visualizer = ASTVisualizer()

        nombre = EVIDENCIAS / f"ast_{archivo.stem}"

        ruta = visualizer.render(
            res.ast,
            filename=str(nombre)
        )

        print("\nImagen generada:", ruta)


# Ejecutar todos los archivos de prueba
archivos = sorted(PRUEBAS.glob("*.fi"))

if not archivos:
    print("No se encontraron archivos de prueba")

for archivo in archivos:
    probar_archivo(archivo)
