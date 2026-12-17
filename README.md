# 嵌入式视觉作品集（静态站点）

这是部署在 GitHub Pages 上的个人作品集，线上地址：

[访问线上作品集](https://echo-rou.github.io/portfolio/)

站点以 `/portfolio/` 作为仓库页路径，纯静态，没有构建步骤，也不加载外部 JavaScript、字体或 CDN；页面、样式、交互脚本和 SVG 图示都在仓库内。仓库地址：<https://github.com/Echo-rou/portfolio>。

## 项目索引

| 项目 | 详情页 | 公开仓库 | 一句话说明 |
|---|---|---|---|
| BallVision：车载平衡滚球视觉系统 | [projects/ballvision.html](projects/ballvision.html) | <https://github.com/Echo-rou/edc2026-h-vision> | 2026 电赛 H 题视觉子系统：钢珠检测、轴标定、位置/速度估计与 UART 输出；展示“约 82 FPS”“约 31.5 ms”的既有口径 |
| 局域网提审 · 审核 · 交付工具 | [projects/lan-review.html](projects/lan-review.html) | <https://github.com/Echo-rou/lan-review-tool> | 同一局域网内的提审、浏览器审核评论、不可变版本快照与正式交付 |
| 工作经验库 Flutter 版 | [projects/work-experience.html](projects/work-experience.html) | <https://github.com/Echo-rou/work-experience-flutter> | Windows 桌面端 + iPhone PWA 的本地优先经验库，支持 HTTPS 配对与局域网同步 |
| 2026 数维杯秋季赛 B 题：协同移动观测车的无人机定位 | [projects/shuweibei-2026-b.html](projects/shuweibei-2026-b.html) | <https://github.com/Echo-rou/shuweibei-2026-b> | 三人团队数学建模作品：方位角观测的可见性、双车定位与调度、指向误差传播和扰动恢复；公开最终论文与可复现代码 |

首页（[index.html](index.html)）包含作品集、搜索与类别筛选、竞赛成果、关于和技术方向。BallVision 详情页与首页都标注电赛四川赛区**团队一等奖**为团队奖项，作品集只展示其中的视觉子系统工作。

## 文件结构

- `index.html`：首页，项目卡片、搜索/筛选、竞赛成果、关于、技术方向、联系。
- `projects/`：四个项目的详情页，记录工程决策、验证口径、已知限制和公开源码链接。
- `site.css`：全站样式，包含响应式布局和打印 / PDF 版式。
- `site.js`：渐进增强脚本，负责项目搜索、类别筛选、空状态、重置和打印按钮；禁用 JavaScript 时仍显示全部项目和原生打印能力。
- `assets/`：项目流程图与同步架构 SVG（`edc2026-pipeline.svg`、`review-flow.svg`、`sync-arch.svg`），以及数维杯的论文图（`shuweibei-site.png`、`shuweibei-routes.png`、`shuweibei-timeline.png`）。
- `scripts/validate_site.py`：无第三方依赖的静态检查脚本。
- `.github/workflows/validate.yml`：Pull Request 与手动触发的验证工作流，只有只读权限，不部署 Pages。
- `.github/workflows/pages.yml`：`main` 分支推送或手动触发的 Pages 部署工作流，部署前先运行同一个验证脚本。

## 本地预览

在仓库根目录启动任意静态文件服务器即可，不需要安装依赖：

```bash
python3 -m http.server 8000
```

Windows 若没有 `python3` 命令，可改用 `python -m http.server 8000` 或 `py -m http.server 8000`。然后打开：

- 首页：`http://localhost:8000/`
- 详情页：`/projects/ballvision.html`、`/projects/lan-review.html`、`/projects/work-experience.html`、`/projects/shuweibei-2026-b.html`

站内链接均使用相对路径，本地预览与 GitHub Pages 的 `/portfolio/` 子路径行为一致。预览服务器需要保持运行，结束时在终端按 `Ctrl+C`。

## 编辑说明

- 文案与结构直接改 `index.html` 或 `projects/*.html`，保持语义化 HTML 和现有锚点：首页 `#main`、`#hero`、`#portfolio`、`#achievements`、`#about`、`#skills`、`#contact`，以及项目卡片 `#project-ballvision`、`#project-lan-review`、`#project-work-experience`、`#project-shuweibei-2026-b`。
- 详情页锚点同样属于公开链接：BallVision 的 `#decisions`、`#pipeline`、`#verification`、`#limits`、`#source`；LAN 的 `#decisions`、`#flow`、`#verification`、`#limits`、`#source`；Flutter 的 `#decisions`、`#sync`、`#verification`、`#limits`、`#source`；数维杯的 `#decisions`、`#pipeline`、`#verification`、`#limits`、`#source`。修改时保留或增加重定向。
- 搜索与筛选依赖项目卡片上的 `data-project-card`、`data-category` 和 `data-search`。当前类别值为 `vision`、`lan-app`、`local-first`、`modeling`；新增项目时同步更新 `data-search` 关键词、首页卡片和 `scripts/validate_site.py` 的必要检查。
- 详情页复用根目录的 `site.css` 与 `site.js`，新增页面请继续使用相对路径，并补齐 `lang="zh-CN"`、标题、描述、canonical、`<main>` 和唯一 `<h1>`。
- 视觉调整集中在 `site.css` 的 `:root` 变量和对应组件；打印版式在文件末尾的 `@media print` 中。
- 内容口径以各公开项目 README 为准：保留 BallVision 的“约 82 FPS”“约 31.5 ms”限定词，并明确标注电赛四川赛区一等奖为团队奖项；不要添加未在公开源码或文档中出现的指标、联系方式或经历。
- 公开 README 的链接也受校验：`index.html` 必须包含指向四个项目仓库的链接，以及 BallVision README 的 `https://github.com/Echo-rou/edc2026-h-vision#11-fps-与延迟指标`。
- 数维杯页面的数字只取自最终提交论文；不要把历史 36 s 基线或扩展分析数字写成主结果，引用扩展数字时注明口径。

## 验证与部署

### 本地验证

提交前在仓库根目录运行（只做静态检查，不访问网络）：

```bash
python3 scripts/validate_site.py
```

预期输出：

```text
OK: 5 HTML files checked; local links, anchors, assets, metadata and public links passed.
```

脚本检查的内容：

- 必需文件是否存在（首页、样式、脚本、README、三个 SVG、四个详情页）；
- 所有 HTML 页面的本地链接、图片/样式/脚本等静态资源和锚点是否存在，拒绝路径逃出仓库；
- 是否引入外部脚本 / 样式 / 资源，外链必须使用 HTTPS；
- 重复 `id`、`lang="zh-CN"`、`<title>`、meta description、viewport、canonical / og:url、唯一 `<main>` 与唯一 `<h1>`；
- 首页必需锚点和四个公开仓库链接，以及“约 82”“约 31.5”“团队一等奖”“团队奖项”等公开口径文字；
- 四个详情页各自必需的锚点；
- `site.css` 中引用的本地资源是否存在。

### GitHub Pages 构建与发布

线上入口：<https://echo-rou.github.io/portfolio/>。仓库设置中的 **Pages Source 应保持为 GitHub Actions**；本仓库的工作流不修改仓库设置。

- **验证（PR / 手动）**：`.github/workflows/validate.yml` 在 `pull_request` 或 `workflow_dispatch` 时运行 `python3 scripts/validate_site.py`，`permissions` 仅有 `contents: read`，不会触发 Pages 发布。
- **部署（`main` 推送 / 手动）**：`.github/workflows/pages.yml` 的 `build` 作业先校验，然后把 `index.html`、`site.css`、`site.js`、`assets/`、`projects/` 复制到 `_site/` 并上传 Pages artifact；上传成功后，`deploy` 作业（仅该作业拥有 `pages: write`、`id-token: write`）发布该产物到 `github-pages` 环境。
- 查看结果：推送后在仓库 Actions 页面查看 “Deploy to GitHub Pages” 运行记录，完成后访问线上入口；Pages 环境页面会显示部署的 URL。
- 手动重新发布：在 Actions 中选择 “Deploy to GitHub Pages” 运行 workflow，或推送一次 `main`。

## 已知限制

- 站点是纯静态展示，没有后端、表单提交或数据存储；联系入口只链接到公开 GitHub 主页。
- 交互依赖`site.js` 提供的渐进增强脚本；禁用 JavaScript 时仍可阅读全部项目与使用浏览器原生打印。
- 页面中的项目指标与限制来自各公开仓库的 README/文档，本次整理未重新测量硬件或验证跨设备延迟；BallVision 的 82 FPS / 31.5 ms 属于其历史 640 链路的既有记录。
- 本地预览命令不执行 GitHub Pages 工作流本身；正式发布结果以 Actions 运行记录和线上页面为准。
