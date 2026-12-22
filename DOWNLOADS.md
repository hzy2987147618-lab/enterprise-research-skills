[返回首页](README.md)　/　[最新版与校验文件](https://github.com/hzy2987147618-lab/enterprise-research-skills/releases/latest)

# 安装与更新

| 日常用法 | 选这个包 | 解压后应该看到什么 |
| --- | --- | --- |
| 在办公客户端添加一个综合技能 | [办公综合包](https://github.com/hzy2987147618-lab/enterprise-research-skills/releases/latest/download/enterprise-research.zip) | `enterprise-research/SKILL.md` 和四个模块的 `modules/` |
| 多个助手共享，或准备自己修改 | [完整项目](https://github.com/hzy2987147618-lab/enterprise-research-skills/releases/latest/download/enterprise-research-skills.zip) 或克隆仓库 | 根目录含 `sync.py`，四个技能位于 `skills/` |
| 已有部分技能，只缺一个 | [尽调](https://github.com/hzy2987147618-lab/enterprise-research-skills/releases/latest/download/enterprise-due-diligence.zip) · [核查](https://github.com/hzy2987147618-lab/enterprise-research-skills/releases/latest/download/enterprise-sources.zip) · [制图](https://github.com/hzy2987147618-lab/enterprise-research-skills/releases/latest/download/enterprise-figures.zip) · [审校](https://github.com/hzy2987147618-lab/enterprise-research-skills/releases/latest/download/humanizer-zh.zip) | 一个与技能同名的文件夹，内有 `SKILL.md` |

**同一个客户端选一种装法。** 综合包适合只提供一个上传入口的环境。完整项目需要从中选技能目录或运行脚本，不能直接当作单个技能上传。保存之前请检查内容，研究材料放在仓库外。

## 办公客户端

| 客户端 | 从界面安装 | 本地共享 |
| --- | --- | --- |
| 千问办公 QwenWork | 扩展 → 技能 → 安装技能。选综合包。如果要求上传文件，先解压并保留入口和所有辅助目录 | `--agent qwenwork` 对应 `~/.qwenworkcn/skills/` |
| WorkBuddy | 技能 → 添加技能 → 上传技能。选综合包或解压后的同名文件夹，再检查是否启用 | `--agent workbuddy` 对应 `~/.workbuddy/skills/` |
| 豆包办公（豆包工作） | 技能 → 添加 → 上传技能。选综合包，或按提示选择直接含有 `SKILL.md` 的文件夹。若有工作伙伴设置，在使用的伙伴中启用 | 使用界面导入。更新时重新导入，不依赖客户端内部缓存路径 |

不同版本的按钮名称可能不同。若只接受单个 Markdown 文件、不能添加辅助目录，请在可访问完整项目的环境里读取 [AGENTS.md](AGENTS.md)。单独粘贴入口会缺少调查维度、写作细则和脚本。

安装后新开会话，输入“使用企业研究指南，仅回答这一个问题。去年披露的直接持股 40% 和本季披露的表决权 30% 能合成一张股权饼图吗？”应先分清时点和权利类型，保留表格，不推算其余股东占比。接着让助手说明它实际读到了哪份指南，确认辅助文件也可访问。

## 本地 Agent

需要 Python 3.10+。路径里的 `~` 指当前用户主目录。在仓库根目录运行，只选需要的参数。多个参数共享同一路径时脚本会去重。

| 客户端 | 参数 | 默认位置 |
| --- | --- | --- |
| Codex | `codex` | `~/.agents/skills/`，同时检查旧 `~/.codex/skills/` 的同名项 |
| Pi Coding Agent | `pi` | `~/.agents/skills/`，独立目录也可选 `~/.pi/agent/skills/` |
| DeepSeek Harness | `deepseek` | `~/.agents/skills/`，独立目录也可选 `~/.dsh/skills/` |
| Claude Code | `claude` 或 `claude-code` | `~/.claude/skills/` |
| Gemini CLI、Cursor、OpenCode、Qwen Code | `gemini`、`cursor`、`opencode`、`qwen-code` | 采用兼容的 `~/.agents/skills/` 入口 |
| Qoder、CodeBuddy | `qoder`、`codebuddy` | `~/.qoder/skills/`、`~/.codebuddy/skills/` |
| OpenClaw、Hermes Agent | `openclaw`、`hermes` | `~/.openclaw/skills/`、`~/.hermes/skills/` |
| Trae、Trae 国内版 | `trae`、`trae-cn` | `~/.trae/skills/`、`~/.trae-cn/skills/` |

若配置了自定义根目录、企业受管目录或远程宿主，请用 `--target` 指向实际扫描的 skills 目录。DeepSeek Harness 会优先采用已设置的 DSH_AGENTS_HOME。自定义 `DSH_HOME` 时可指定其 skills 子目录。默认位置只表示安装目标。客户端是否加载、能否联网、能否执行 Python 和导出文档须分别确认。

### 多端同步

```sh
git clone https://github.com/hzy2987147618-lab/enterprise-research-skills.git
cd enterprise-research-skills
python sync.py --agent qwenwork workbuddy codex pi deepseek claude --check
python sync.py --agent qwenwork workbuddy codex pi deepseek claude
python sync.py --agent qwenwork workbuddy codex pi deepseek claude --check
```

1. 首次只检查时，未连接会返回 1。正式连接在 Windows 使用目录联接，在 macOS 和 Linux 使用目录符号链接。每个入口都指向本地仓库，脚本不联网。不要移动或删除这份仓库。
2. 返回 0 表示选中目录已指向同一份文件。返回 1 也可能表示有同名目录或断开的链接，脚本会标出路径。发现冲突时整次不写入。返回 2 表示参数、路径、权限或文件系统异常，修好后重跑检查。
3. 有定制版时先比较，保留独有内容并在其他位置备份。可以用 `--only` 跳过已经单独维护的技能。旧目录仍会被客户端优先读取时，核实入口后再决定如何迁移。不要在客户端直接删除指向共享目录的文件。
4. 更新前检查 `git status --short` 与本次变更。确认工作区干净再执行 `git pull --ff-only`，重新运行连接命令加入新增技能。新开会话或在 Pi 中执行 `/reload`。ZIP 快照不会自动追踪 Git 更新。
5. 跨电脑使用相同的发行版，或在各台电脑对照 `git rev-parse HEAD`。需要固定版本时可用 `git clone --branch v1.0.0 --depth 1 https://github.com/hzy2987147618-lab/enterprise-research-skills.git`。技能共享不会同步项目资料、历史对话、账号、密钥或 MCP 配置。

仅连接尽调和查证，或者指定两个已有项目的安装位置。

```sh
python sync.py --agent workbuddy qwenwork --only enterprise-due-diligence enterprise-sources
python sync.py --target "~/project-a/.agents/skills" --target "~/project-b/.claude/skills"
```

Windows 也可以在 PowerShell 中运行 `./install.ps1 -WhatIf` 检查默认目录，再运行 `./install.ps1`。若系统限制脚本，直接用 Python 命令。其他客户端若不接受目录链接，复制所需的完整技能目录或导入单项 ZIP，更新时需重新导入。

### Claude Code 插件方式

也可以进入 Claude Code，使用下列命令。插件版由插件管理器维护，同一客户端不再重复连接同名目录。

```text
/plugin marketplace add hzy2987147618-lab/enterprise-research-skills
/plugin install enterprise-research@enterprise-research-skills
```

### 使用通用 Skills CLI

已安装 Node.js 且允许下载 CLI 时，在终端先列出技能，再选择安装。由 CLI 管理的副本按该工具的更新机制维护。

```sh
npx skills add hzy2987147618-lab/enterprise-research-skills --list
npx skills add hzy2987147618-lab/enterprise-research-skills --skill enterprise-sources -a codex
```

## 按需扩展

| 需要的能力 | 怎么准备 |
| --- | --- |
| A 股公告、财务和交易方披露 | [a-stock-data 3.11.2 独立下载](https://codeload.github.com/simonlin1212/a-stock-data/zip/e48df42f8ca9fdd1096016f12d1e2db3e1caf2c1)。解压后将包含 SKILL.md 的文件夹命名为 `a-stock-data`，放在项目外。已有版本可直接用 |
| 英文润色 | [humanizer 独立下载](https://codeload.github.com/blader/humanizer/zip/a7d8ee075f06e624024beac0d4485b179a5e16ab)，与中文审校分段使用 |
| 工商、股权、司法与公告 | [企业信息检索技能集](https://codeload.github.com/duhu2000/financial-services-qcc/zip/fb1289cf1c58fa99a3af37d594488400a22974b7) · [iFinD 安装入口](https://mcp.51ifind.com/gwstatic/static/ds_web/ifind-mcp-web/skills/SKILL_INSTALL_GUIDE.md)，按授权选择 |
| 外部网页与新闻 | [Agent Reach 下载](https://codeload.github.com/Panniantong/Agent-Reach/zip/3bf3f00078d32d023b3ee150906e7cd006312e8a) · [只读新闻服务](mcp/cn-finance-news/server.py) · [连接说明](skills/enterprise-sources/connections.md) |
| 文档及图表 | 脚本复核 Word 和 CSV 仅需 Python 标准库。读取 XLSX 另需 openpyxl。绘图需要 Matplotlib 3.8+ 和中文字体。Word 排版、目录和 PDF 需要另有文档工具 |

要把已检查的扩展与内置技能一起连接，可执行 `python sync.py --agent claude pi --extra "~/extensions/a-stock-data"`。扩展目录名必须与入口里的 name 一致。第三方包单独维护，更新前检查其许可和依赖。严格校验 YAML 的客户端如拒绝原版扩展，可在个人副本里把非标准的 origin 和 version 放到 metadata 下，保留原始版本与许可。

[回到匿名验收例](README.md#先试一笔交付) · [查看交付规则](skills/enterprise-due-diligence/SKILL.md)
