---
name: a-stock-data
description: 查询 A 股及关联市场的行情、复权、财报、公告、研报、资金、事件和行业数据。尽调涉及上市股东、客户、供应商或同行时，定位原始披露并反查交易进度。需要写代码取得数据或核对指标口径时使用。
license: Apache-2.0
metadata:
  version: "3.10.5"
---

# A 股数据与披露核验

**使用方式：** 先确定证券代码、交易所、期间和统计口径。参考材料中的 §1–15 对应下表层号，§7.1 位于 07 公告层，前置代码见 00-setup。按下表选一层，通常只需读取公共函数和目标章节。代码示例来自同一套工具，函数的依赖可能在其他章节，按名称在 references 目录定位。只运行当前任务需要的代码。使用已有授权和依赖，服务受限时记录范围并换用可访问的原件。不要把访问失败、空页或过期报价填成零。

## 为尽调核实一笔交易

1. 确认披露主体与目标法人的关系，交易发生日、公告日和报告期分开。防止同号指数、不同交易所、历史证券代码及同名企业混淆。
2. 在[公告层](references/07-layer.md)定位 `cninfo_announcements`。示例查询只覆盖第一页。跨年、变更或更正须补查后续页、交易所检索及有效期内的原件。打开正文和附表，核对签约、交付、验收、收入及回款的各自凭据。
3. 查集团附注与分部信息。集团合并数据不能直接填入子公司，同行估值不能代替目标企业经营数据。将主体、口径、单位、期间、原件定位和核验结果交回 enterprise-sources。需要成稿时再进入 enterprise-due-diligence。

## 按用途读取

| 层 | 资料与代码 |
| --- | --- |
| 通用 | [全量端点速查与数据选择](references/00-routing.md) |
| 通用 | [依赖、证券代码和公共函数](references/00-setup.md) |
| 01 | [行情与复权](references/01-layer.md) |
| 02 | [研报与一致预期](references/02-layer.md) |
| 03 | [市场信号](references/03-layer.md) |
| 04 | [资金与筹码](references/04-layer.md) |
| 05 | [新闻](references/05-layer.md) |
| 06 | [财务与基础数据](references/06-layer.md) |
| 07 | [发行人公告](references/07-layer.md) |
| 08 | [涨跌停统计](references/08-layer.md) |
| 09 | [ETF期权](references/09-layer.md) |
| 10 | [市场互动与舆情](references/10-layer.md) |
| 11 | [宏观与利率](references/11-layer.md) |
| 12 | [指数与交易日历](references/12-layer.md) |
| 13 | [期货与商品](references/13-layer.md) |
| 14 | [事件及权益变化](references/14-layer.md) |
| 15 | [可转债](references/15-layer.md) |
| 通用 | [估值公式与完整调研示例](references/16-valuation.md) |
| 通用 | [其他公开渠道与故障排查](references/17-fallback.md) |

## 使用边界

参考文件里的样本值、日期、连通状态和本地测试记录来自上游历史示例。实际结果取决于查询时点、服务可用性与权限。模块不含个人凭据。只读环境可按同一方法核对用户给出的公告，不能声称已自动取数。

## 许可与改动

Copyright 2026 Simon Lin。根据 [Apache License 2.0](LICENSE) 分发。取自 simonlin1212/a-stock-data 3.10.5，整理为按需读取的分章指南，替换示例主体和部分服务显示名，保留数据函数与使用条件。行情接口中 QT、Sina、THS、EM、CLS 和 Baidu 等标识用于区分数据渠道。
