# 企业尽职调查

从一家企业的全称、品牌、官网或一份名单开始。需要判断同名主体时，补充注册地或产品名称。已经写过报告的项目，给出要更新的版本和资料截止日。

> 按企业尽调指南研究【企业全称】，截至【日期】。重点查谁买了哪款产品、交付和回款到哪一步。按 17 章写报告，概要单独一页。把缺少的原件和用途放在末段。

## 报告怎么看

| 阅读位置 | 回答什么 |
| --- | --- |
| 首章及概要 | 卖什么、谁付钱、交付到哪一步，哪个经营变化最重要 |
| 第 2–4 章 | 团队和控制权如何变化，融资落到哪个法人 |
| 第 5–11 章 | 行业如何赚钱，技术、产品和同业相比有什么可核实的差别 |
| 第 12–14 章 | 从合同到现金发生了什么，供应、交付和利润能否延续 |
| 第 15–17 章 | 风险、扩张、地方支持与经营判断，哪些证据会改变结论 |

[查看全部章名](references/report-writing.md#统一的-17-章正文) · [核查 66 个问题](references/investigation-dimensions.md) · [按业务选题](references/sector-focus.md) · [读一个虚构的交付案例](references/report-writing.md#4-一段完整的经营分析示范)

## 复核与交接

新建项目时，用 Python 3.10 或更高版本在本技能目录执行。示例将输出写到仓库之外，请把路径换成已有目录。

```sh
python -X utf8 scripts/checklist.py "../../../调查清单.csv"
python -X utf8 scripts/check_report.py "../../../成稿.docx" --ledger "../../../事实.csv"
python -X utf8 scripts/compare_length.py "../../../成稿.docx"
```

清单按维度记录工作进度，事实表按证据记录事件。两者分开保存。选择 [事实表字段](references/investigation-dimensions.md#事实业务与判断) 或信息核查模块的 ledger.csv 作为表头。已有 XLSX 可使用“事实”工作表，需另装 openpyxl。检查器只读文件，返回 0 表示本轮检查无提示，1 表示需复核，2 表示参数或读取失败。未传事实表将跳过对应检查。

[执行入口](SKILL.md) · [交易与批量核查](references/evidence-and-batches.md) · [主体架构](references/company-profile-and-figures.md) · [产品研究](references/product-and-company-research.md) · [选图](references/figure-design.md)

交接时保存资料截止日、名单原始行、法人标识、清单、事实表和报告版本。报告、台账及私密资料只存放在授权的工作目录。
