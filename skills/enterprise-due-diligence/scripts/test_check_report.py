"""Small in-memory regression check. No user files are created or changed."""
from check_report import content_review, ledger_review, END, NS, ET, review

def sample(*parts, tail=True):
    body = ET.Element(NS + "body")
    p = ET.SubElement(body, NS + "p")
    for text, style in parts:
        run = ET.SubElement(p, NS + "r")
        props = ET.SubElement(run, NS + "rPr")
        if style in {"yellow", "bold"}:
            ET.SubElement(props, NS + "shd", {NS + "fill": "FFF2A8"})
        if style in {"bold", "label"}:
            ET.SubElement(props, NS + "b")
        ET.SubElement(run, NS + "t").text = text
    if tail:
        body.append(sample((END, "label"), ("核对厂区租约，确认使用面积。", ""), tail=False)[0])
    return body

def test_review():
    valid = sample(("A7 Pro", ""), ("约80", "yellow"), ("克", "yellow"),
                   ("（供货方）", ""), ("（待补：", "yellow"), ("全厂使用面积）", "yellow"))
    assert not list(review(valid))
    assert len(list(review(valid, end_only=True))) == 1
    assert len(list(review(sample(("待补", "yellow"), tail=False)))) == 2
    assert list(review(sample(("（待补：面积）", "bold"))))
    assert list(review(sample(("（待补：资料）", "yellow"))))
    assert list(review(sample(("A7（供货方） Pro", ""))))
    assert list(review(sample(("B234", "yellow"))))
    value = sample(("145名", "yellow"), tail=False)
    assert list(review(value)) and not list(review(value, no_sources=True))
    assert list(review(sample(("（待补：", ""), ("厂区面积）", "yellow"))))
    assert not list(review(sample((END[:-1], "label"), ("。", "label"), ("核对合同。", ""), tail=False)))
    for parts in [((END, ""), ("核对合同。", "")),
                  ((END[:-1], "label"), ("。核对合同。", "")),
                  ((END + "核对合同。", "label"),)]:
        assert any("加粗" in issue for issue in review(sample(*parts, tail=False)))
    duplicate = sample(("（待补：客户回款）", "yellow"))
    duplicate.insert(1, sample(("（待补：客户 回款）", "yellow"), tail=False)[0])
    assert len(list(review(duplicate))) == 1
    assert any("重复" in msg for msg in review(duplicate))
    assert any("风险条件" in msg for msg in review(sample(("盈利取决于交付。", ""))))
    assert not list(review(sample(("若合同约定的验收期届满仍未交付，供应商须承担违约金。", ""))))
    valid.append(sample(("附加段落", ""), tail=False)[0])
    assert list(review(valid))

def test_business():
    def hints(t):
        return [m for m in content_review(sample((t, ""), tail=False)) if not m.startswith("结构")]
    for t in ("收盘价", "已完成13轮融资", "应如何证明竞争力", "研发成果核验分三步"):
        assert hints(t)
    assert not hints("若未按时验收，客户有权解除合同。")
    h = "编号 主体 业务 事项 事件日 公告日 数值 单位 原件 状态 后续 报告原句".split()
    r = "F1 甲 制造 增资 1月 2月 12 万元 公告 已证实 无 已增资".split()
    assert not list(ledger_review([h, r], "已增资"))
    for amount, expected in [("12", "重复事件"), ("20", "口径冲突")]:
        other = r.copy()
        other[0], other[5], other[6] = "F2", "3月", amount
        assert expected in "".join(ledger_review([h, r, other], "已增资"))
    assert "原句未匹配" in "".join(ledger_review([h, r], "拟增资"))
    assert "未核" in "".join(ledger_review([h], ""))

if __name__ == "__main__":
    test_review()
    test_business()
    print("Word 复核用例通过")
