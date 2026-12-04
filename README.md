# OKSENS 官网

`www.oksens.com` 的站点源码，GitHub Pages 托管，分支 `gh-pages`。

纯静态站点：没有构建步骤，改完文件直接推上去，1–2 分钟后生效。

## 目录

```
index.html                中文首页
en/index.html             英文首页
assets/css/style.css      全部样式（配色变量在文件最上方 :root 里）
assets/js/main.js         吸顶、手机菜单、滚动渐显
assets/img/               站点实际使用的图片（WebP / PNG）
doc/                      产品手册与 FAQ 的 PDF
img/                      原始图片素材，给 tools/build_images.py 用，站点不直接引用
tools/build_images.py     产品图片处理脚本（WebP）
tools/make_logo.py        品牌资产：logo、favicon、分享图
```

## 改文案

直接编辑 `index.html`（中文）或 `en/index.html`（英文），用编辑器打开搜索你要改的字即可。
两个语言版本结构一一对应，改完中文记得同步改英文。

改配色改 `assets/css/style.css` 顶部的 `:root`：

```css
--brand: #f89800;   /* 品牌橙，取自 logo */
--bg:    #0a0c10;   /* 页面底色 */
```

## 加图片

1. 把原始图片放进 `img/`。
2. 在 `tools/build_images.py` 的 `JOBS` 列表里加一行：`("输出名", "源文件名.png", 最大宽度, 最大高度, 质量, 是否裁透明边)`。
3. 运行 `python tools/build_images.py`，生成的 WebP 在 `assets/img/`。
4. 在 HTML 里引用 `assets/img/输出名.webp`，并写上 `width` / `height`（从脚本输出里抄）和 `loading="lazy"`。

脚本需要 Pillow：`pip install pillow`。

## 本地预览

```bash
python -m http.server 8080
```

打开 http://127.0.0.1:8080/ 。直接双击 index.html 也能看，但中文路径 PDF 下载可能不正常。

## 发布

```bash
git add -A
git commit -m "说明这次改了什么"
git push origin gh-pages
```

推送后 GitHub Pages 会自动重新发布，通常 1 分钟内完成。

## 注意

- 站点不依赖任何外部 CDN（字体、图标、脚本全部本地化），断网或海外网络都不会白屏。
- `.nojekyll` 不能删，它让 Pages 原样输出文件而不跑 Jekyll 构建。
- 已验证的对外参数只有这些：最小厚度 7 mm、分辨率 10–22 位、供电 5/12 VDC、接口 SSI/RS422、
  功耗 20 mA @ 5V、IP67、外径 58–250 mm（外壳版标准型号，定制已做到 364 mm）。加新参数前请与工程确认。
