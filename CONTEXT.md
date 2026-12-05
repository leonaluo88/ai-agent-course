# AI Agent 实战课 · 上下文（给接手的 agent）

生成：2026-12-05，Claude（painless-learning-web skill，规格：自学·从零规划）
网页：https://claude.ai/artifact/5zQaqVNx2u1LUr43AEKsum （artifact slug 28687bb9-d0e0-49f0-849d-82e0e464273c）

## 用户需求
- 主题：AI agent（Codex、Claude、WorkBuddy）能做到什么、怎么用、怎样赋能商业化中台数据分析和商业化销售。
- 受众：网页要**通用、可直接分享给同事**（商业化销售、中台数据分析岗）。不写个人信息、不写客户真名。
- 目标：学到“能自己搭可复用工作流”（skill、MCP、定时任务）。
- 数据红线：公司数据**只能用公司内部 AI（灵光AI）**。全课贯穿“外部 agent 造工具、内部 AI 跑数据”。
- 时间：不设上限，扎实详尽。

## 课程结构（9 课 / 66 步 / 52 知识点 / 79 题 / 约 12 小时）
L0 前置速补（大模型常识）→ L1 Agent 是什么（工具调用、循环、工作流 vs agent、五种模式）→ L2 产品地图与数据红线 → L3 派活基本功（四要素、上下文、计划、证据、迭代、程序式提示词）→ L4 搭可复用工作流（规则文件、交接文档、Skill、MCP、子代理、定时任务、做 Skill）→ L5 安全（分工、脱敏、提示注入、权限）→ L6 赋能中台数据分析 → L7 赋能商业化销售 → L8 落地与推广。
大类 5 个（基础认知/工具与选型/方法与技能/业务实战/安全与落地），能力簇 9 个。

## 源文件（本仓库 制作/）
- points.py：大类、能力簇、模块、知识点（id 不要改，进度按 id 存在 localStorage key `agent101-v1`）、模块主线
- lessons_a/b/c.py：各课步骤、讲解 HTML、题目
- refs.py：网络来源（均已核对）；glossary.py：术语与缩写
- build.py：校验（DAG、前置顺序、每点有题、缩写都在术语表）+ Graphviz 布局 → web/index.html 与 web/data/course.json
- template.html：前端（课堂/刷题/总览：地图、学习路径、文献库；搜索、计时器、术语、进度码、撤销）

## 仓库结构
- index.html：成品网页（可直接用浏览器打开；开 GitHub Pages 后即为站点首页）
- data/course.json：课程数据正本
- 制作/：构建源文件。重新生成：`cd 制作 && OUT=.. python3 build.py`（需要 graphviz 的 dot）；check.py / c2.py 是 Playwright 浏览器检查脚本
- CONTEXT.md：本文件

## 状态
- 2026-12-06 建仓库 leonaluo88/ai-agent-course 并推送；按用户要求改为公开，GitHub Pages 从 main 分支根目录部署：https://leonaluo88.github.io/ai-agent-course/ 。改内容后重新 build、提交并推送，Pages 会自动更新。
