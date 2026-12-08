"""授業資料を MkDocs 用のフォルダ (build/docs) に組み立てるスクリプト。

元のファイルは一切変更しない。やること:
  1. リポジトリの資料を build/docs にコピーする
  2. .java / .sql / .csv / .json / .xml ごとに、色付きで表示するページ (例: Task.java.md) を作る
  3. コードファイルがあるフォルダに一覧ページ (index.md) を作る
  4. 同じ名前の .md と .html が並んでいる場合、.md 側を X.md.md として置く（出力名の衝突回避）
  5. コピーした .md の中のリンクを、上で作ったページへのリンクに書き換える

.html 資料は加工せずそのままコピーするので、サイト上でも元の HTML がそのまま表示される。

使い方: python tools/build_site.py  →  mkdocs build (または mkdocs serve)
"""

import csv
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "build" / "docs"

# サイトに含めないもの
SKIP_DIRS = {".git", ".github", "build", "site", "tools", ".venv", "venv", "__pycache__", ".claude"}
SKIP_FILES = {"mkdocs.yml", "requirements.txt", ".gitignore"}
ROOT_SKIP_FILES = {"README.md"}  # 直下の README.md は先生向け。サイトのトップページは index.md
SKIP_PATTERNS = [re.compile(r".*answer\.(html|pdf)$")]  # 解答は公開しない (.gitignore と同じ)

CODE_LANG = {".java": "java", ".sql": "sql", ".csv": "csv", ".json": "json", ".xml": "xml"}

FOLDER_TITLE = {
    "java": "Java プログラム",
    "module": "モジュール設計のサンプル",
    "test": "テストのサンプル",
    "data_structure": "データ構造のサンプル",
    "sql": "SQL",
}


def is_skipped(rel: Path) -> bool:
    if any(part in SKIP_DIRS for part in rel.parts[:-1]):
        return True
    if rel.name in SKIP_FILES:
        return True
    if len(rel.parts) == 1 and rel.name in ROOT_SKIP_FILES:
        return True
    return any(p.match(rel.name) for p in SKIP_PATTERNS)


def read_text(path: Path) -> str:
    for enc in ("utf-8-sig", "cp932"):
        try:
            return path.read_text(encoding=enc)
        except UnicodeDecodeError:
            continue
    return path.read_text(encoding="utf-8", errors="replace")


def fence(text: str, lang: str, extra: str = "") -> str:
    """中に ``` があっても壊れないように、十分長いフェンスで囲む。"""
    longest = max((len(m) for m in re.findall(r"`{3,}", text)), default=2)
    f = "`" * max(3, longest + 1)
    head = f"{f}{lang}" + (f" {extra}" if extra else "")
    return f"{head}\n{text.rstrip()}\n{f}\n"


def csv_table(text: str) -> str:
    rows = list(csv.reader(text.splitlines()))
    rows = [r for r in rows if r]
    if not rows:
        return ""
    width = max(len(r) for r in rows)
    cell = lambda s: s.replace("|", "\\|").strip() or " "
    lines = []
    for i, r in enumerate(rows):
        r = r + [""] * (width - len(r))
        lines.append("| " + " | ".join(cell(c) for c in r) + " |")
        if i == 0:
            lines.append("|" + "---|" * width)
    return "\n".join(lines) + "\n"


def code_page(src: Path, rel: Path) -> str:
    lang = CODE_LANG[src.suffix.lower()]
    text = read_text(src)
    parts = [f"# {src.name}\n"]
    parts.append(f'<small>📄 `{rel.as_posix()}` ・ <a href="{src.name}" download>ファイルをダウンロード</a></small>\n')
    if lang == "csv":
        table = csv_table(text)
        if table:
            parts.append("## 表として表示\n")
            parts.append(table)
            parts.append("## ファイルの中身\n")
    parts.append(fence(text, lang, 'linenums="1"'))
    return "\n".join(parts)


def index_page(folder: Path, files: list[Path]) -> str:
    title = FOLDER_TITLE.get(folder.name, folder.name)
    lines = [f"# {title}\n", "| ファイル | 種類 |", "|---|---|"]
    for f in sorted(files):
        lines.append(f"| [{f.name}]({f.name}.md) | {CODE_LANG[f.suffix.lower()].upper()} |")
    return "\n".join(lines) + "\n"


LINK_RE = re.compile(r"(\]\()([^)\s]+)(\))")


def rewrite_links(md: str, md_dir: Path) -> str:
    """md 内の相対リンクを生成ページ向けに書き換える（コードブロック内は対象外）。"""

    def fix(m: re.Match) -> str:
        target = m.group(2)
        if re.match(r"^[a-z]+:|^#|^/", target, re.I):
            return m.group(0)
        path, _, anchor = target.partition("#")
        suffix = Path(path).suffix.lower()
        new = path
        if path.endswith("/"):
            dest = (md_dir / path).resolve()
            if (dest / "index.md").exists():
                new = path + "index.md"
            elif (dest / "README.md").exists():
                new = path + "README.md"
        elif suffix in CODE_LANG or suffix == ".md":
            if (md_dir / (path + ".md")).exists():
                new = path + ".md"
        if anchor:
            new += "#" + anchor
        return m.group(1) + new + m.group(3)

    out, in_code = [], False
    for line in md.splitlines(keepends=True):
        if re.match(r"^\s*(```|~~~)", line):
            in_code = not in_code
        out.append(line if in_code else LINK_RE.sub(fix, line))
    return "".join(out)


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    files = []
    for src in sorted(ROOT.rglob("*")):
        rel = src.relative_to(ROOT)
        if src.is_dir() or is_skipped(rel):
            continue
        files.append((src, rel))

    code_by_dir: dict[Path, list[Path]] = {}
    for src, rel in files:
        dest = OUT / rel
        if src.suffix.lower() == ".md" and src.with_suffix(".html").exists():
            # 001.md と 001.html が並んでいると出力名 001.html がぶつかるので、md 側を 001.md.md にする
            dest = OUT / (rel.as_posix() + ".md")
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
        ext = src.suffix.lower()
        if ext in CODE_LANG:
            (OUT / (rel.as_posix() + ".md")).write_text(code_page(src, rel), encoding="utf-8")
            code_by_dir.setdefault(rel.parent, []).append(src)

    for folder, srcs in code_by_dir.items():
        target = OUT / folder
        if not (target / "index.md").exists() and not (target / "README.md").exists():
            (target / "index.md").write_text(index_page(folder, srcs), encoding="utf-8")

    for md in OUT.rglob("*.md"):
        text = md.read_text(encoding="utf-8")
        new = rewrite_links(text, md.parent)
        if new != text:
            md.write_text(new, encoding="utf-8")

    # サイト共通の CSS
    css = OUT / "assets" / "extra.css"
    css.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "tools" / "extra.css", css)

    print(f"built {OUT.relative_to(ROOT)}: {len(files)} files")


if __name__ == "__main__":
    main()
