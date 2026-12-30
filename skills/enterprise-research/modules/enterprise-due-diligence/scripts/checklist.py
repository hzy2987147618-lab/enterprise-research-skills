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


def workbook(rows):
    from io import BytesIO
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation

    book = Workbook()
    form = book.active
    form.title = "逐项调查"
    form.append(["企业全称", "", "主体标识", "", "资料截止日", "", "行业／产品", "", "重点追问"])
    form.append(["填写方法", "每家一表，按主体、业务和期间分行。01–30 与 61–66 必核，31–60 按业务选用。空白项须先判断适用性。"])
    form.merge_cells("B2:M2")
    form.append([])
    form.append("编号 调查维度 拟核问题 优先原件 处理状态 对象／事实／口径与阶段 证据编号 具名发布方 事件或报告期 链接／原件及页码 查询日 缺项／冲突／不适用理由 下一步／所需材料及用途".split())
    for row in rows:
        form.append(row[:4] + [row[5]])
    for title, header in [
        ("事实", "编号 主体 业务 事项 事件日 公告日 数值 单位 原件 状态 后续 报告原句 有效起止 最后核实日 时效状态 对应章节"),
        ("业务", "业务编号 事实编号 版本 使用方 采购方 付款方 计费 合同 交付 验收 收入 回款"),
        ("判断", "判断编号 事实编号 业务编号 结论 反证 范围 章节 复核结果"),
    ]:
        book.create_sheet(title).append(header.split())
    for sheet, area in [(form, "E5:E70"), (book["事实"], "J2:J1048576")]:
        dv = DataValidation(type="list", formula1='"已证实,单方披露,冲突,已查缺证,不适用,未查"', allow_blank=True)
        sheet.add_data_validation(dv)
        dv.add(area)
    for sheet in book:
        header = 4 if sheet is form else 1
        sheet.freeze_panes = f"C{header + 1}"
        sheet.auto_filter.ref = f"A{header}:{get_column_letter(sheet.max_column)}{sheet.max_row}"
        sheet.sheet_properties.pageSetUpPr.fitToPage = True
        sheet.page_setup.orientation = "landscape"
        sheet.page_setup.paperSize = sheet.PAPERSIZE_A3
        sheet.page_setup.fitToWidth, sheet.page_setup.fitToHeight = 1, 0
        sheet.print_title_rows = f"{header}:{header}"
        for cell in sheet[header]:
            width = 54 if cell.value in ("拟核问题", "报告原句", "结论") else 28
            sheet.column_dimensions[cell.column_letter].width = width
        for cells in sheet.iter_rows():
            for cell in cells:
                cell.alignment = Alignment(wrap_text=True, vertical="center")
                cell.font = Font(name="Microsoft YaHei", size=11, color="000000", bold=cell.row == header)
                cell.fill = PatternFill("solid", fgColor="FFFFFF")
    form.row_dimensions[2].height = 36
    for i in range(5, 71):
        form.row_dimensions[i].height = 92
    buf = BytesIO()
    book.save(buf)
    book.close()
    return buf.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    suffix = args.output.suffix.lower()
    if suffix not in (".csv", ".xlsx"):
        parser.error("请指定新的 CSV 或 XLSX 文件")
    rows = dimensions()
    try:
        if suffix == ".xlsx":
            data = workbook(rows)
            with args.output.open("xb") as stream:
                stream.write(data)
        else:
            header = "维度编号 维度 问题 优先原件 范围 状态 适用理由 主体与业务 核查结果 事实编号 冲突或缺项 下一步".split()
            with args.output.open("x", encoding="utf-8-sig", newline="") as stream:
                writer = csv.writer(stream)
                writer.writerow(header)
                writer.writerows(row + [""] * (len(header) - len(row)) for row in rows)
    except ImportError:
        parser.error("生成 XLSX 需要 openpyxl，未安装时可改用 CSV")
    except OSError as exc:
        parser.error(str(exc))
    print(f"{args.output} · 30 项基础调查，30 项按业务选用，6 项必核深查")
