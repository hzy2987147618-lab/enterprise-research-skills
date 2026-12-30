"""Offline integration checks. All writes stay inside disposable directories."""
from contextlib import redirect_stdout
import ast
import csv
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
ENTRY = ROOT / "skills/enterprise-research"
SKILLS = ENTRY / "modules"
DD = SKILLS / "enterprise-due-diligence"
sys.path[:0] = [str(ROOT), str(DD / "scripts")]
import sync
from package import packages
from check_report import content_review, ledger_review, NS, ET
from checklist import dimensions, workbook


class Integration(unittest.TestCase):
    def test_agents(self):
        with TemporaryDirectory() as tmp:
            home = Path(tmp)
            src = home / "research"
            skill = src / "skills/enterprise-research"
            shutil.copytree(ENTRY, skill)
            def run(*args):
                with patch.object(sync, "ROOT", src), patch.object(Path, "home", return_value=home), \
                     patch.object(os, "environ", {**os.environ, "CODEX_HOME": str(home / ".codex"), "DSH_HOME": str(home / ".dsh"), "DSH_AGENTS_HOME": ""}), \
                     patch.object(sys, "argv", ["sync.py", *args]), redirect_stdout(io.StringIO()):
                    return sync.main()
            clients = ["--agent", *sync.AGENTS]
            self.assertEqual(run(*clients, "--check"), 1)
            self.assertFalse((home / ".agents").exists())
            legacy = home / ".codex/skills" / sync.NAMES[0]
            legacy.mkdir(parents=True)
            self.assertEqual(run(*clients), 1)
            self.assertFalse((home / ".workbuddy").exists())
            legacy.rename(legacy.with_name("personal-version"))
            self.assertEqual(run(*clients), 0)
            self.assertEqual(run(*clients), 0)
            self.assertEqual(run(*clients, "--check"), 0)
            source = skill / "SKILL.md"
            source.write_text(source.read_text(encoding="utf-8") + "\nRevision 2", encoding="utf-8")
            for root in set(sync.AGENTS.values()):
                dest = home / root / "skills/enterprise-research"
                self.assertTrue(dest.samefile(skill))
                self.assertEqual((dest / "SKILL.md").read_bytes(), source.read_bytes())
                for name in sync.NAMES:
                    self.assertFalse((dest.parent / name).exists())
            custom = home / "private skills/enterprise-research"
            custom.mkdir(parents=True)
            (custom / "SKILL.md").write_text("local")
            self.assertEqual(run("--target", str(custom.parent)), 1)
            self.assertEqual((custom / "SKILL.md").read_text(), "local")
            self.assertFalse((custom.parent / sync.NAMES[1]).exists())

    def test_dimensions_and_chapters(self):
        rows = dimensions()
        self.assertEqual([row[0] for row in rows if row[4] == "必核"],
                         [f"{n:02}" for n in [*range(1, 31), *range(61, 67)]])
        body = ET.Element(NS + "body")
        guide = (DD / "references/report-writing.md").read_text(encoding="utf-8")
        for title in re.findall(r"^\| ([一二三四五六七八九十]+、[^|]+?) \|", guide, re.M)[-17:]:
            p = ET.SubElement(body, NS + "p")
            ET.SubElement(ET.SubElement(p, NS + "pPr"), NS + "outlineLvl", {NS + "val": "0"})
            ET.SubElement(ET.SubElement(p, NS + "r"), NS + "t").text = title
        self.assertFalse(list(content_review(body)))
        body[0], body[1] = body[1], body[0]
        self.assertEqual(len(list(content_review(body))), 2)

    def test_ledger(self):
        with (SKILLS / "enterprise-sources/ledger.csv").open(encoding="utf-8-sig") as stream:
            header = next(csv.reader(stream))
        rows = [header]
        sentences = []
        for i, (event, value, unit) in enumerate([("单价",10,"万元"),("发货",80,"台"),
                                                 ("验收",60,"台"),("回单",450,"万元")]):
            sentence = f"{event}{value}{unit}"
            sentences.append(sentence)
            item = dict(编号=f"F{i}", 主体="供货方", 业务="设备", 事项=event, 数值=value,
                        单位=unit, 原件=f"凭据{i}", 状态="已证实", 报告原句=sentence, 有效起止="2025年",
                        最后核实日="2025-12-31", 时效状态="历史", 对应章节="12")
            rows.append([item.get(k, "") for k in header])
        report = "，".join(sentences)
        self.assertFalse(list(ledger_review(rows, report)))
        self.assertIn("原句未匹配", "".join(ledger_review(rows, report.replace("60台", "80台"))))
        rows[1][header.index("状态")] = "冲突"
        self.assertIn("冲突", "".join(ledger_review(rows, report)))

    def test_discovery(self):
        data = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(data["plugins"][0]["skills"], ["./skills/enterprise-research"])
        self.assertEqual(list(ENTRY.parent.rglob("SKILL.md")), [ENTRY / "SKILL.md"])
        self.assertEqual({p.parent.name for p in SKILLS.glob("*/GUIDE.md")}, set(sync.NAMES))
        self.assertIn("$enterprise-research ", (ENTRY / "agents/openai.yaml").read_text(encoding="utf-8"))
        subprocess.run([sys.executable, "-B", "-X", "utf8", str(DD / "scripts/test_check_report.py")], check=True)

    def test_one_install(self):
        with TemporaryDirectory() as tmp:
            home = Path(tmp)
            with ZipFile(io.BytesIO(dict(packages())["enterprise-research.zip"])) as z:
                z.extractall(home / "downloads")
            src = home / "downloads/enterprise-research"
            env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), CODEX_HOME=str(home / ".codex"),
                       DSH_HOME=str(home / ".dsh"), DSH_AGENTS_HOME="")
            clients = ["--agent", "qwenwork", "workbuddy", "codex", "pi", "deepseek", "claude"]

            def run(*args):
                return subprocess.run([sys.executable, "-B", "-X", "utf8", str(src / "sync.py"), *args],
                                      cwd=src, env=env, capture_output=True).returncode

            self.assertEqual(run(*clients, "--check"), 1)
            legacy = home / ".pi/agent/skills" / sync.NAMES[0]
            legacy.mkdir(parents=True)
            (legacy / "SKILL.md").write_text("custom")
            self.assertEqual(run(*clients), 1)
            self.assertEqual((legacy / "SKILL.md").read_text(), "custom")
            self.assertFalse((home / ".workbuddy").exists())
            legacy.rename(home / "outside-skills")
            self.assertEqual(run(*clients), 0)
            self.assertEqual(run(*clients), 0)
            self.assertEqual(run(*clients, "--check"), 0)
            for path in [".agents", ".claude", ".qwenworkcn", ".workbuddy"]:
                self.assertTrue((home / path / "skills/enterprise-research").samefile(src))
            entry = src / "modules/enterprise-figures/GUIDE.md"
            entry.rename(entry.with_suffix(".old"))
            self.assertEqual(run(*clients, "--check"), 2)

    def test_news_dates(self):
        try:
            import runpy
            tools = runpy.run_path(str(SKILLS / "enterprise-sources/scripts/server.py"))
        except ModuleNotFoundError as error:
            self.skipTest(f"Optional news dependency unavailable: {error.name}")
        html = "".join(f'<a href="/{path}">虚构新闻标题样例</a>' for path in
                       ["money/article/AB200258105.html", "2025-02-29/doc", "2024/02/29/doc", "t20251201_45"])
        read = tools["page_items"]
        with patch.dict(read.__globals__, read_url=lambda url: html.encode()):
            rows = read("https://example.org", ".")
        self.assertEqual([r.get("date_in_url") for r in rows], ["2025-12-01", "2024-02-29", None, None])
        self.assertEqual(len(tools["list_sources"]()), 28)

    def test_docs(self):
        for file in ROOT.glob("*.md"):
            text = file.read_text(encoding="utf-8")
            self.assertEqual(text.count("<details>"), text.count("</details>"), file)
            for link in re.findall(r"\]\(([^()\n]+)\)", text):
                path = link.split("#", 1)[0]
                if path and "://" not in path:
                    self.assertTrue((ROOT / path).is_file(), link)

    def test_stock_layers(self):
        stock = SKILLS / "a-stock-data"
        layers = sorted((stock / "references").glob("*-layer.md"))
        self.assertEqual([f.name[:2] for f in layers], [f"{i:02}" for i in range(1, 16)])
        code = "\n".join(f.read_text(encoding="utf-8") for f in sorted((stock / "references").glob("*.md")))
        self.assertEqual(len(re.findall(r"^def ", code, re.M)), 187)
        blocks = re.findall(r"^```python\n(.*?)^```", code, re.M | re.S)
        self.assertEqual(len(blocks), 91)
        for block in blocks:
            ast.parse(block)
        self.assertIn("def cninfo_announcements(", layers[6].read_text(encoding="utf-8"))
        self.assertIn("Apache License", (stock / "LICENSE").read_text(encoding="utf-8"))

    def test_blank_workbook(self):
        try:
            import openpyxl
        except ImportError:
            self.skipTest("optional openpyxl is unavailable")
        doc = openpyxl.load_workbook(io.BytesIO(workbook(dimensions())))
        self.assertEqual(doc.sheetnames, ["逐项调查", "事实", "业务", "判断"])
        self.assertEqual([ws.max_column for ws in doc], [13, 16, 12, 8])
        self.assertEqual([ws.max_row for ws in doc], [70, 1, 1, 1])
        self.assertEqual(sum(row[4] == "未查" for row in list(doc.worksheets[0].values)[4:]), 36)
        self.assertFalse(any("缺列" in m for m in ledger_review(doc["事实"].values, "")))
        doc.close()

    def test_packages(self):
        archives = dict(packages())
        self.assertEqual(list(archives), ["enterprise-research.zip"])
        for name, data in archives.items():
            with self.subTest(archive=name), ZipFile(io.BytesIO(data)) as z:
                self.assertIsNone(z.testzip())
                entries = z.namelist()
                self.assertTrue(all(n.startswith(name[:-4] + "/") and ".." not in PurePosixPath(n).parts
                                    for n in entries))
                self.assertEqual(sum(n.endswith("/SKILL.md") for n in entries), 1)
                self.assertEqual(sum(n.endswith("/GUIDE.md") for n in entries), 5)
                self.assertIn("enterprise-research/sync.py", entries)
                for module in sync.NAMES:
                    entry = f"enterprise-research/modules/{module}/GUIDE.md"
                    self.assertIn(entry.removeprefix("enterprise-research/"),
                                  z.read("enterprise-research/SKILL.md").decode())
                for src in ENTRY.rglob("*"):
                    if src.is_file() and "__pycache__" not in src.parts:
                        key = src.relative_to(ENTRY.parent).as_posix()
                        self.assertEqual(z.read(key), src.read_bytes(), key)
                license_bytes = (ROOT / "LICENSE").read_bytes()
                self.assertIn(b"LicenseRef-MITNC-1.1", license_bytes)
                self.assertEqual(z.read("enterprise-research/LICENSE"), license_bytes)
                self.assertIn("enterprise-research/LICENSE-SCOPE.md", entries)
                for module in sync.NAMES:
                    module_license = SKILLS / module / "LICENSE"
                    expected = module_license.read_bytes() if module_license.is_file() else license_bytes
                    self.assertEqual(z.read(f"enterprise-research/modules/{module}/LICENSE"), expected)
                self.assertEqual(z.read("enterprise-research/sync.py"), (ROOT / "sync.py").read_bytes())
                for filename in entries:
                    if not filename.endswith(".md"):
                        continue
                    text = z.read(filename).decode("utf-8")
                    if filename.endswith("/SKILL.md"):
                        self.assertIn(f"\nname: {PurePosixPath(filename).parent.name}\n", text)
                        self.assertIn("\ndescription: ", text)
                    text = re.sub(r"^```[^\n]*\n.*?^```[^\n]*$", "", text, flags=re.M | re.S)
                    for link in re.findall(r"\]\(([^()\n]+)\)", text):
                        path = link.split("#", 1)[0]
                        if not path or "://" in path:
                            continue
                        location = PurePosixPath(filename).parent / path
                        self.assertIn(str(location), entries, filename)


if __name__ == "__main__":
    unittest.main()
