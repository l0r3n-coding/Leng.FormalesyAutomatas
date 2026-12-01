import graphviz
import time


class ASTVisualizer:

    def __init__(self):
        self.dot = graphviz.Digraph(format="png")
        self.counter = 0

    def render(self, root_node, filename="ast_tree"):

        self.dot.clear()
        self.counter = 0

        self.dot.attr(
            "node",
            shape="box",
            style="rounded,filled",
            fillcolor="#EEF2FF",
            color="#002B7A"
        )

        self._add_node(root_node)

        return self.dot.render(
            filename=filename,
            cleanup=True
        )

    def _add_node(self, node):

        node_id = f"n{self.counter}"
        self.counter += 1

        self.dot.node(node_id, node.label())

        for etiqueta, hijo in node.children():

            child_id = self._add_node(hijo)

            self.dot.edge(
                node_id,
                child_id,
                label=etiqueta
            )

        return node_id


def render_ast_image(ast):

    visualizer = ASTVisualizer()

    return visualizer.render(
        ast,
        filename=f"ast_{time.time_ns()}"
    )