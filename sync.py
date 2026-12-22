"""Share one local checkout across Agent Skills directories, without replacing files."""
import argparse
import os
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
NAMES = ("enterprise-due-diligence", "enterprise-sources", "enterprise-figures", "humanizer-zh", "a-stock-data")
AGENTS = {
    "codex": ".agents", "claude": ".claude", "claude-code": ".claude", "qwenwork": ".qwenworkcn",
    "workbuddy": ".workbuddy", "pi": ".agents", "deepseek": ".agents",
    "qoder": ".qoder", "gemini": ".agents", "opencode": ".agents",
    "cursor": ".agents", "openclaw": ".openclaw", "hermes": ".hermes",
    "trae": ".trae", "trae-cn": ".trae-cn", "codebuddy": ".codebuddy",
    "qwen-code": ".agents",
}


def link(source, target):
    if os.name == "nt":
        from _winapi import CreateJunction
        CreateJunction(str(source), str(target))
    else:
        target.symlink_to(source, target_is_directory=True)
    if not target.samefile(source):
        raise OSError(f"链接未指向预期目录 {source}")


def main():
    parser = argparse.ArgumentParser(description="将同一份技能目录连接到多个 Agent。保留已有文件。")
    parser.add_argument("--agent", nargs="+", choices=AGENTS, help="选择一个或多个 Agent")
    parser.add_argument("--target", type=Path, action="append", help="指定 skills 父目录，可重复")
    parser.add_argument("--only", choices=NAMES, nargs="+", help="只安装选中的内置技能")
    parser.add_argument("--extra", type=Path, action="append", help="额外的本地技能目录，须含 SKILL.md")
    parser.add_argument("--check", action="store_true", help="只检查，不创建任何文件")
    args = parser.parse_args()
    home = Path.home()
    shared = Path(os.environ.get("DSH_AGENTS_HOME") or home / ".agents")
    destinations = [(shared if a == "deepseek" else home / AGENTS[a]) / "skills"
                    for a in args.agent or []]
    destinations.extend(args.target or [])
    if not destinations:
        parser.error("请选择 --agent 或 --target")
    single = (ROOT / "SKILL.md").is_file()
    if single:
        if args.only:
            parser.error("统一包按一个技能连接，不能拆分。")
        for module in NAMES:
            if not (ROOT / "modules" / module / "GUIDE.md").is_file():
                parser.error(f"统一包缺少 {module}，请重新完整解压")
        sources = {"enterprise-research": ROOT}
    else:
        sources = {name: ROOT / "skills" / name for name in args.only or NAMES}
    for folder in args.extra or []:
        folder = folder.expanduser().resolve()
        if folder.name in (*NAMES, "enterprise-research") or folder.name in sources or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", folder.name):
            parser.error(f"目录名重复或不符合规范 {folder}")
        sources[folder.name] = folder
    for name, source in sources.items():
        entry = source / "SKILL.md"
        if not entry.is_file() or not re.search(rf"^name:\s*{re.escape(name)}\s*$", entry.read_text(encoding="utf-8-sig"), re.M):
            parser.error(f"请检查入口和技能名 {entry}")
    targets = list(dict.fromkeys(d.expanduser().resolve() for d in destinations))
    if any(d == src or src in d.parents for d in targets for src in sources.values()):
        parser.error("目标目录不能位于源技能内部")
    pending = []
    conflicts = False
    # A shared skills directory can coexist with a client's older private directory.
    scan = set(targets)
    shared_root = (home / ".agents/skills").resolve()
    if shared_root in scan:
        scan.add((Path(os.environ.get("CODEX_HOME") or home / ".codex") / "skills").resolve())
        scan.add((home / ".pi/agent/skills").resolve())
    if (shared / "skills").resolve() in scan:
        scan.add((Path(os.environ.get("DSH_HOME") or home / ".dsh") / "skills").resolve())
    for dest in sorted(scan):
        for other in NAMES if single else ("enterprise-research",):
            if os.path.lexists(dest / other):
                print("检测到已有研究技能，保留原目录", dest / other)
                conflicts = True
        if dest not in targets:
            for name, source in sources.items():
                old = dest / name
                if os.path.lexists(old) and old.resolve() != source:
                    print("保留已有技能，请先核对", old)
                    conflicts = True
    for dest in targets:
        if dest.exists() and not dest.is_dir():
            parser.error(f"目标不是目录 {dest}")
        for name, source in sources.items():
            target = dest / name
            if not os.path.lexists(target):
                pending.append((source, target))
            elif target.is_dir() and target.samefile(source):
                print("已连接", target, "->", source)
            else:
                print("保留同名目录或失效链接", target)
                conflicts = True
    if conflicts or args.check:
        for _, target in pending:
            print("未连接", target)
        if conflicts:
            print("为保护已有技能，本次未写入。")
        return int(bool(conflicts or pending))
    for source, target in pending:
        target.parent.mkdir(parents=True, exist_ok=True)
        link(source, target)
        print("新连接", target, "->", source)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, RuntimeError, UnicodeError, ImportError) as error:
        print("连接失败，请核对路径和权限，修复后可重试。", error, file=sys.stderr)
        sys.exit(2)
