"""Corre el lexer+parser sobre todos los .fi de esta carpeta y muestra el resultado.
Pareja 1: Sanchez Carmona Irving Yael
Nieto Cabrera David Alberto"""
import glob, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from parser import parse

for ruta in sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "*.fi"))):
    r = parse(open(ruta, encoding="utf-8").read())
    print(f"\n=== {os.path.basename(ruta)}: {len(r.tokens)} tokens, "
          f"{len(r.ast.statements) if r.ast else 0} sentencias, {len(r.errors)} errores")
    for e in r.errors:
        print("   ", e)
