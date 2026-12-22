from pathlib import Path

import libcst as cst

from django_new.formatters.python import format_string
from django_new.transformer.operations import Operation


class PythonOperation(Operation):
    """Base class for all Python operations"""

    def can_handle(self, path: Path) -> bool:
        return path.suffix.lower() == ".py"

    def format(self, content: str) -> str:
        return format_string(content)


class AppendToList(PythonOperation):
    """Append a value to a Python list, supporting nested class traversal"""

    class AddToListTransformer(cst.CSTTransformer):
        """CST transformer to add items to a list, supporting nested class traversal"""

        def __init__(self, name: str, value: str, position: int | None, after: str | None):
            self.name = name.split(".")
            self.value = value
            self.position = position
            self.after = after
            self.found = False
            self.current_name = []

        def visit_ClassDef(self, node: cst.ClassDef) -> bool | None:  # noqa: N802
            self.current_name.append(node.name.value)

            return True

        def leave_ClassDef(self, _: cst.ClassDef, updated_node: cst.CSTNode) -> cst.CSTNode:  # noqa: N802
            if self.current_name:
                self.current_name.pop()

            return updated_node

        def leave_Assign(self, _: cst.Assign, updated_node: cst.Assign) -> cst.CSTNode:  # noqa: N802
            # Skip if we're not at the right path depth
            # For nested attributes, the path length should match the current name parts
            # e.g., for 'Settings.INSTALLED_APPS', we want to match when current_name is ['Settings']
            if len(self.current_name) != len(self.name) - 1:
                return updated_node

            # Check if this is an assignment to our target list
            target = updated_node.targets[0].target

            # Handle direct name access (e.g., INSTALLED_APPS)
            if isinstance(target, cst.Name):
                target_name = target.value

                # If we're in a class context, we need to check if the class name matches
                if self.current_name and self.current_name[0] == self.name[0]:
                    if target_name == self.name[-1] and isinstance(updated_node.value, cst.List):
                        self.found = True

                        return self._add_to_list_node(updated_node)

                # If not in a class context, just match the name
                elif len(self.name) == 1 and target_name == self.name[0] and isinstance(updated_node.value, cst.List):
                    self.found = True

                    return self._add_to_list_node(updated_node)

            # Handle nested attributes (e.g., Settings.INSTALLED_APPS)
            elif isinstance(target, cst.Attribute):
                # Check if the attribute path matches our target
                attr_parts = []
                node = target

                while isinstance(node, cst.Attribute):
                    attr_parts.append(node.attr.value)
                    node = node.value

                if isinstance(node, cst.Name):
                    attr_parts.append(node.value)
                    attr_parts.reverse()  # Reverse to get the correct order

                    # Check if the full path matches our target
                    if ".".join(attr_parts) == ".".join(self.name) and isinstance(updated_node.value, cst.List):
                        self.found = True
                        return self._add_to_list_node(updated_node)

            return updated_node

        def _add_to_list_node(self, node):
            """Add the value to the list node"""

            # Parse the value as a CST element
            value_node = cst.parse_expression(self.value)

            # Get existing elements
            elements = list(node.value.elements)

            # Preserve the existing list's trailing-comma style so that formatters
            # keep multi-line lists expanded instead of collapsing them.
            has_trailing_comma = bool(elements) and isinstance(elements[-1].comma, cst.Comma)
            new_element = cst.Element(
                value=value_node, comma=cst.Comma() if has_trailing_comma else cst.MaybeSentinel.DEFAULT
            )

            # Insert at position
            if self.after:
                insert_pos = 0
                for i, element in enumerate(elements):
                    # Get the code for the element value to compare
                    element_code = cst.Module([]).code_for_node(element.value).strip()
                    if element_code == self.after:
                        insert_pos = i + 1
                        break
                elements.insert(insert_pos, new_element)
            elif self.position is None:
                elements.append(new_element)
            elif self.position < 0:
                # Negative indexing
                insert_pos = len(elements) + self.position + 1
                elements.insert(max(0, insert_pos), new_element)
            else:
                elements.insert(min(self.position, len(elements)), new_element)

            # Return updated node
            return node.with_changes(value=node.value.with_changes(elements=elements))

    def __init__(self, name: str, value: str, position: int | None = None, after: str | None = None):
        self.name = name
        self.value = value
        self.position = position
        self.after = after

    def description(self) -> str:
        if self.after:
            return f"Append {self.value} to {self.name} after {self.after}"
        pos = f" at position {self.position}" if self.position is not None else ""

        return f"Append {self.value} to {self.name}{pos}"

    def apply(self, content: str) -> str:
        """Add a value to a list in Python code"""

        tree = cst.parse_module(content)
        transformer = self.AddToListTransformer(self.name, self.value, self.position, self.after)
        modified_tree = tree.visit(transformer)

        if not transformer.found:
            raise ValueError(f"List '{self.name}' not found in file")

        return modified_tree.code
