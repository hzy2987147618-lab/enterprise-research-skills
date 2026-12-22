<img src="cover.svg" alt="企业研究与尽调 · Enterprise Research Skills" width="100%">

<div align="center">

**[下载办公综合包 ↗](https://github.com/hzy2987147618-lab/enterprise-research-skills/releases/latest/download/enterprise-research.zip)　 · 　[下载完整项目 ↗](https://github.com/hzy2987147618-lab/enterprise-research-skills/releases/latest/download/enterprise-research-skills.zip)　 · 　[按平台安装](DOWNLOADS.md)　 · 　[版本与校验](https://github.com/hzy2987147618-lab/enterprise-research-skills/releases/latest)**

</div>

# 企业研究与尽调 Skills

从一条“签约”消息查到实际交付，从一张企业名单整理出逐家可复核的经营判断。适合查未上市企业、更新已有报告，也适合只查一个数字。

| 研究范围 | 用在哪里 |
| :--- | :--- |
| **66 个调查问题** | [30 项基础调查、30 项按业务选用、6 项必核深查](skills/enterprise-due-diligence/references/investigation-dimensions.md) |
| **10 类业务** | 按[交付物、付款方和经营阶段](skills/enterprise-due-diligence/references/sector-focus.md#十个业务大类)选题，多业务可以组合 |
| **17 章报告** | [一页五节概要与正文](skills/enterprise-due-diligence/references/report-writing.md#封面概要与目录)，从产品、技术和交易写到利润、现金与风险 |
| **6 种标准图** | [产品树、流程、分层、柱形、折线、环形](skills/enterprise-figures/README.md#制图参数)，保留可编辑 SVG 和 PNG |

## 第一次使用

**千问办公、WorkBuddy、豆包办公**　下载[办公综合包](https://github.com/hzy2987147618-lab/enterprise-research-skills/releases/latest/download/enterprise-research.zip)。打开客户端的技能管理，选添加或上传技能。若要求选文件夹，先解压，选择直接含有 `SKILL.md` 的 `enterprise-research` 目录。只装这一个包，就能核查、写报告、制图和审校。不要同时导入四个分包。

**Codex、Pi、DeepSeek Harness、Claude Code 等本地 Agent**　把仓库放在固定位置，只连接你使用的客户端。以下示例需要 Git 和 Python 3.10+，macOS 和 Linux 可把 `python` 换成 `python3`。

```sh
git clone https://github.com/hzy2987147618-lab/enterprise-research-skills.git
cd enterprise-research-skills
python sync.py --agent codex claude pi deepseek
```

已存在同名目录时，脚本会列出冲突并停止写入。[查看各平台路径、冲突处理与跨设备更新](DOWNLOADS.md#多端同步)。只想试用时，解压[完整项目](https://github.com/hzy2987147618-lab/enterprise-research-skills/releases/latest/download/enterprise-research-skills.zip)，让能读文件的助手先读根目录的 [AGENTS.md](AGENTS.md)。

## 先试一笔交付

复制下面这段话即可测试。全部数字均为虚构，**无需联网**。

> 只用下面几项材料核实这笔交易。合同写明单价 10 万元，发货单为 80 台，验收单为 60 台，银行回单为 450 万元，未注明对应批次。另有一篇转载。请列出可以确认的金额和还缺的凭据。

| 记录 | 可以确认 | 还缺什么 |
| --- | --- | --- |
| 发货单 | 发出 80 台，按合同单价折合 800 万元 | 合同总量及后续变更 |
| 验收单 | 60 台有验收记录，折合 600 万元 | 另 20 台的验收情况及收入确认依据 |
| 银行回单 | 回单金额为 450 万元 | 匹配合同、批次和对账单后，才能算这批货的回款率 |

如果助手直接给出 **75% 的回款率**，它假定了 450 万元全部对应这批已验收设备。核查时先找能支持这一步的证据。同一消息的转载也只算一次。

## 按任务选技能

| 想做的事 | 使用指南 | 单独下载 |
| --- | --- | --- |
| 查一家企业、处理名单或修订报告 | [企业尽职调查](skills/enterprise-due-diligence/README.md) | [尽调 ZIP](https://github.com/hzy2987147618-lab/enterprise-research-skills/releases/latest/download/enterprise-due-diligence.zip) |
| 核对工商、投融资、客户和单笔交易 | [企业信息核查](skills/enterprise-sources/README.md) | [核查 ZIP](https://github.com/hzy2987147618-lab/enterprise-research-skills/releases/latest/download/enterprise-sources.zip) |
| 按用途比较产品，画技术路线和经营图 | [企业研究制图](skills/enterprise-figures/README.md) | [制图 ZIP](https://github.com/hzy2987147618-lab/enterprise-research-skills/releases/latest/download/enterprise-figures.zip) |
| 删套话，保留数字、条件、否定与归因 | [中文审校](skills/humanizer-zh/SKILL.md) | [审校 ZIP](https://github.com/hzy2987147618-lab/enterprise-research-skills/releases/latest/download/humanizer-zh.zip) |

<details>
<summary><strong>查看产品树与可复制的任务示例</strong></summary>

![虚构的仓储机器人产品树](skills/enterprise-figures/assets/product.png)

**完整尽调**　研究【企业全称】，截至【日期】。按产品线核查采购、验收和回款，追查上市交易方披露，按 17 章生成中文报告。缺失的关键证据集中写明所需材料和用途。

**批量更新**　沿用名单原始行号，按法人去重。保留已核实且仍有效的事实，补查截止日后的更正和进展，逐家列明交付状态。

**股权制图**　先分开直接持股、穿透受益和表决权。只对同一法人、同一时点和同一分母画构成图，口径不齐就列表。

**中文审校**　删掉重复的评价，逐项核对数值、单位、日期和披露方。保留“拟”“约”和“尚未”的原意。

</details>

## 更新与复核

共用本地目录时，在这一处检查并更新。仅在 `git status --short` 没有未保存改动且已核对更新内容时运行后两行。

```sh
git status --short
git pull --ff-only
python sync.py --agent codex claude pi deepseek --check
```

链接共享的是本机文件。另一台电脑需拉取同一版本，上传型客户端需重新导入新版。进行中的对话可能仍在使用旧内容，更新后新开会话，重试上面的匿名案例。

查询服务、脚本和 Word/PDF 导出依赖实际可用的环境。[安装、可选扩展与故障排查](DOWNLOADS.md) · [测试和贡献](CONTRIBUTING.md) · [版本记录](CHANGELOG.md) · [安全反馈](SECURITY.md)

项目采用 [MIT 许可](LICENSE)。中文审校按跨客户端需求精简了入口和测试附件，保留[原作者的 MIT 声明](skills/humanizer-zh/LICENSE)。外部扩展遵循各自许可。
