# ---
# Owner: Krinxy <dominic.bechtold@icloud.com>
# Contributors: Krinxy <dominic.bechtold@icloud.com>
# Last modified: 2026-11-22
# ---
import subprocess
import sys
from datetime import date
from pathlib import Path


class HeaderStamper:
    def __init__(self, check_only=False):
        self.check_only = check_only
        self.comment_prefix_by_suffix = {
            ".py": "#",
            ".rs": "//",
            ".java": "//",
            ".c": "//",
            ".cpp": "//",
            ".cc": "//",
            ".h": "//",
            ".hpp": "//",
            ".go": "//",
            ".js": "//",
            ".mjs": "//",
            ".ts": "//",
            ".tsx": "//",
        }
        self.today = date.today().isoformat()
        self.committer_entry = f"{self._git_config('user.name')} <{self._git_config('user.email')}>"

    def _git_config(self, key):
        return subprocess.run(["git", "config", "--get", key], capture_output=True, text=True).stdout.strip()

    def _git_lines(self, *args):
        return [line for line in subprocess.run(["git", *args], capture_output=True, text=True).stdout.splitlines() if line]

    def _paths(self):
        return self._git_lines("ls-files") if self.check_only else self._git_lines("diff", "--cached", "--name-only", "--diff-filter=ACM")

    def _prefix(self, path):
        return self.comment_prefix_by_suffix.get(Path(path).suffix)

    def _is_source(self, path):
        return self._prefix(path) is not None and Path(path).exists()

    def _field(self, head, prefix, label):
        return next((line.split(":", 1)[1].strip() for line in head if line.startswith(f"{prefix} {label}")), "")

    def _split_header(self, head, prefix):
        owner = self._field(head, prefix, "Owner:")
        contributors = [c.strip() for c in self._field(head, prefix, "Contributors:").split(",") if c.strip()]
        return (owner, contributors) if owner and contributors else None

    def _parse_existing_header(self, lines, prefix):
        head = lines[:5]
        valid = len(head) == 5 and head[0] == f"{prefix} ---" and head[4] == f"{prefix} ---"
        return self._split_header(head, prefix) if valid else None

    def _merged(self, parsed):
        owner, contributors = parsed or (self.committer_entry, [])
        contributors = contributors if self.committer_entry in contributors else [*contributors, self.committer_entry]
        return owner, contributors

    def _header_block(self, prefix, owner, contributors):
        fields = [f"Owner: {owner}", f"Contributors: {', '.join(contributors)}", f"Last modified: {self.today}"]
        return "\n".join([f"{prefix} ---", *[f"{prefix} {field}" for field in fields], f"{prefix} ---"])

    def _body(self, lines, parsed):
        return "\n".join(lines[5:] if parsed else lines).lstrip("\n")

    def _join(self, header, body):
        return f"{header}\n{body}\n" if body else f"{header}\n"

    def _render(self, prefix, lines, parsed):
        owner, contributors = self._merged(parsed)
        return self._join(self._header_block(prefix, owner, contributors), self._body(lines, parsed))

    def _write(self, path, lines, parsed):
        Path(path).write_text(self._render(self._prefix(path), lines, parsed), encoding="utf-8")
        subprocess.run(["git", "add", path])
        return True

    def _handle(self, path, lines):
        parsed = self._parse_existing_header(lines, self._prefix(path))
        return parsed is not None if self.check_only else self._write(path, lines, parsed)

    def _stamp_file(self, path):
        if not self._is_source(path):
            return True
        return self._handle(path, Path(path).read_text(encoding="utf-8").splitlines())

    def _report(self, missing):
        for path in missing:
            print(f"{path}: missing or incomplete header")
        return 1 if missing else 0

    def run(self):
        missing = [path for path in self._paths() if not self._stamp_file(path)]
        return self._report(missing)


if __name__ == "__main__":
    sys.exit(HeaderStamper(check_only="--check" in sys.argv).run())
