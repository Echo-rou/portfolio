# 廖绪洲 · 嵌入式视觉作品集

这是部署在 GitHub Pages `/portfolio/` 路径下的轻量静态作品集。站点没有构建步骤，也不加载外部 JavaScript 或 CDN；页面、样式、交互脚本和 SVG 图示都直接放在仓库里。

## 文件结构

- `index.html`：首页，包含作品集、搜索与类别筛选、竞赛成果、关于和技术方向。
- `projects/`：三个项目的详情页，记录工程决策、验证口径、已知限制和公开源码链接。
- `site.css`：全站样式，包含响应式布局和打印 / PDF 版式。
- `site.js`：渐进增强脚本，负责项目搜索、类别筛选、空状态、重置和打印按钮；禁用 JavaScript 时仍显示全部项目和原生打印能力。
- `assets/`：项目流程图与同步架构 SVG。
- `scripts/validate_site.py`：无第三方依赖的静态检查脚本。
- `.github/workflows/validate.yml`：Pull Request 与手动触发的验证工作流，只有只读权限，不部署 Pages。
- `.github/workflows/pages.yml`：`main` 分支推送或手动触发的 Pages 部署工作流，部署前先运行同一个验证脚本。

## 本地预览

在仓库根目录启动任意静态文件服务器即可，不需要安装依赖：

```bash
python3 -m http.server 8000
```

然后打开 `http://localhost:8000/`，详情页位于 `/projects/ballvision.html`、`/projects/lan-review.html` 和 `/projects/work-experience.html`。由于站内链接都使用相对路径，本地预览与 GitHub Pages 的 `/portfolio/` 子路径行为一致。

## 编辑说明

- 文案与结构直接改 `index.html` 或 `projects/*.html`，保持语义化 HTML 和现有锚点（`#main`、`#hero`、`#portfolio`、`#achievements`、`#about`、`#skills`、`#contact` 及各项目卡片 ID）。
- 搜索与筛选依赖项目卡片上的 `data-project-card`、`data-category` 和 `data-search`。当前类别值为 `vision`、`lan-app`、`local-first`；新增项目时同步更新 `data-search` 关键词、首页卡片和 `scripts/validate_site.py` 的必要检查。
- 详情页复用根目录的 `site.css` 与 `site.js`，新增页面请继续使用相对路径并补齐 `lang="zh-CN"`、标题、描述、canonical、`<main>` 和唯一 `<h1>`。
- 视觉调整集中在 `site.css` 的 `:root` 变量和对应组件；打印版式在文件末尾的 `@media print` 中。
- 内容口径以公开项目 README 为准：保留 BallVision 的“约 82 FPS”“约 31.5 ms”限定词，并明确标注电赛四川赛区一等奖为团队奖项；不要添加未在公开源码或文档中出现的指标、联系方式或经历。
- 项目详情页的 URL 片段（如 `#decisions`、`#verification`、`#limits`、`#source`）和首页锚点都属于公开链接的一部分，修改时请保留或增加重定向。

## 验证与部署

提交前在仓库根目录运行：

```bash
python3 scripts/validate_site.py
```

脚本会检查所有 HTML 页面的本地链接与锚点、静态资源是否存在、外部脚本 / 样式是否被引入、重复 ID、基本元数据、必要文件和首页公开链接。它不访问网络，适合本地和 CI 快速运行。

GitHub Actions 行为：

- Pull Request：`.github/workflows/validate.yml` 只运行验证脚本，`permissions` 仅有 `contents: read`，不会触发 Pages 发布。
- 推送到 `main` 或手动触发：`.github/workflows/pages.yml` 先运行 `validate` job，通过后才进入 `deploy` job 上传并部署站点。若验证失败，部署不会执行。
- 仓库设置中的 Pages Source 应保持为 GitHub Actions；本仓库的工作流不修改仓库设置。
