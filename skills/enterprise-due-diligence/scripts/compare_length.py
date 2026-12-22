"""Show the section sizes of a Word report, with optional reference comparison."""
import argparse
import sys
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile

NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

def source_end(text, start):
    """Find the end of a source label even when its institution name has parentheses."""
    i = start
    while i < len(text) and text[i] in (" ", "\t", "\u3000"):
        i += 1
    if i == len(text) or text[i] != "（":
        return start
    depth = 0
    for index in range(i, len(text)):
        char = text[index]
        if char in "\r\n":
            break
        if char == "（":
            depth += 1
        elif char == "）":
            depth -= 1
            if depth == 0:
                return index + 1 if index > i + 1 else start
    return start

def value(node, path):
    found = node.find(path)
    return found.get(NS + "val", "") if found is not None else ""

def paragraph_text(paragraph):
    text = "".join(t.text or "" for t in paragraph.iter(NS + "t"))
    # New data annotations are adjacent to a shaded value. Keep ordinary parentheses.
    ends = set()
    pos = 0
    for run in paragraph.iter(NS + "r"):
        pos += sum(len(t.text or "") for t in run.iter(NS + "t"))
        shade = run.find(f"{NS}rPr/{NS}shd")
        if shade is not None and shade.get(NS + "fill", "").upper() == "FFF2A8":
            ends.add(pos)
    stripped = text
    for pos in sorted(ends, reverse=True):
        end = source_end(stripped, pos)
        if end != pos:
            stripped = stripped[:pos] + stripped[end:]
    return text, len("".join(stripped.split()))

def measure(path):
    with ZipFile(path) as doc:
        styles = ET.fromstring(doc.read("word/styles.xml"))
        body = ET.fromstring(doc.read("word/document.xml")).find(NS + "body")
    levels = {}
    for style in styles.findall(NS + "style"):
        level = value(style, f"{NS}pPr/{NS}outlineLvl")
        name = value(style, NS + "name").lower()
        if name in ("heading 1", "标题 1"):
            level = "0"
        elif name in ("heading 2", "标题 2"):
            level = "1"
        levels[style.get(NS + "styleId")] = level

    rows = []
    for block in body:
        if block.tag == NS + "p":
            text, size = paragraph_text(block)
            level = value(block, f"{NS}pPr/{NS}outlineLvl") or levels.get(value(block, f"{NS}pPr/{NS}pStyle"))
            if level == "0" and text.strip() and text.strip() != "目录":
                rows.append({"title": text, "length": 0, "sections": 0, "tables": 0})
            if rows:
                rows[-1]["length"] += size
                rows[-1]["sections"] += int(level == "1")
        elif rows and block.tag == NS + "tbl":
            rows[-1]["tables"] += 1
            rows[-1]["length"] += sum(paragraph_text(p)[1] for p in block.iter(NS + "p"))
    if not rows:
        raise ValueError(f"{path.name} 没有可识别的一级正文标题。")
    return rows

def main():
    parser = argparse.ArgumentParser(description="查看 Word 各章字符、小节和表数。默认不判断等长或章数。")
    parser.add_argument("first", type=Path, help="单独使用时为成稿，并排使用时为参考稿")
    parser.add_argument("second", type=Path, nargs="?", help="并排对照的成稿")
    parser.add_argument("--scope", choices=["core", "full"], default="full",
                        help="历史对照范围：core 取前八章，full 取全文；不限制实际章数")
    parser.add_argument("--match-length", action="store_true",
                        help="仅在明确委托等长时启用参考稿字符的 ±5%% 验收")
    parser.add_argument("--structure-only", action="store_true", help="兼容历史调用，按当前默认只作观察")
    args = parser.parse_args()
    if args.match_length and args.structure_only:
        parser.error("请选择等长验收或只作结构观察")
    if args.match_length and args.second is None:
        parser.error("等长比较须提供两份 Word")
    try:
        first = measure(args.first)
        draft = measure(args.second) if args.second else first
    except (OSError, BadZipFile, KeyError, ET.ParseError, ValueError) as exc:
        print(exc, file=sys.stderr)
        return 2
    def selected(rows):
        return rows[:8] if args.scope == "core" else rows
    draft = selected(draft)
    print("成稿章节　净字符　小节　表")
    for row in draft:
        print(row["title"], row["length"], row["sections"], row["tables"], sep="　")
    actual = sum(row["length"] for row in draft)
    print(f"成稿合计 {actual} 字符，{len(draft)}章。")
    if args.second is None:
        return 0
    reference = selected(first)
    target = sum(row["length"] for row in reference)
    print(f"参考稿 {target} 字符，{len(reference)}章。差额 {actual-target:+d}。")
    if args.match_length:
        within = target > 0 and abs(actual - target) * 100 <= target * 5
        print("等长检查：" + ("在 ±5% 内" if within else "超出 ±5%"))
        return 0 if within else 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
