[返回首页](README.md)　/　[最新版与校验文件](https://github.com/hzy2987147618-lab/enterprise-research-skills/releases/latest)

# 安装与更新

## 从 GitHub 安装

已准备好 Node.js 和 Git 时，第一行列出本仓库的唯一入口，第二行按提示选择客户端及安装范围。

```sh
npx skills add hzy2987147618-lab/enterprise-research-skills --list
npx skills add hzy2987147618-lab/enterprise-research-skills --skill enterprise-research
```

## 从旧版升级

- **原来上传的是 `enterprise-research.zip`**。备份定制内容后，用新版更新已有入口，避免在同一客户端再装一份。
- **原来安装了五项独立技能**。新版使用新名称，安装它不会自动撤销旧入口。先查清安装范围和目录指向，备份自己的修改。在新项目里验证新版，再从原客户端停用旧版研究入口。独立用于其他项目的中文审校或 A 股技能可以保留在其他环境。
- **原来通过目录联接或符号链接共享源码**。保留旧目录，在另一位置准备新版。直接更新旧目录会让指向旧路径的连接失效。先检查所有使用方，再按需解除旧连接并连接新版。不要通过链接清空源目录。

新开会话，确认能读到 `enterprise-research/SKILL.md` 和五份模块指南，再做[离线试用](README.md#先试一笔交付)。安装器的 `--list` 只检查指定仓库，不能排除客户端里还留着旧版。

## 上传或手动连接

**[下载 enterprise-research.zip](https://github.com/hzy2987147618-lab/enterprise-research-skills/releases/latest/download/enterprise-research.zip)**。上传和手动连接都用这一个文件。解压后核对下面三项，研究材料另外保存。

| 包内文件 | 用途 |
| --- | --- |
| `enterprise-research/SKILL.md` | 客户端识别的唯一入口 |
| `enterprise-research/modules/` | 五个模块的 GUIDE.md 和各自的参考规则、表头、脚本及许可 |
| `enterprise-research/sync.py` | 一台电脑共用一个目录时才运行。只导入技能无需运行 |

同一客户端只需上传、手动放入目录或用脚本连接一次。已有单项技能时先备份，在原来的安装方式下更新，避免同时加载同名规则。

## 办公客户端

| 客户端 | 从界面安装 | 本地共享 |
| --- | --- | --- |
| 千问办公 QwenWork | 扩展 → 技能 → 安装技能。选同一个 ZIP。如果要求上传文件，先解压并保留入口和所有辅助目录 | `--agent qwenwork` 对应 `~/.qwenworkcn/skills/` |
| WorkBuddy | 技能 → 添加技能 → 上传技能。选同一个 ZIP 或解压后的同名文件夹，再检查是否启用 | `--agent workbuddy` 对应 `~/.workbuddy/skills/` |
| 豆包办公（豆包工作） | 技能 → 添加 → 上传技能。选同一个 ZIP，或按提示选择直接含有 `SKILL.md` 的文件夹。若有工作伙伴设置，在使用的伙伴中启用 | 使用界面导入。更新时重新导入，不依赖客户端内部缓存路径 |

不同版本的按钮名称可能不同。若只接受单个 Markdown 文件，请在能读文件夹的环境中打开解压目录，让助手先读 SKILL.md。单独粘贴入口会缺少调查维度、写作细则和脚本。

安装后新开会话，输入“使用企业研究指南，仅回答这一个问题。去年披露的直接持股 40% 和本季披露的表决权 30% 能合成一张股权饼图吗？”应先分清时点和权利类型，保留表格，不推算其余股东占比。接着让助手说明它实际读到了哪份指南，确认辅助文件也可访问。

## 本地 Agent

运行连接脚本需要 Python 3.10+。路径里的 `~` 指当前用户主目录。手动安装时，把完整的 `enterprise-research` 文件夹放在下表目录里。也可以在解压目录运行连接脚本，只选需要的参数。多个参数共享同一路径时脚本会去重。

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

把解压目录放到固定位置，在 `enterprise-research` 内打开终端。Windows 用 `python`，macOS 和 Linux 可用 `python3`。不要在客户端扫描的 skills 目录内部再嵌套一份安装包。

```sh
python sync.py --agent qwenwork workbuddy codex pi deepseek claude --check
python sync.py --agent qwenwork workbuddy codex pi deepseek claude
python sync.py --agent qwenwork workbuddy codex pi deepseek claude --check
```

- **检查。** `--check` 只查看连接。返回 0 表示路径一致，1 表示尚未连接或有冲突，2 表示参数、目录、文件或权限异常。路径一致后仍需到客户端新开会话试用。
- **连接。** Windows 用目录联接，macOS 和 Linux 用目录符号链接。相同目标只连接一次。脚本不联网，不安装客户端。目录内的编辑会影响所有共享者，不要从任一客户端清空共享文件。
- **冲突。** 发现已有同名入口、旧模块或失效链接时整次停止写入。先把原文件备份到扫描目录以外，核对本地修改后再迁移。旧技能满足需要时可直接保留。目录不完整时重新解压。
- **更新。** 在别处解压新包，核对变更，备份定制内容后更新固定目录内的文件，重新检查连接。新开会话或在 Pi 执行 `/reload`。其他电脑要更新同一个包，上传型客户端要重新导入。目录连接不会同步聊天、密钥、底稿或账号。
- **仅能读取文件。** 把解压目录交给有权读取文件的助手，指定先读 SKILL.md，再按表打开模块指南。若读不到辅助目录，无法完整执行调查流程。没有脚本环境时按同一规则手工核查。

### 使用源码共享

在 v2 仓库根目录执行上面的共享命令。脚本连接 `skills/enterprise-research/`，只共享一个入口。更新同一主版本前检查 `git status --short` 和上游变更，备份定制内容后再更新，并用原连接参数加 `--check` 复核。

### Claude Code 插件方式

也可以进入 Claude Code，使用下列命令。插件版由插件管理器维护，同一客户端不再重复连接同名目录。

```text
/plugin marketplace add hzy2987147618-lab/enterprise-research-skills
/plugin install enterprise-research@enterprise-research-skills
```

## 按需扩展

| 需要的能力 | 怎么准备 |
| --- | --- |
| A 股公告、财务和交易方披露 | 已内置 [a-stock-data](skills/enterprise-research/modules/a-stock-data/GUIDE.md)，基于 3.10.5。只查公告时按公告层准备所需环境。无需再装同名技能 |
| 英文润色 | [humanizer 独立下载](https://codeload.github.com/blader/humanizer/zip/a7d8ee075f06e624024beac0d4485b179a5e16ab)，与中文审校分段使用 |
| 工商、股权、司法与公告 | [企业信息检索技能集](https://codeload.github.com/duhu2000/financial-services-qcc/zip/fb1289cf1c58fa99a3af37d594488400a22974b7) · [iFinD 安装入口](https://mcp.51ifind.com/gwstatic/static/ds_web/ifind-mcp-web/skills/SKILL_INSTALL_GUIDE.md)，按授权选择 |
| 外部网页与新闻 | [Agent Reach 下载](https://codeload.github.com/Panniantong/Agent-Reach/zip/3bf3f00078d32d023b3ee150906e7cd006312e8a) · [只读新闻服务](skills/enterprise-research/modules/enterprise-sources/scripts/server.py) · [连接说明](skills/enterprise-research/modules/enterprise-sources/connections.md) |
| 文档及图表 | 脚本复核 Word 和 CSV 仅需 Python 标准库。读取 XLSX 另需 openpyxl。绘图需要 Matplotlib 3.8+ 和中文字体。同版 PDF 页尾留白检查另需 PyMuPDF。Word 排版、目录和 PDF 导出需要另有文档工具 |

要把已检查的扩展与内置技能一起连接，可执行 `python sync.py --agent claude pi --extra "~/extensions/humanizer"`。扩展目录名必须与入口里的 name 一致。第三方包单独维护，更新前检查其许可和依赖。严格校验 YAML 的客户端如拒绝原版扩展，可在个人副本里把非标准的 origin 和 version 放到 metadata 下，保留原始版本与许可。

[回到匿名验收例](README.md#先试一笔交付) · [查看交付规则](skills/enterprise-research/modules/enterprise-due-diligence/GUIDE.md)
