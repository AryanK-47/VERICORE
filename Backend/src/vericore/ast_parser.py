import ast
import tokenize
from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True)
class ImportInfo:
    module: str
    names: list[str]
    line: int
    is_relative: bool


@dataclass(frozen=True)
class ParameterInfo:
    name: str
    annotation: str | None
    kind: str
    has_default: bool


@dataclass(frozen=True)
class FunctionInfo:
    name: str
    qualified_name: str
    parameters: list[ParameterInfo]
    return_annotation: str | None
    start_line: int
    end_line: int
    is_async: bool
    decorators: list[str]


@dataclass(frozen=True)
class ClassInfo:
    name: str
    qualified_name: str
    bases: list[str]
    start_line: int
    end_line: int
    decorators: list[str]


@dataclass
class ParseResult:
    file_path: str
    imports: list[ImportInfo] = field(default_factory=list)
    functions: list[FunctionInfo] = field(default_factory=list)
    classes: list[ClassInfo] = field(default_factory=list)
    syntax_error: str | None = None
    error_line: int | None = None
    error_column: int | None = None


def _annotation_to_string(node: ast.expr | None) -> str | None:
    if node is None:
        return None
    return ast.unparse(node)


def _get_parameters(args: ast.arguments) -> list[ParameterInfo]:
    parameters = []

    positional = args.posonlyargs + args.args
    defaults = [False] * (len(positional) - len(args.defaults))
    defaults += [True] * len(args.defaults)

    for index, argument in enumerate(positional):
        kind = (
            "positional_only"
            if index < len(args.posonlyargs)
            else "positional_or_keyword"
        )
        parameters.append(
            ParameterInfo(
                name=argument.arg,
                annotation=_annotation_to_string(argument.annotation),
                kind=kind,
                has_default=defaults[index],
            )
        )

    if args.vararg:
        parameters.append(
            ParameterInfo(
                name=args.vararg.arg,
                annotation=_annotation_to_string(args.vararg.annotation),
                kind="variadic_positional",
                has_default=False,
            )
        )

    for argument, default in zip(args.kwonlyargs, args.kw_defaults):
        parameters.append(
            ParameterInfo(
                name=argument.arg,
                annotation=_annotation_to_string(argument.annotation),
                kind="keyword_only",
                has_default=default is not None,
            )
        )

    if args.kwarg:
        parameters.append(
            ParameterInfo(
                name=args.kwarg.arg,
                annotation=_annotation_to_string(args.kwarg.annotation),
                kind="variadic_keyword",
                has_default=False,
            )
        )

    return parameters


class _CodeVisitor(ast.NodeVisitor):

    def __init__(self, result: ParseResult):
        self.result = result
        self.scope: list[str] = []

    def visit_Import(self, node: ast.Import) -> None:
        self.result.imports.append(
            ImportInfo(
                module="",
                names=[alias.name for alias in node.names],
                line=node.lineno,
                is_relative=False,
            )
        )

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        self.result.imports.append(
            ImportInfo(
                module=node.module or "",
                names=[alias.name for alias in node.names],
                line=node.lineno,
                is_relative=node.level > 0,
            )
        )

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        qualified_name = ".".join(self.scope + [node.name])
        self.result.classes.append(
            ClassInfo(
                name=node.name,
                qualified_name=qualified_name,
                bases=[ast.unparse(base) for base in node.bases],
                start_line=node.lineno,
                end_line=node.end_lineno or node.lineno,
                decorators=[ast.unparse(d) for d in node.decorator_list],
            )
        )

        self.scope.append(node.name)
        self.generic_visit(node)
        self.scope.pop()

    def _visit_function(
        self, node: ast.FunctionDef | ast.AsyncFunctionDef
    ) -> None:
        qualified_name = ".".join(self.scope + [node.name])
        self.result.functions.append(
            FunctionInfo(
                name=node.name,
                qualified_name=qualified_name,
                parameters=_get_parameters(node.args),
                return_annotation=_annotation_to_string(node.returns),
                start_line=node.lineno,
                end_line=node.end_lineno or node.lineno,
                is_async=isinstance(node, ast.AsyncFunctionDef),
                decorators=[ast.unparse(d) for d in node.decorator_list],
            )
        )

        self.scope.append(node.name)
        self.generic_visit(node)
        self.scope.pop()

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._visit_function(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._visit_function(node)


def parse_python_file(file_path: str | Path) -> ParseResult:
    path = Path(file_path)
    result = ParseResult(file_path=path.as_posix())

    with tokenize.open(path) as source_file:
        source = source_file.read()

    try:
        syntax_tree = ast.parse(source, filename=str(path))
    except SyntaxError as error:
        result.syntax_error = error.msg
        result.error_line = error.lineno
        result.error_column = error.offset
        return result

    visitor = _CodeVisitor(result)
    visitor.visit(syntax_tree)

    return result
