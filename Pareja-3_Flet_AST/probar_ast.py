from pathlib import Path
import sys

CARPETA = Path(__file__).resolve().parent
PAREJA1 = CARPETA.parent / "Pareja1_lexer_parser"

sys.path.insert(0, str(PAREJA1))

from ast_visualizer import render_ast_image

from ast_nodes import (
    ProgramNode,
    DeclNode,
    AssignNode,
    BinOpNode,
    LiteralNode,
    VarNode,
    IfNode,
    WhileNode,
    PrintNode
)


# PRUEBA 1: Expresion aritmetica
# int x = 5 + 3 * 2;

ast1 = ProgramNode([
    DeclNode(
        "int",
        "x",
        BinOpNode(
            "+",
            LiteralNode("5", "int"),
            BinOpNode(
                "*",
                LiteralNode("3", "int"),
                LiteralNode("2", "int")
            )
        )
    )
])

print("Prueba 1:", render_ast_image(ast1))


# PRUEBA 2: Condicional if-else

ast2 = ProgramNode([
    IfNode(
        BinOpNode(
            ">",
            VarNode("x"),
            LiteralNode("0", "int")
        ),
        [
            PrintNode(VarNode("x"))
        ],
        [
            PrintNode(LiteralNode("0", "int"))
        ]
    )
])

print("Prueba 2:", render_ast_image(ast2))


# PRUEBA 3: Ciclo while

ast3 = ProgramNode([
    WhileNode(
        BinOpNode(
            ">",
            VarNode("x"),
            LiteralNode("0", "int")
        ),
        [
            AssignNode(
                "x",
                BinOpNode(
                    "-",
                    VarNode("x"),
                    LiteralNode("1", "int")
                )
            )
        ]
    )
])

print("Prueba 3:", render_ast_image(ast3))