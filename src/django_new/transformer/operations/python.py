from pathlib import Path

import libcst as cst
from libcst.codemod import CodemodContext
from libcst.codemod.visitors import AddImportsVisitor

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

            new_element = cst.Element(value=value_node)

            # Find the position to insert at
            if self.after:
                index = 0
                for i, element in enumerate(elements):
                    # Get the code for the element value to compare
                    element_code = cst.Module([]).code_for_node(element.value).strip()
                    if element_code == self.after:
                        index = i + 1
                        break
            elif self.position is None:
                index = len(elements)
            elif self.position < 0:
                # Negative indexing
                index = max(0, len(elements) + self.position + 1)
            else:
                index = min(self.position, len(elements))

            return node.with_changes(value=self._insert_element(node.value, index, new_element))

        def _insert_element(self, list_node: cst.List, index: int, new_element: cst.Element) -> cst.List:
            """Insert an element, matching how the existing elements are laid out"""

            elements = list(list_node.elements)

            if not elements:
                return list_node.with_changes(elements=[new_element])

            separator = self._get_separator(list_node)

            if index < len(elements):
                elements.insert(index, new_element.with_changes(comma=cst.Comma(whitespace_after=separator)))

                return list_node.with_changes(elements=elements)

            # The new element is last, so it takes over the current last element's trailing comma (or lack of one)
            last_element = elements[-1]
            new_element = new_element.with_changes(comma=last_element.comma)
            rbracket = list_node.rbracket
            before_rbracket = rbracket.whitespace_before

            if isinstance(separator, cst.ParenthesizedWhitespace) and isinstance(
                before_rbracket, cst.ParenthesizedWhitespace
            ):
                # Comments after the last element are stored on the bracket; keep them next to that element
                separator = before_rbracket.with_changes(indent=separator.indent, last_line=separator.last_line)
                rbracket = rbracket.with_changes(
                    whitespace_before=before_rbracket.with_changes(first_line=cst.TrailingWhitespace(), empty_lines=[])
                )

            elements[-1] = last_element.with_changes(comma=cst.Comma(whitespace_after=separator))

            return list_node.with_changes(elements=[*elements, new_element], rbracket=rbracket)

        def _get_separator(self, list_node: cst.List) -> cst.BaseParenthesizableWhitespace:
            """Get the whitespace between elements: a newline and indent for multi-line lists, otherwise a space"""

            candidates = [list_node.lbracket.whitespace_after]
            candidates.extend(e.comma.whitespace_after for e in list_node.elements if isinstance(e.comma, cst.Comma))

            for whitespace in candidates:
                if isinstance(whitespace, cst.ParenthesizedWhitespace):
                    return cst.ParenthesizedWhitespace(indent=whitespace.indent, last_line=whitespace.last_line)

            return cst.SimpleWhitespace(" ")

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


class AddImport(PythonOperation):
    """Add an import, e.g. `import os` or `from django.urls import include`, if it is missing"""

    def __init__(self, module: str, name: str | None = None):
        self.module = module
        self.name = name

    def description(self) -> str:
        if self.name:
            return f"Import {self.name} from {self.module}"

        return f"Import {self.module}"

    def apply(self, content: str) -> str:
        context = CodemodContext()
        AddImportsVisitor.add_needed_import(context, self.module, self.name)

        return AddImportsVisitor(context).transform_module(cst.parse_module(content)).code


class AssignVariable(PythonOperation):
    """Replace the value of an existing top-level variable"""

    class AssignVariableTransformer(cst.CSTTransformer):
        def __init__(self, name: str, value: str):
            self.name = name
            self.value = value
            self.found = False

        def visit_ClassDef(self, _: cst.ClassDef) -> bool:  # noqa: N802
            return False

        def visit_FunctionDef(self, _: cst.FunctionDef) -> bool:  # noqa: N802
            return False

        def leave_Assign(self, _: cst.Assign, updated_node: cst.Assign) -> cst.CSTNode:  # noqa: N802
            for target in updated_node.targets:
                if isinstance(target.target, cst.Name) and target.target.value == self.name:
                    self.found = True

                    return updated_node.with_changes(value=cst.parse_expression(self.value))

            return updated_node

    def __init__(self, name: str, value: str):
        self.name = name
        self.value = value

    def description(self) -> str:
        return f"Assign {self.value} to {self.name}"

    def apply(self, content: str) -> str:
        transformer = self.AssignVariableTransformer(self.name, self.value)
        modified_tree = cst.parse_module(content).visit(transformer)

        if not transformer.found:
            raise ValueError(f"Variable '{self.name}' not found in file")

        return modified_tree.code


class AddVariable(PythonOperation):
    """Add a top-level variable on the line after another top-level variable"""

    def __init__(self, name: str, value: str, after: str):
        self.name = name
        self.value = value
        self.after = after

    def description(self) -> str:
        return f"Add {self.name} after {self.after}"

    def apply(self, content: str) -> str:
        module = cst.parse_module(content)
        body = list(module.body)

        for index, statement in enumerate(body):
            if self._assigns_after(statement):
                body.insert(index + 1, cst.parse_statement(f"{self.name} = {self.value}\n"))

                return module.with_changes(body=body).code

        raise ValueError(f"Variable '{self.after}' not found in file")

    def _assigns_after(self, statement: cst.CSTNode) -> bool:
        if not isinstance(statement, cst.SimpleStatementLine):
            return False

        return any(
            isinstance(target.target, cst.Name) and target.target.value == self.after
            for node in statement.body
            if isinstance(node, cst.Assign)
            for target in node.targets
        )


class AddFunctionCall(PythonOperation):
    """Add a top-level function before another function, and call it at the start of that function"""

    def __init__(self, function: str, caller: str):
        self.function = cst.ensure_type(cst.parse_statement(function), cst.FunctionDef)
        self.caller = caller

    def description(self) -> str:
        return f"Call {self.function.name.value} in {self.caller}"

    def apply(self, content: str) -> str:
        module = cst.parse_module(content)
        body = list(module.body)

        for index, statement in enumerate(body):
            if isinstance(statement, cst.FunctionDef) and statement.name.value == self.caller:
                caller_body = list(statement.body.body)
                position = 1 if statement.get_docstring() is not None else 0
                caller_body.insert(position, cst.parse_statement(f"{self.function.name.value}()"))

                function = self.function.with_changes(leading_lines=[cst.EmptyLine(), cst.EmptyLine()])
                caller = statement.with_changes(body=statement.body.with_changes(body=caller_body))
                body[index : index + 1] = [function, caller]

                return module.with_changes(body=body).code

        raise ValueError(f"Function '{self.caller}' not found in file")
