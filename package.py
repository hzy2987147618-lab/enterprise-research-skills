"""Build deterministic ZIPs exclusively from the committed tree. Never publishes."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import subprocess
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from sync import ROOT, NAMES

ENTRY = """---
name: enterprise-research
description: 用于企业尽调、批量研究、事实核查、研究制图和中文审校。可核实融资、股权、客户、订单、交付与回款，按产品和付款方判断商业化进度，撰写或修订 17 章报告。单项任务直接使用相应模块。
---

"""


def bundle(folder, files):
    stream = BytesIO()
    with ZipFile(stream, "w") as archive:
        for path, data in sorted(files.items()):
            info = ZipInfo(folder + "/" + path)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)
    return stream.getvalue()


def packages():
    data = subprocess.check_output(["git", "archive", "--format=zip", "HEAD"], cwd=ROOT)
    with ZipFile(BytesIO(data)) as archive:
        files = {f.filename: archive.read(f) for f in archive.infolist() if not f.is_dir()}
    blocked = [p for p in files if Path(p).suffix.lower() not in
               {"", ".md", ".png", ".svg", ".yml", ".yaml", ".json", ".csv", ".py", ".ps1"}]
    if blocked:
        raise ValueError(f"检查未列入发布范围的文件 {blocked}")
    guide = ENTRY + files["AGENTS.md"].decode().replace("skills/", "modules/").replace("/SKILL.md", "/GUIDE.md")
    guide += """
## 包内调用

上表四个模块都在本目录中。遇到指南中的技能名，按上表打开对应的 GUIDE.md。相对路径和脚本命令从该指南所在目录解析，输出另存到项目目录。不要重复安装同名模块。只在用户主动要求连接客户端时才考虑运行根目录的 sync.py。
"""
    payload = {"SKILL.md": guide.encode(), "LICENSE": files["LICENSE"], "sync.py": files["sync.py"]}
    for name in NAMES:
        base = "skills/" + name + "/"
        contents = {k[len(base):]: v for k, v in files.items() if k.startswith(base)}
        if "SKILL.md" not in contents:
            raise ValueError(f"缺少 {name} 入口")
        contents.setdefault("LICENSE", files["LICENSE"])
        for key, value in contents.items():
            if key.startswith(("agents/", "tests/")) or key.startswith("scripts/test_"):
                continue
            if key == "SKILL.md":
                key = "GUIDE.md"
                value = value.decode().split("\n---\n", 1)[1].lstrip().encode()
            if key.endswith(".md"):
                value = value.replace(b"](SKILL.md", b"](GUIDE.md")
            payload["modules/" + name + "/" + key] = value
    yield "enterprise-research.zip", bundle("enterprise-research", payload)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("python package.py <新输出目录>")
    out = Path(sys.argv[1])
    artifacts = dict(packages())
    out.mkdir(parents=True, exist_ok=False)
    lines = []
    for name, content in artifacts.items():
        (out / name).write_bytes(content)
        lines.append(sha256(content).hexdigest() + "  " + name + "\n")
        print(name, len(content))
    (out / "SHA256SUMS.txt").write_text("".join(lines), encoding="ascii", newline="\n")
