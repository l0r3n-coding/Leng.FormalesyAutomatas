#Interfaz gráfica de FI-Lang con Flet.
#Pareja 3: integra el parser (Pareja 1) y el visualizador AST.

#Requisitos: pip install flet ply graphviz  +  Graphviz instalado en el sistema (comando `dot`)

import base64
import os
import sys

# Carpeta 
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "Pareja1_lexer_parser"))

import flet as ft

from parser import parse                      # Pareja 1
from ast_visualizer import render_ast_image   # devuelve la ruta de un PNG

BotonRelleno = getattr(ft, "ElevatedButton", None) or ft.Button  # Flet viejo / nuevo

AZUL = "#002B7A"
PIXEL = ("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==")
FONDO_AZUL = "#EEF2FF"

CODIGO_EJEMPLO = """int x = 10;
float y = 2.5;
bool ok = true;

while (x > 0) {
    if (x % 2 == 0) {
        print(x);
    } else {
        y = y * 2.0;
    }
    x = x - 1;
}
"""

def borde():
    try:
        return ft.Border.all(1, AZUL)       # Flet >= 0.80
    except AttributeError:
        return ft.border.all(1, AZUL)       # Flet < 0.80


def boton(clase, texto, **kwargs):
    try:
        return clase(content=texto, **kwargs)   # Flet >= 0.80
    except TypeError:
        return clase(text=texto, **kwargs)      # Flet < 0.80


def poner_imagen(img, b64):
    if hasattr(img, "src_base64"):
        img.src_base64 = b64   # Flet < 0.80
    else:
        img.src = b64          # Flet >= 0.80


def poner_texto(btn, texto):
    if hasattr(btn, "content"):
        btn.content = texto
    else:
        btn.text = texto


def main(page: ft.Page):
    page.title = "FI-Lang | Visualizador de AST"
    page.padding = 15
    page.theme_mode = ft.ThemeMode.LIGHT

    # controles
    editor = ft.TextField(
        value=CODIGO_EJEMPLO,
        multiline=True,
        min_lines=22,
        max_lines=22,
        expand=True,
        label="Código fuente",
        text_style=ft.TextStyle(font_family="Consolas"),
    )

    estado = ft.Text("Listo.", size=13)

    # vista AST
    try:
        imagen = ft.Image(src_base64=PIXEL)   # Flet < 0.80
    except TypeError:
        imagen = ft.Image(src=PIXEL)          # Flet >= 0.80
    hay_imagen = [False]
    try:
        imagen.fit = ft.BoxFit.NONE          # Flet >= 0.80
    except AttributeError:
        imagen.fit = ft.ImageFit.NONE        # Flet < 0.80
    visor = ft.InteractiveViewer(content=imagen, min_scale=0.1, max_scale=5, expand=True)
    vista_ast = ft.Container(visor, expand=True, border=borde(), border_radius=8, padding=5)

    # vista Tokens
    tabla_tokens = ft.DataTable(
        columns=[ft.DataColumn(ft.Text(c, weight=ft.FontWeight.BOLD))
                 for c in ("Tipo", "Lexema", "Línea", "Columna")],
        rows=[],
        heading_row_color=FONDO_AZUL,
    )
    vista_tokens = ft.Container(
        ft.Column([tabla_tokens], scroll=ft.ScrollMode.AUTO, expand=True),
        expand=True, visible=False, border=borde(), border_radius=8, padding=5,
    )

    #Vista Errores
    lista_errores = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True)
    vista_errores = ft.Container(lista_errores, expand=True, visible=False,
                                 border=borde(), border_radius=8, padding=10)

    vistas = {"ast": vista_ast, "tokens": vista_tokens, "errores": vista_errores}
    botones = {}

    def mostrar(nombre):
        for k, v in vistas.items():
            v.visible = (k == nombre)
        for k, b in botones.items():
            b.style = ft.ButtonStyle(
                bgcolor=AZUL if k == nombre else FONDO_AZUL,
                color="white" if k == nombre else AZUL,
            )
        page.update()

    botones["ast"] = boton(BotonRelleno, "Árbol AST", on_click=lambda e: mostrar("ast"))
    botones["tokens"] = boton(BotonRelleno, "Tokens", on_click=lambda e: mostrar("tokens"))
    botones["errores"] = boton(BotonRelleno, "Errores", on_click=lambda e: mostrar("errores"))

    # Logica
    def cargar_imagen(ast):
        """Genera el PNG con el visualizador y lo muestra."""
        ruta = render_ast_image(ast)
        try:
            with open(ruta, "rb") as f:
                b64 = base64.b64encode(f.read()).decode()
        finally:
            if os.path.exists(ruta):
                os.remove(ruta)  # evita acumular PNGs
        poner_imagen(imagen, b64)
        hay_imagen[0] = True

    def on_analizar(e):
        codigo = editor.value or ""
        lista_errores.controls.clear()
        tabla_tokens.rows.clear()
        poner_imagen(imagen, PIXEL)
        hay_imagen[0] = False
        aviso_extra = ""

        try:
            res = parse(codigo)
        except Exception as ex:
            lista_errores.controls.append(ft.Text(f"Error interno del parser: {ex}", color="red"))
            estado.value = "Falló el análisis."
            poner_texto(botones["errores"], "Errores (!)")
            mostrar("errores")
            return

        for t in res.tokens:
            tabla_tokens.rows.append(ft.DataRow(cells=[
                ft.DataCell(ft.Text(t.type)),
                ft.DataCell(ft.Text(str(t.lexeme))),
                ft.DataCell(ft.Text(str(t.line))),
                ft.DataCell(ft.Text(str(t.column))),
            ]))

        for err in res.errors:
            color = "#B00020" if err.kind == "sintáctico" else "#B25E00"
            lista_errores.controls.append(ft.Text(str(err), color=color, selectable=True))
        if not res.errors:
            lista_errores.controls.append(ft.Text("Sin errores.", color="green"))

        try:
            cargar_imagen(res.ast)
        except Exception as ex:
            aviso_extra = f" No se pudo generar la imagen: {ex}"
            lista_errores.controls.append(ft.Text(
                f"No se pudo generar la imagen del AST: {ex}\n"
                "Verifica que Graphviz esté instalado y que `dot` esté en el PATH.",
                color="red", selectable=True))

        n = len(res.errors)
        poner_texto(botones["errores"], f"Errores ({n})" if n else "Errores")
        estado.value = (f"{len(res.tokens)} tokens, {n} error(es)."
                        + (" AST parcial." if n else "") + aviso_extra)
        estado.color = "#B00020" if (n or aviso_extra) else "green"

        mostrar("errores" if (aviso_extra and not hay_imagen[0]) else "ast")

    def on_limpiar(e):
        editor.value = ""
        lista_errores.controls.clear()
        tabla_tokens.rows.clear()
        poner_imagen(imagen, PIXEL)
        hay_imagen[0] = False
        poner_texto(botones["errores"], "Errores")
        estado.value = "Listo."
        estado.color = None
        page.update()

    # Layout
    btn_analizar = boton(BotonRelleno, "Analizar", on_click=on_analizar,
                         style=ft.ButtonStyle(bgcolor=AZUL, color="white"))
    btn_limpiar = boton(ft.OutlinedButton, "Limpiar", on_click=on_limpiar)

    panel_izq = ft.Column(
        expand=2,
        controls=[editor, ft.Row([btn_analizar, btn_limpiar]), estado],
    )

    panel_der = ft.Column(
        expand=3,
        controls=[
            ft.Row([botones["ast"], botones["tokens"], botones["errores"]]),
            ft.Column([vista_ast, vista_tokens, vista_errores], expand=True),
        ],
    )

    page.add(ft.Row([panel_izq, panel_der], expand=True,
                    vertical_alignment=ft.CrossAxisAlignment.START))
    mostrar("ast")


if __name__ == "__main__":
    if hasattr(ft, "run"):
        ft.run(main)            # Flet >= 0.80
    else:
        ft.app(target=main)     # Flet < 0.80
