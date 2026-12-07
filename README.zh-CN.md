<p align="right">
  <a href="./README.md">English</a> | <strong>简体中文</strong> | <a href="./spec/otto-dev-profile.md">Profile 规范</a>
</p>

# otto-dev-skills

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/zh-CN/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/zh-CN/hero-light.svg">
    <img src="./assets/readme/zh-CN/hero-light.svg" width="100%" alt="otto-dev-skills 总览图：左侧展示五个核心研发主流程 Skill（otto-dev、otto-spec、otto-build、otto-debug、otto-docs），右侧展示五类互不包含、绝不继承上游审批的 L0 至 L4 权限边界">
  </picture>
</p>

**`otto-dev-skills` 是面向编程 Agent 的英文主干研发主流程套件。** 它由 5 个精炼 `SKILL.md` 工作流、5 类互不包含的显式权限隔离（`L0`–`L4`）、脱敏跨窗口交接契约与单一权威源 `otto-dev` Profile v1 规范组成——新增业务脚本为 0，跨仓运行时 `import` 为 0。

<p align="center">
  <a href="#快速开始">快速开始</a> |
  <a href="#5-个核心主流程-skill">5 个核心 Skill</a> |
  <a href="#协作流向与权限边界">协作与权限边界</a> |
  <a href="#使用示例">使用示例</a> |
  <a href="#共享-otto-dev-profile-v1-规范">Profile v1</a> |
  <a href="#适用边界隐私与兼容性">边界与兼容</a>
</p>

## 快速开始

**前置条件：** 任意支持 `SKILL.md` 的编程 Agent 客户端；本地运行套件自检仅需 Python 3.10+ 标准库（无需 `pip install`）。

### 1. 安装套件

**命令行安装（推荐）：**

```bash
npx skills add Isaac-ingrid/otto-dev-skills
```

**或手动克隆**并将 `otto-dev-skills/skills` 目录登记到宿主 Skill 配置（如 `~/.gemini/config/skills.json`、`~/.claude/skills/` 或 `~/.codex/skills/`）：

```bash
git clone https://github.com/Isaac-ingrid/otto-dev-skills.git
```

### 2. 本地校验

**严格只读静态检查（零写盘、不生成字节码缓存）：**

```bash
python -B scripts/verify_repo.py --skip-tests
```

**完整套件校验（含集合单测）：**

```bash
python -B scripts/verify_repo.py
```

*完成标志：* 只读检查返回退出码 `0` 并打印 `CHECKS PASSED (skills, links/anchors, leak-scan, scripts/fixtures)`；完整校验中集合单测全部通过，命令返回退出码 `0`，且不修改仓库内跟踪文件。

## 5 个核心主流程 Skill

| Skill | 触发方式 | 核心职责 | 默认权限类 |
| :--- | :--- | :--- | :--- |
| **[`otto-dev`](./skills/otto-dev/SKILL.md)** | 显式使用（描述约束） | 套件导航、脱敏跨窗交接单、点名执行陌生大仓只读盘点、一手源调研与会话复盘 | `L0`（按需授权 `L1`） |
| **[`otto-spec`](./skills/otto-spec/SKILL.md)** | 显式设计前置（`design first` / `grill me` / `先定方案`） | 先查源码核实事实、追问取舍、锁定接口/接缝/切片、按需写隔离纯逻辑草模 | `L0`（按需授权 `L1`） |
| **[`otto-build`](./skills/otto-build/SKILL.md)** | 窄自动触发 | 1–2 文件小改直走短路径；新模块启用深模块词汇与接缝优先纵向 TDD；默认串行 | `L0` + `L2` |
| **[`otto-debug`](./skills/otto-debug/SKILL.md)** | 窄自动触发 | 先脱敏 `<REDACTED>`，先 `L0` 查证并按运行授权建反馈闭环、列 3–5 条可证伪假设、落根因回归 | `L0` 查证（按需授权 `L1`/`L2`） |
| **[`otto-docs`](./skills/otto-docs/SKILL.md)** | 窄自动触发 | 技术指南、API/CLI 契约、源码核验示例、迁移保链/锚点以及文内简洁 Mermaid 图 | `L0` + 文档范围编辑 |

## 协作流向与权限边界

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/zh-CN/architecture-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="./assets/readme/zh-CN/architecture-light.svg">
    <img src="./assets/readme/zh-CN/architecture-light.svg" width="100%" alt="十技能三列协作架构图：显式导航与设计前置、窄自动交付主干、五个独立专精仓通过虚线建议箭头衔接，并共同基于底层 otto-dev Profile v1 单一规范源">
  </picture>
</p>

定义在 [`phase-boundaries.md`](./skills/otto-dev/references/phase-boundaries.md) 中的 5 类权限（`L0`–`L4`）**互不包含，不是逐级放大阶梯**。`L3`（只读代码审查）绝不隐含 `L2`（改代码），上游建议下一步也绝不跨轮或跨窗口继承写权限：

- **`L0` 严格只读采集：** 读源码、查 `git status/diff/log`、在对话输出分析或脱敏交接单；不写临时文件与缓存，不运行有副作用的测试。
- **`L1` 产物草稿写入：** 仅按点名授权写入方案、ADR、`GLOSSARY.md`、交接单文件或隔离逻辑草模；不动生产代码。
- **`L2` 业务代码与局部测试：** 在确认范围内修改代码并跑最小红绿与模块单测；绝不自动提交或推送。
- **`L3` 审查与形式化验证：** 现成 Diff 交由 [`otto-code-review`](https://github.com/Isaac-ingrid/otto-code-review) 独立深审，并发/状态机竞态移交 [`otto-formal-verify`](https://github.com/Isaac-ingrid/otto-formal-verify)。
- **`L4` Git 发布与外部写入：** 全部提交、PR/MR、Ship 合入、恢复及 Worktree 创建与清理统一由 [`otto-git`](https://github.com/Isaac-ingrid/otto-git) 独占执行。

### 与既有 5 个独立专精仓的分工

本套件与 5 个独立专精仓按职责边界与停止点协作，实际触发隔离以新开宿主会话按 [`evals/trigger-and-handoff.md`](./evals/trigger-and-handoff.md) 实测为准：

| 交付物 / 任务类型 | 专精负责仓 |
| :--- | :--- |
| 风险分级 Diff 审查与 `--allow` 范围越界检查 | [`otto-code-review`](https://github.com/Isaac-ingrid/otto-code-review) |
| Sweep Grid 穷举、有界 TLA+ 双负向对照、隔离实证收据 | [`otto-formal-verify`](https://github.com/Isaac-ingrid/otto-formal-verify) |
| Commit、PR/MR、Ship 风险刹车、Sync/Clean/Recover、Worktree 生命周期 | [`otto-git`](https://github.com/Isaac-ingrid/otto-git) |
| 不改技术事实的中英文正文润色与声线去 AI 味 | [`otto-humanize`](https://github.com/Isaac-ingrid/otto-humanize) |
| 视觉 UI 布局、应用内图表交互/可访问性、Chrome DevTools 验收 | [`otto-ui-craft`](https://github.com/Isaac-ingrid/otto-ui-craft) |

## 使用示例

```text
# 先定方案再动手（L0 只读查证 + 追问收敛）
先别实现（design first），帮我追问清楚 src/queue 重试幂等边界与测试接缝。

# 按已定范围纵向 TDD（L0 + L2；交付后停止，不自动提交）
按已定范围实现 src/export/ 下的 CSV 过滤逻辑并跑红绿单测，复用 src/utils/format.ts。

# 原因不明排障（先 L0 查证；需执行复现闭环时先申请授权）
查一下为什么 parse_config() 偶发丢嵌套配置项，先说明最小复现闭环再决定下一步。

# 生成跨窗交接单（L0 对话输出；不泄露私密远端 URL 或密钥）
用 otto-dev 帮我写一份脱敏跨窗 Handoff，附 HEAD SHA、已跑验证命令与未决项。
```

## 共享 `otto-dev` Profile v1 规范

任意项目可在根目录 `AGENTS.md` 或 `CLAUDE.md` 中声明一段可选的 `## otto-dev` 约定（兼容 `oil-dev` / `dev-profile` 标题）。[`otto-git`](https://github.com/Isaac-ingrid/otto-git) 与 [`otto-code-review`](https://github.com/Isaac-ingrid/otto-code-review) 各自内置 [`spec/fixtures/profile-fixtures.json`](./spec/fixtures/profile-fixtures.json) 的只读副本校验一致性，保持零跨仓运行时 `import`。

- **可信基线读取：** 优先从已解析的 `<base_ref>` 读取（未传 `--base` 且无默认主干时回读 `HEAD`），对 `AGENTS.md` 与 `CLAUDE.md` 的 glob 列表做 Fail-Closed 并集。候选文件超过 `200,000` 字节上限或读取异常时绝不静默截断，也不回退工作区掩盖故障（`otto-git` 硬阻断；`otto-code-review` 标为 `trusted_base_ref_incomplete`）。
- **确定性匹配：** 保留前导点（`.github/**`），用 `O(M · K)` 段级动态规划支持任意长度 `/**/` 链，按路径段校验字符类括号，`do-not-edit` 全平台忽略大小写；不可判定规则以及未闭合/混合反引号语法错误在 `otto-git` 侧 Fail-Closed 硬阻断。
- **命令仅作数据：** `quick-test`、`full-test`、`merge-gate` 仅作上下文参考，在严格 `L0` 只读提示下绝不构成执行授权。

<details>
<summary><strong>可选：项目 AGENTS.md 中的 otto-dev 写法示例（点击展开）</strong></summary>

```markdown
## 开发约定（otto-dev）
- quick-test: `pnpm test --run`
- full-test: `pnpm -r test`
- merge-gate: `pnpm lint && pnpm test`
- high-risk: `src/auth/**`, `src/storage/**`
- do-not-edit: `vendor/**`, `.github/workflows/**`
- heavy-build: `packages/protocol/**`
- formal-watch: `src/protocol/**`
- file-limit: 500
```

完整规范见 [`spec/otto-dev-profile.md`](./spec/otto-dev-profile.md)。

</details>

## 适用边界、隐私与兼容性

- **适用场景：** 希望给日常编码 Agent 加上显式权限停止点、接缝优先测试纪律、跨窗脱敏续跑与统一项目护栏规则的个人或团队工程流。
- **不适用场景：** 无人值守全自动改码并直接合入主干、视觉 UI 原型打磨（请用 [`otto-ui-craft`](https://github.com/Isaac-ingrid/otto-ui-craft)）或 GitHub 首页视觉改版（请用 [`polish-github-readme`](https://github.com/Isaac-ingrid/polish-github-readme)）。
- **宿主显式调用说明：** 若宿主 `SKILL.md` frontmatter 仅识别 `name` 与 `description` 而无手动锁定开关，`otto-dev` 与 `otto-spec` 通过收窄描述约束触发；请在新会话用 [`evals/trigger-and-handoff.md`](./evals/trigger-and-handoff.md) 实测（含 20 正例、8 反例、2 组冷启动交接与 5 条盲测）。
- **本地优先与隐私：** 校验脚本仅依赖 Python 3.10+ 标准库、完全离线运行，不向当前会话外发送任何代码。Handoff 模板强制脱敏密钥、私密远端 URL 与认证头，仅记录所需环境变量名。
- **实测覆盖范围：** 集合单测、`verify_repo.py` 与脱离邻仓的独立本地运行均已在 Windows（Python 3.10+）实跑通过；macOS、Linux 与新会话宿主触发隔离待实机验证。

<details>
<summary><strong>仓库目录结构（点击展开）</strong></summary>

更新亮暗配对插图时，参见 [README SVG 主题校验](./assets/readme/THEME.md)。

```text
otto-dev-skills/
├── README.md / README.zh-CN.md      # 双语首页文档
├── LICENSE                          # MIT 许可证
├── assets/readme/
│   ├── THEME.md / dark-palette.json # 可复现的亮暗 SVG 配色映射与校验说明
│   └── {en,zh-CN}/                  # 亮暗自适应 SVG（锁定 prussian-indigo 配色）
├── spec/
│   ├── otto-dev-profile.md          # otto-dev Profile v1 单一规范源
│   └── fixtures/profile-fixtures.json # 跨仓共享行为测试夹具
├── skills/
│   ├── otto-dev/                    # 显式导航、权限闸、交接单、盘点调研、复盘
│   ├── otto-spec/                   # 源码核实追问、接缝切片、纯逻辑草模
│   ├── otto-build/                  # 短路径、深模块词汇、接缝优先纵向 TDD
│   ├── otto-debug/                  # 脱敏分权反馈闭环与根因回归
│   └── otto-docs/                   # 技术指南、源码核验示例、文内 Mermaid
├── evals/trigger-and-handoff.md     # 双语正反例、冷启动交接与自然语言盲测
├── scripts/verify_repo.py           # 零依赖结构、链接、防漏词与夹具哈希校验
└── tests/test_collection.py         # 套件结构与校验器回归测试
```

</details>

## 许可证

[MIT](./LICENSE)
