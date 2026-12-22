"""Create a new investigation checklist from the versioned dimension table."""
import argparse
import csv
import re
from pathlib import Path


def dimensions():
    source = Path(__file__).resolve().parents[1] / "references/investigation-dimensions.md"
    rows = []
    for line in source.read_text(encoding="utf-8").splitlines():
        if re.match(r"^\| \d{2} \|", line):
            fields = [x.strip() for x in line.strip("|").split("|")]
            index = len(rows) + 1
            if fields[0] != f"{index:02}" or len(fields) != (4 if index <= 30 else 3):
                raise ValueError(f"请核对第 {index} 项的编号和字段")
            required = index <= 30 or index >= 61
            if len(fields) == 3:
                fields.append("")
            rows.append(fields + ["必核" if required else "按业务选用", "未查" if required else ""])
    if len(rows) != 66:
        raise ValueError("维度库应有 66 项")
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.suffix.lower() != ".csv":
        parser.error("请指定新的 CSV 文件")
    rows = dimensions()
    header = "维度编号 维度 问题 优先原件 范围 状态 适用理由 主体与业务 核查结果 事实编号 冲突或缺项 下一步".split()
    try:
        with args.output.open("x", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(header)
            writer.writerows(row + [""] * (len(header) - len(row)) for row in rows)
    except OSError as exc:
        parser.error(str(exc))
    print(f"{args.output} · 30 项基础调查，30 项按业务选用，6 项必核深查")
