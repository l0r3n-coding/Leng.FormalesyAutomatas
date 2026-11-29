"""Contrato del AST de FI-Lang .
Pareja 1: Sanchez Carmona Irving Yael
Nieto Cabrera David Alberto

Reglas que todos los equipos pueden asumir:
  * Todos los nodos heredan de ASTNode y tienen `lineno`.
  * Los bloques (cuerpo de if / else / while y ProgramNode.statements) son LISTAS de nodos.
  * `else_body` es None cuando no hay else.
  * `LiteralNode.value` es siempre un str con el lexema ("10", "3.5", "true").
  * Cada nodo ofrece children() -> [(etiqueta_arista, nodo_hijo), ...] y label()
    para que el visualizador pueda recorrer cualquier nodo de forma genérica.
"""


class ASTNode:
    def __init__(self, lineno=0):
        self.lineno = lineno

    def children(self):
        """Lista de (etiqueta, nodo). Las listas se aplanan con etiqueta 'attr[i]'."""
        hijos = []
        for attr, val in vars(self).items():
            if attr == "lineno":
                continue
            if isinstance(val, list):
                hijos += [(f"{attr}[{i}]", v) for i, v in enumerate(val) if isinstance(v, ASTNode)]
            elif isinstance(val, ASTNode):
                hijos.append((attr, val))
        return hijos

    def label(self):
        """Texto que se dibuja dentro del nodo en la imagen."""
        return type(self).__name__

    def __repr__(self):
        datos = ", ".join(f"{k}={v!r}" for k, v in vars(self).items() if k != "lineno")
        return f"{type(self).__name__}({datos})"


class ProgramNode(ASTNode):
    def __init__(self, statements):
        super().__init__(1)
        self.statements = statements


class DeclNode(ASTNode):
    """int x = 10;  /  float y;   (expr es None si no hay inicialización)"""
    def __init__(self, var_type, var_name, expr=None, lineno=0):
        super().__init__(lineno)
        self.var_type = var_type      # 'int' | 'float' | 'bool'
        self.var_name = var_name
        self.expr = expr

    def label(self):
        return f"DeclNode\n({self.var_type} {self.var_name})"


class AssignNode(ASTNode):
    def __init__(self, var_name, expr, lineno=0):
        super().__init__(lineno)
        self.var_name = var_name
        self.expr = expr

    def label(self):
        return f"AssignNode\n({self.var_name})"


class BinOpNode(ASTNode):
    def __init__(self, op, left, right, lineno=0):
        super().__init__(lineno)
        self.op = op                  # + - * / % == != < <= > >= && ||
        self.left = left
        self.right = right

    def label(self):
        return f"BinOpNode\n({self.op})"


class UnaryOpNode(ASTNode):
    def __init__(self, op, operand, lineno=0):
        super().__init__(lineno)
        self.op = op                  # '-' | '!'
        self.operand = operand

    def label(self):
        return f"UnaryOpNode\n({self.op})"


class LiteralNode(ASTNode):
    def __init__(self, value, lit_type, lineno=0):
        super().__init__(lineno)
        self.value = value            # str: "10", "3.5", "true"
        self.lit_type = lit_type      # 'int' | 'float' | 'bool'

    def label(self):
        return f"LiteralNode\n({self.value})"


class VarNode(ASTNode):
    def __init__(self, name, lineno=0):
        super().__init__(lineno)
        self.name = name

    def label(self):
        return f"VarNode\n({self.name})"


class IfNode(ASTNode):
    def __init__(self, cond, then_body, else_body=None, lineno=0):
        super().__init__(lineno)
        self.cond = cond
        self.then_body = then_body    # lista de nodos
        self.else_body = else_body    # lista de nodos o None


class WhileNode(ASTNode):
    def __init__(self, cond, body, lineno=0):
        super().__init__(lineno)
        self.cond = cond
        self.body = body              # lista de nodos


class ReadNode(ASTNode):
    def __init__(self, var_name, lineno=0):
        super().__init__(lineno)
        self.var_name = var_name

    def label(self):
        return f"ReadNode\n({self.var_name})"


class PrintNode(ASTNode):
    def __init__(self, expr, lineno=0):
        super().__init__(lineno)
        self.expr = expr
