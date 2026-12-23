# oilbook-web-designer

把清单、表格、福利汇总、工具评测、课程文章或知识库，生成为参考 [Oil Book](https://book.oiloil.org) 出版物质感的**全宽流式交互网页（单文件 HTML）**。

- 一眼看懂：每条先给“适合谁 + 一句话判断 + 核心价值 / 怎么领 + 注意点避坑 + 核验链接”。
- 带鱼屏自适应：列表页 100% 铺满，密度三档「标准 / 紧凑·8栏+ / 超密·16栏+」，21:9 / 32:9 也能扫得过来。
- 四种视图：首页对号入座、速览卡片、01–0N 编号 3D 精装书封书架、全量搜索筛选库（32 / 64 / 128 / 全量 + 导出 CSV）。
- 纸质详情阅读页：居中 max-width: 1080px，§ 悬浮目录、衬线 / 非衬线切换、A- / 标准 / A+ 字号、收藏书签抽屉。

## 文件

| 文件 | 说明 |
| --- | --- |
| `SKILL.md` | Skill 本体：触发条件、5 字段数据结构、版式与校验规则、Gotchas |
| `examples/demo.html` | 可直接打开的示例页（6 条示例数据，演示全部视图与交互） |
| `scripts/check_web_app.py` | 交付前校验脚本：重复 ID、未绑定按钮、`alert/confirm/prompt`、localStorage 未包裹检查 |

## 安装

适用于遵循 Agent Skills 开放标准的工具（Claude Code、Codex、Cursor、Antigravity、WorkBuddy 等）：把整个 `oilbook-web-designer/` 文件夹复制到 skills 目录，例如：

```bash
# Claude Code / Codex（用户级）
cp -r oilbook-web-designer ~/.claude/skills/
cp -r oilbook-web-designer ~/.codex/skills/

# WorkBuddy（用户级）
cp -r oilbook-web-designer ~/.workbuddy/skills/
```

也可以直接把本仓库作为 skills 合集使用：每个 skill 一个文件夹。

## 使用

在对话里说，例如：

- “用 Oil Book 风格，把这张表转成网页”
- “做一个一眼看懂的福利看板，带鱼屏自适应多栏”
- “把这篇课程文章转成带 3D 书架和纸质阅读页的单文件 HTML”

触发后 agent 按 `SKILL.md` 的步骤执行：先提炼 5 字段人话数据，再生成单文件 HTML，最后跑 `scripts/check_web_app.py` 校验并截图检查排版。

## 校验示例页

```bash
python3 scripts/check_web_app.py examples/demo.html
```

## 来源

风格参照 Oil Book（book.oiloil.org）。本 skill 不复制该站内容，示例页数据为演示用的虚构条目，使用时请替换为真实数据并保留核验链接。
