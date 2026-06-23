<div align="center">

# 💫 友情回忆网站构建器
# 💫 Friendship Story Website Builder

### 把邮件里的故事，变成一本精美的在线相册书
### Turn your email archives into a beautiful online photo album

[![GitHub Pages](https://img.shields.io/badge/Deploy-GitHub%20Pages-blue?logo=github)](https://pages.github.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![AI Ready](https://img.shields.io/badge/🤖-AI%20Ready-orange)](#-for-ai-agents-recommended)

</div>

---

<div align="center">

# 🇨🇳 中文

</div>

## ✨ 它能做什么

把你和好朋友之间的邮件导出，自动生成一个**精美的静态网站**，包含信件时间线和线圈装订相册。

| 功能 | 效果 |
|------|------|
| 📝 **手写信件** | 保留邮件原文，温暖的卡片式排版 |
| 📕 **线圈相册** | 仿真实铁线圈装订，每页6张照片 |
| 🔍 **点击放大** | 点开照片全屏查看，键盘 ← → 翻页 |
| 🌙 **温馨主题** | 暖色调设计，适合回忆类网站 |
| 🌐 **免费部署** | 一键推送到 GitHub Pages，零成本 |

> **👉 在线示例：** [xiyue2suchen.github.io](https://xiyue2suchen.github.io)

---

## 🚀 三种使用方式

### 🥇 给 AI 智能体用（推荐）

把本仓库的 [`SKILL.md`](SKILL.md) 发给 AI：

**给 Hermes：**
```bash
/load friendship-story-website
然后说：帮我建一个友情回忆网站
```

**给 Claude Code / ChatGPT / Kimi 等：**
> 按这个 SKILL.md 帮我建一个友情回忆网站，邮件在这里

---

### 🥈 用 Python 脚本一键构建

```bash
# 1. 克隆
git clone https://github.com/xiyue2suchen/friendship-story-builder.git
cd friendship-story-builder

# 2. 安装依赖
pip install Pillow

# 3. 一键构建！
python3 scripts/build.py emails.zip --title "我们的故事"
```

**参数说明：**

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `emails.zip` | 必填 | 包含 .eml 邮件的 ZIP 文件 |
| `--title` | `我们的故事` | 网站标题 |
| `--subtitle` | `那些闪闪发光的回忆` | 网站副标题 |
| `--output-dir` | `./my-site` | 输出目录 |
| `--max-dim` | `1200` | 照片最大边长（像素） |
| `--quality` | `70` | 压缩质量（1-100） |

---

### 🥉 GitHub Template 一键部署

把这个仓库设为 **Template**，别人点 **"Use this template"** 即可复制：

1. 点右上角 **Settings** → 勾选 **Template repository**
2. 别人访问你的仓库时就能看到绿色 **"Use this template"** 按钮
3. 复制后把 `emails.zip` 放进去，推送，GitHub Actions 自动部署 🎉

---

## 📦 仓库结构

```
friendship-story-builder/
├── SKILL.md                     ← 🤖 AI 智能体专用指令
├── README.md                   ← 📖 本文件
├── scripts/
│   └── build.py                 ← 🐍 一键构建脚本
├── templates/
│   ├── style.css                ← 🎨 线圈相册样式
│   └── script.js                ← ⚡ 交互逻辑
└── .github/workflows/
    └── deploy.yml               ← 🚀 GitHub Actions 自动部署
```

---

## ⚠️ 常见问题

**Q: 邮件格式不是 .eml 怎么办？**
> 大多数邮箱（Gmail, QQ邮箱, 网易, Outlook）都支持导出为 .eml。搜索「XX邮箱 导出邮件」即可。

**Q: 照片太多会不会很慢？**
> 脚本会自动压缩每张照片到 ~150KB，18张照片总共约 3MB，加载飞快。

**Q: 不想用 GitHub Pages？**
> 生成的 `my-site/` 目录是纯静态文件，可上传到任何服务器 / OSS / Cloudflare Pages。

---

## 📄 开源协议

MIT — 随便用，随便改，欢迎分享。

---

<div align="center">
  <sub>用 💛 为友情打造</sub>
  <br>
  <sub>Built with 💛 for lasting friendships</sub>
</div>

---

<div align="center">

# 🇬🇧 English

</div>

## ✨ What It Does

Export emails between you and your friend, and automatically generate a **beautiful static website** with a timeline of handwritten-style letters and a coil-bound photo album.

| Feature | Effect |
|---------|--------|
| 📝 **Handwritten Letters** | Original email text preserved in warm card layout |
| 📕 **Coil Photo Album** | Realistic ring-bound album, 6 photos per page |
| 🔍 **Click to Enlarge** | Full-screen lightbox viewer, ← → keyboard navigation |
| 🌙 **Warm Theme** | Cozy color palette, perfect for memory sites |
| 🌐 **Free Hosting** | One-command deploy to GitHub Pages |

> **👉 Live Demo:** [xiyue2suchen.github.io](https://xiyue2suchen.github.io)

---

## 🚀 Three Ways to Use

### 🥇 For AI Agents (Recommended)

Give the [`SKILL.md`](SKILL.md) file from this repo to any AI agent:

**For Hermes:**
```bash
/load friendship-story-website
Then say: Build me a friendship story website
```

**For Claude Code / ChatGPT / Kimi / etc.:**
> Follow this SKILL.md to build a friendship story website. Emails are attached.

---

### 🥈 One-Click Python Script

```bash
# 1. Clone
git clone https://github.com/xiyue2suchen/friendship-story-builder.git
cd friendship-story-builder

# 2. Install dependencies
pip install Pillow

# 3. Build!
python3 scripts/build.py emails.zip --title "Our Story"
```

**Options:**

| Flag | Default | Description |
|------|---------|-------------|
| `emails.zip` | required | ZIP file containing .eml emails |
| `--title` | `我们的故事` | Website title |
| `--subtitle` | `那些闪闪发光的回忆` | Website subtitle |
| `--output-dir` | `./my-site` | Output directory |
| `--max-dim` | `1200` | Max photo dimension (px) |
| `--quality` | `70` | JPEG quality (1-100) |

---

### 🥉 GitHub Template (True One-Click)

Set this repo as a **Template**, others click **"Use this template"**:

1. Go to **Settings** → Check **Template repository**
2. Visitors will see the green **"Use this template"** button
3. They add their `emails.zip`, push, and GitHub Actions auto-deploys 🎉

---

## 📦 Repository Structure

```
friendship-story-builder/
├── SKILL.md                     ← 🤖 Instructions for AI agents
├── README.md                   ← 📖 This file
├── scripts/
│   └── build.py                 ← 🐍 Build script (extract → generate)
├── templates/
│   ├── style.css                ← 🎨 Coil album styles
│   └── script.js                ← ⚡ Interactive logic
└── .github/workflows/
    └── deploy.yml               ← 🚀 GitHub Actions auto-deploy
```

---

## ⚠️ FAQ

**Q: My emails aren't .eml format?**
> Most email providers (Gmail, QQ Mail, Outlook) support exporting as .eml. Search "export emails from [your provider]".

**Q: Too many photos = slow loading?**
> The script compresses each photo to ~150KB. 18 photos = ~3MB total, loads very fast.

**Q: I don't want GitHub Pages?**
> The generated `my-site/` directory is pure static files. Upload to any server / OSS / Cloudflare Pages.

---

## 📄 License

MIT — free to use, modify, and share.

---

<div align="center">
  <sub>Built with 💛 for lasting friendships</sub>
</div>
