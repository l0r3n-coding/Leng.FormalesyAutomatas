# tac_exporter.py


def exportar_tac(tac_code: str, filename: str = "salida.tac") -> str:
    """
    Guarda el código TAC en un archivo .tac
    Devuelve la ruta del archivo generado.
    """
    with open(filename, "w", encoding="utf-8") as f:
        f.write("; --- Codigo TAC Generado ---\n")
        f.write(tac_code)
    return filename