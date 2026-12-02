# tac_generator.py
from ast_nodes import (ProgramNode, DeclNode, AssignNode, BinOpNode, UnaryOpNode,
                       LiteralNode, VarNode, IfNode, WhileNode, ReadNode, PrintNode)

class TACGenerator:
    def __init__(self):
        self.instructions = []
        self.temp_count = 0
        self.label_count = 0

    def new_temp(self):
        t = f"t{self.temp_count}"
        self.temp_count += 1
        return t

    def new_label(self):
        lbl = f"L{self.label_count}"
        self.label_count += 1
        return lbl

    def generate(self, root_node):
        """Punto de entrada principal para generar el TAC desde el AST."""
        self.instructions = []
        self.temp_count = 0
        self.label_count = 0
        self.visit(root_node)
        return "\n".join(self.instructions)

    def visit(self, node):
        if node is None: 
            return None
        method_name = f"visit_{type(node).__name__}"
        method = getattr(self, method_name, self.generic_visit)
        return method(node)

    def generic_visit(self, node):
        """Fallback por si se añade un nodo nuevo y se olvida el método."""
        raise Exception(f"No hay método visit_{type(node).__name__} en TACGenerator")

    # ---------------- SENTENCIAS Y BLOQUES ----------------

    def visit_ProgramNode(self, node):
        for stmt in node.statements:
            if stmt is not None:  
                self.visit(stmt)

    def visit_DeclNode(self, node):
        if node.expr is not None:
            val_addr = self.visit(node.expr)
            self.instructions.append(f"{node.var_name} = {val_addr}")

    def visit_AssignNode(self, node):
        val_addr = self.visit(node.expr)
        self.instructions.append(f"{node.var_name} = {val_addr}")

    def visit_IfNode(self, node):
        l_else = self.new_label()
        l_end = self.new_label()
        
        cond_addr = self.visit(node.cond)
        self.instructions.append(f"ifFalse {cond_addr} goto {l_else}")
        
        for s in node.then_body:
            if s is not None: 
                self.visit(s)
            
        self.instructions.append(f"goto {l_end}")
        self.instructions.append(f"{l_else}:")
        
        if node.else_body:
            for s in node.else_body:
                if s is not None: 
                    self.visit(s)
                    
        self.instructions.append(f"{l_end}:")

    def visit_WhileNode(self, node):
        l_start = self.new_label()
        l_end = self.new_label()
        
        self.instructions.append(f"{l_start}:")
        cond_addr = self.visit(node.cond)
        self.instructions.append(f"ifFalse {cond_addr} goto {l_end}")
        
        for s in node.body:
            if s is not None: 
                self.visit(s)
            
        self.instructions.append(f"goto {l_start}")
        self.instructions.append(f"{l_end}:")

    def visit_ReadNode(self, node):
        self.instructions.append(f"read {node.var_name}")

    def visit_PrintNode(self, node):
        addr = self.visit(node.expr)
        self.instructions.append(f"print {addr}")

    # ---------------- EXPRESIONES ----------------

    def visit_BinOpNode(self, node):
        l_addr = self.visit(node.left)
        r_addr = self.visit(node.right)
        t = self.new_temp()
        self.instructions.append(f"{t} = {l_addr} {node.op} {r_addr}")
        return t

    def visit_UnaryOpNode(self, node):
        addr = self.visit(node.operand)
        t = self.new_temp()
        self.instructions.append(f"{t} = {node.op} {addr}")
        return t

    def visit_LiteralNode(self, node):
        return str(node.value)

    def visit_VarNode(self, node):
        return node.name  # <-- ESTO FALTABA EN TU CÓDIGO
        return node.name
