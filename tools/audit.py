# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-11-22
# ---
import argparse
import ast
import fnmatch
import io
import re
import subprocess
import sys
import tokenize
from pathlib import Path


class RepoAuditor:
    def __init__(self, root, staged=False, skip=None, max_statements=3, max_lines=250):
        self.root = Path(root).resolve()
        self.staged = staged
        self.max_statements = max_statements
        self.max_lines = max_lines
        self.skip = skip or []
        self.skip_dirs = {".git", "node_modules", ".venv", "target", "out", "dist", "vendor", "__pycache__", ".ruff_cache"}
        self.prefix_by_suffix = {".py": "#", ".java": "//", ".rs": "//", ".c": "//", ".cpp": "//", ".cc": "//", ".h": "//", ".hpp": "//", ".go": "//", ".js": "//", ".mjs": "//", ".ts": "//", ".tsx": "//"}
        self.type_pattern_by_suffix = {
            ".java": re.compile(r"^(public\s+|final\s+|abstract\s+)*(class|interface|enum|record)\s"),
            ".rs": re.compile(r"^(pub(\([a-z]+\))?\s+)?(struct|enum|trait)\s"),
            ".cpp": re.compile(r"^(class|struct)\s+\w+"),
            ".hpp": re.compile(r"^(class|struct)\s+\w+"),
            ".h": re.compile(r"^(class|struct)\s+\w+"),
            ".cc": re.compile(r"^(class|struct)\s+\w+"),
        }
        self.header_labels = ("Owner:", "Contributors:", "Last modified:")
        self.findings = []

    def _add(self, path, line, rule, text):
        self.findings.append(f"{path}:{line}: {rule}: {text}")

    def _git_names(self):
        args = ["diff", "--cached", "--name-only", "--diff-filter=ACM"] if self.staged else ["ls-files"]
        result = subprocess.run(["git", *args], cwd=self.root, capture_output=True, text=True)
        return result.stdout.splitlines() if result.returncode == 0 else []

    def _walk_names(self):
        return [str(p.relative_to(self.root)) for p in self.root.rglob("*") if p.is_file() and not self.skip_dirs & set(p.parts)]

    def _wanted(self, name):
        return Path(name).suffix in self.prefix_by_suffix and not any(fnmatch.fnmatch(name, glob) for glob in self.skip)

    def _files(self):
        names = self._git_names()
        names = names or ([] if self.staged else self._walk_names())
        return [name for name in names if self._wanted(name)]

    def _header_ok(self, lines, prefix):
        head = lines[:5]
        fenced = len(head) == 5 and head[0] == f"{prefix} ---" and head[4] == f"{prefix} ---"
        return fenced and all(head[i + 1].startswith(f"{prefix} {label}") for i, label in enumerate(self.header_labels))

    def _check_header(self, path, lines, prefix):
        if not self._header_ok(lines, prefix):
            self._add(path, 1, "header", "missing or malformed owner header")

    def _package_chain(self, folder):
        is_package = (folder / "__init__.py").exists() and folder != self.root
        return self._package_chain(folder.parent) + [folder.name] if is_package else []

    def _classes(self, tree):
        return [n for n in tree.body if isinstance(n, ast.ClassDef)]

    def _is_init(self, path):
        return Path(path).name == "__init__.py"

    def _parse(self, path, source):
        try:
            return ast.parse(source)
        except SyntaxError as error:
            self._add(path, error.lineno or 1, "syntax", error.msg)

    def _check_one_class(self, path, tree):
        classes = self._classes(tree)
        if len(classes) > 1 or (self._is_init(path) and classes):
            self._add(path, classes[-1].lineno, "one-class", "more than one class in file")

    def _check_top_node(self, path, node):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            self._add(path, node.lineno, "free-function", node.name)
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            self._add(path, node.lineno, "module-constant", "top-level assignment")

    def _check_module_level(self, path, tree):
        if self._is_init(path):
            return
        for node in tree.body:
            self._check_top_node(path, node)

    def _check_method(self, path, method):
        if method.name != "__init__" and len(method.body) > self.max_statements:
            self._add(path, method.lineno, "granular", f"{method.name} has {len(method.body)} statements, max {self.max_statements}")

    def _check_granularity(self, path, cls):
        if not self.max_statements:
            return
        methods = [n for n in cls.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        for method in methods[:-1]:
            self._check_method(path, method)

    def _check_granular_all(self, path, tree):
        for cls in self._classes(tree):
            self._check_granularity(path, cls)

    def _check_structure(self, path, tree):
        self._check_one_class(path, tree)
        self._check_module_level(path, tree)
        self._check_granular_all(path, tree)

    def _check_docstring(self, path, node):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and ast.get_docstring(node):
            self._add(path, getattr(node, "lineno", 1), "docstring", "docstrings are not allowed")

    def _check_token(self, path, token):
        if token.type == tokenize.COMMENT and token.start[0] > 5:
            self._add(path, token.start[0], "comment", token.string[:40])

    def _check_noise(self, path, tree, source):
        for node in ast.walk(tree):
            self._check_docstring(path, node)
        for token in tokenize.generate_tokens(io.StringIO(source).readline):
            self._check_token(path, token)

    def _exported(self, tree):
        return {(n.module, a.name) for n in tree.body if isinstance(n, ast.ImportFrom) and n.level == 0 for a in n.names}

    def _check_export(self, path, exported, module, class_name):
        if (module, class_name) not in exported:
            self._add(path, 1, "init-export", f"{class_name} from {module} is not re-exported")

    def _check_sibling(self, path, name, exported, sibling):
        if sibling.name == "__init__.py":
            return
        module = f"{name}.{sibling.stem}"
        for node in self._classes(ast.parse(sibling.read_text(encoding="utf-8"))):
            self._check_export(path, exported, module, node.name)

    def _check_exports(self, path, tree, file_path):
        name = ".".join(self._package_chain(file_path.parent))
        exported = self._exported(tree)
        for sibling in sorted(file_path.parent.glob("*.py")):
            self._check_sibling(path, name, exported, sibling)

    def _check_root_init(self, path, tree):
        if tree.body:
            self._add(path, 1, "init-export", "root package __init__ must contain the header only")

    def _check_init(self, path, tree):
        file_path = self.root / path
        if not (file_path.parent.parent / "__init__.py").exists():
            return self._check_root_init(path, tree)
        self._check_exports(path, tree, file_path)

    def _check_tree(self, path, source, tree):
        self._check_structure(path, tree)
        self._check_noise(path, tree, source)
        if self._is_init(path):
            self._check_init(path, tree)

    def _check_python(self, path, source):
        tree = self._parse(path, source)
        if tree:
            self._check_tree(path, source, tree)

    def _check_text(self, path, lines, suffix):
        pattern = self.type_pattern_by_suffix.get(suffix)
        if pattern and sum(1 for line in lines if pattern.match(line)) > 1:
            self._add(path, 1, "one-class", "more than one top-level type in file")
        for number, line in enumerate(lines[5:], start=6):
            if line.lstrip().startswith("//"):
                self._add(path, number, "comment", line.strip()[:40])

    def _check_language(self, path, source):
        if Path(path).suffix == ".py":
            self._check_python(path, source)
        else:
            self._check_text(path, source.splitlines(), Path(path).suffix)

    def _check_size(self, path, lines):
        if self.max_lines and len(lines) > self.max_lines:
            self._add(path, 1, "file-size", f"{len(lines)} lines, max {self.max_lines}")

    def _check_common(self, path, source):
        lines = source.splitlines()
        self._check_header(path, lines, self.prefix_by_suffix[Path(path).suffix])
        self._check_size(path, lines)

    def _audit_file(self, path):
        source = (self.root / path).read_text(encoding="utf-8", errors="replace")
        self._check_common(path, source)
        self._check_language(path, source)

    def _report(self):
        for finding in self.findings:
            print(finding)
        print(f"{len(self.findings)} finding(s)")

    def run(self):
        for path in self._files():
            self._audit_file(path)
        self._report()
        return 1 if self.findings else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", nargs="?", default=".")
    parser.add_argument("--staged", action="store_true")
    parser.add_argument("--skip", action="append", default=[])
    parser.add_argument("--max-statements", type=int, default=3)
    parser.add_argument("--max-lines", type=int, default=250)
    options = parser.parse_args()
    sys.exit(RepoAuditor(options.root, options.staged, options.skip, options.max_statements, options.max_lines).run())
