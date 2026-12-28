"""Build deterministic ZIPs exclusively from the committed tree. Never publishes."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import subprocess
import sys
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from sync import ROOT, NAMES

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
    base = "skills/enterprise-research/"
    payload = {p.removeprefix(base): data for p, data in files.items() if p.startswith(base)}
    if [p for p in payload if Path(p).name == "SKILL.md"] != ["SKILL.md"]:
        raise ValueError("需要且只允许一个技能入口")
    for name in NAMES:
        folder = f"modules/{name}/"
        if folder + "GUIDE.md" not in payload:
            raise ValueError(f"缺少 {name} 指南")
        payload.setdefault(folder + "LICENSE", files["LICENSE"])
    if payload.get("LICENSE") != files["LICENSE"]:
        raise ValueError("仓库与技能目录的许可文件应一致")
    payload["sync.py"] = files["sync.py"]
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
