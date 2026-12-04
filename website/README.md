# 阅读站维护

在线地址：<https://cybermaxluo.github.io/AISecOps/>

阅读站使用 VitePress。正文仍维护在 `chapters/` 和 `docs/`，无需同步修改第二份书稿。`prepare.py` 从正式目录生成网页源文件、章节导航和图片资源，保留书稿的 GitHub 阅读链接。

## 本地运行

需要 Node.js 22 或更高版本、Python 3.10 或更高版本。

```sh
npm ci
npm run dev
```

打开 <http://127.0.0.1:4197/AISecOps/>。修改原始书稿后，重新运行开发命令以生成更新后的内容；主题文件支持热更新。

## 构建与检查

```sh
npm run check
npm run build
npx playwright install --only-shell chromium
npm run test:browser
```

- `check` 核对公开文件清单，并测试书稿转换和发布边界。
- `build` 生成全书，检查每个 HTML 页面的站内链接、图片引用和页内锚点。
- 浏览器检查覆盖各章页面、中文搜索、手机导航、图示放大、Mermaid 图、脚注和署名许可。

`npm run preview` 可预览构建产物。重新构建后，需要重启预览服务。

## 更新与发布

修改书稿或 `website/` 的站点源码，通过检查后推送到 `main`。GitHub Actions 会重新构建、运行浏览器检查，通过后部署到 Pages。首次启用时，在仓库 **Settings → Pages → Build and deployment** 中将来源设为 **GitHub Actions**。

新增或重命名章节、图片、绘图源文件时，同时更新 `website/publication.json` 的公开文件清单。生成器只收录清单中的书稿；文件名符合章节编号，也不会自动变成公开内容。补充章节后，还需更新 GitHub 详细目录中的对应入口，网站目录自动生成。

`website/.generated/`、`website/.vitepress/book.json` 和 `website/.vitepress/dist/` 均自动生成，不提交到 Git。审校报告、工作记录、截图和备份不属于公开站点内容；发布清单由 `check_publication.py` 检查，部署仅上传构建产物目录。

图片查看、中文搜索和主题切换在浏览器本地运行，无需账户，也不依赖外部搜索服务。书稿及图示沿用原仓库许可与第三方权利说明，详见根目录 README。
