---
name: friendship-story-website
description: "Use when building a friendship-story or relationship memory website from email archives. Creates a beautiful static site with handwritten-style letters, a coil-bound photo album (6 per page), and GitHub Pages deployment."
version: 2.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [website, email, photo-album, github-pages, friendship, creative]
    related_skills: [writing-plans, design-md]
---

# Friendship Story Website Builder

## Overview

Build a beautiful static website from email archives — extract meaningful letters and photos from a raw email dump, organize them into a timeline, and present them as a gorgeous friendship-story website with:

- **Handwritten-style letters** — rendered in a warm, cozy theme
- **Coil-bound photo album** — realistic 3D flip-book with metal rings, 6 photos per page
- **Photo lightbox** — click any photo to view full-size
- **GitHub Pages deployment** — free hosting, no server needed

The entire process is designed to be run by an AI agent with minimal user intervention. Give this skill to any Hermes/Claude Code/Codex agent and it will build the complete site.

> 💡 **也有一键脚本版：** 如果你不想用 AI，可以访问 GitHub 仓库直接运行 `python3 scripts/build.py emails.zip`
> 仓库地址：`https://github.com/xiyue2suchen/friendship-story-builder`

## When to Use

- Someone has a ZIP file of emails (or exported mail) containing personal correspondence and photos
- They want a beautiful static website to preserve and share memories
- They want a photo album that looks like a real book with coil binding
- They want to deploy it on GitHub Pages for free

**Don't use for:** General-purpose websites, blogs, e-commerce, or dynamic content.

## Prerequisites

- **Data**: A ZIP file containing `.eml` or `.msg` files (email exports), or a folder of emails
- **GitHub account** (for GitHub Pages deployment)
- **AI agent** (Hermes, Claude Code, Codex) with file/terminal/web tools

## Step-by-Step Workflow

### Step 1: Extract and Parse Emails

```bash
# Set your working directory
WORKDIR=~/friendship-story-site
mkdir -p "$WORKDIR"
cd "$WORKDIR"

# If you have a ZIP file
unzip path/to/emails.zip -d raw_emails/
```

Parse the emails to extract:
- **Subject** (becomes the letter title)
- **Date** (for timeline ordering)
- **Body text** (the letter content — USE VERBATIM, never summarize)
- **Attachments** (photos embedded in or attached to emails)

Use Python with `email` standard library for `.eml` files, or `mailbox` module:

```python
import email
import os
from email import policy
from email.utils import parsedate_to_datetime

def parse_eml(filepath):
    with open(filepath, 'rb') as f:
        msg = email.message_from_binary_file(f, policy=policy.default)
    subject = msg['subject'] or '(No Subject)'
    date = parsedate_to_datetime(msg['date']) if msg['date'] else None
    body = ""
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == 'text/plain':
                body = part.get_content()
                break
    else:
        body = msg.get_content()
    return {'subject': subject, 'date': date, 'body': body}
```

**Critical rule**: Keep the **original email text** — do NOT rewrite, summarize, or beautify the letter content. The authenticity of the original words is the whole point.

### Step 2: Extract Photos from Email Attachments

Extract image attachments (`.jpg`, `.jpeg`, `.png`) from emails:

```python
def extract_attachments(msg, output_dir):
    images = []
    for part in msg.walk():
        if part.get_content_maintype() == 'multipart':
            continue
        if part.get('Content-Disposition') is None:
            continue
        filename = part.get_filename()
        if filename and filename.lower().endswith(('.jpg', '.jpeg', '.png')):
            # Filter zero-byte and corrupted files
            data = part.get_payload(decode=True)
            if data and len(data) > 100:
                filepath = os.path.join(output_dir, filename)
                with open(filepath, 'wb') as f:
                    f.write(data)
                images.append(filepath)
    return images
```

**IMPORTANT**: Validate all extracted images — check file size (>100 bytes), check JPEG magic bytes (`FF D8 FF`), and verify they actually decode with PIL/Pillow. Corrupted base64 decodes produce 16-byte garbage files.

### Step 3: Group Emails into Events

Not every email is a separate story. Group related emails:

- Emails with the same subject thread → one event
- Emails from the same day/occasion → one event
- Photo-only emails (no body text) → attach photos to the nearest event

Output a JSON structure:

```json
[
  {
    "id": 1,
    "title": "第一次相遇",
    "date": "2020-03-14",
    "content": "Original email text...",
    "images": ["photo1.jpg", "photo2.jpg"]
  }
]
```

### Step 4: Compress Photos

Compress all photos to reduce page load time. Target **~3MB total** for 15-20 photos.

```python
from PIL import Image
import os

def compress_photos(src_dir, dst_dir, target_size_mb=3, max_dim=1200):
    os.makedirs(dst_dir, exist_ok=True)
    total = 0
    for fname in sorted(os.listdir(src_dir)):
        if not fname.lower().endswith(('.jpg', '.jpeg', '.png')):
            continue
        img = Image.open(os.path.join(src_dir, fname))
        if img.mode == 'RGBA':
            img = img.convert('RGB')
        img.thumbnail((max_dim, max_dim), Image.LANCZOS)
        quality = 70
        path = os.path.join(dst_dir, fname)
        img.save(path, 'JPEG', quality=quality, optimize=True)
        total += os.path.getsize(path)
    return total
```

### Step 5: Build the Website

Create three files in your site directory:

**Directory structure:**
```
site/
├── index.html
├── style.css
├── script.js
├── images/          ← compressed photos
└── reference.html   (optional: reference image for the handwriting font)
```

#### A. HTML Structure (`index.html`)

The site has two main sections:
1. **Letters tab** — scrollable timeline of handwritten letters
2. **Album tab** — the coil-bound photo album book

Key HTML skeleton:

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>网站标题</title>
  <link rel="stylesheet" href="style.css">
  <!-- Google Fonts for handwritten feel -->
  <link href="https://fonts.googleapis.com/css2?family=Ma+Shan+Zheng&family=ZCOOL+XiaoWei&display=swap" rel="stylesheet">
</head>
<body>
  <!-- Navigation -->
  <nav>
    <div class="nav-title">❤️ 网站标题</div>
    <div class="nav-tabs">
      <button class="nav-tab active" data-tab="letters">💌 信件</button>
      <button class="nav-tab" data-tab="album">📕 相册</button>
    </div>
  </nav>

  <!-- Letters Section -->
  <div id="letters-section" class="section active">
    <!-- Each letter as a card -->
  </div>

  <!-- Album Section -->
  <div id="album-section" class="section">
    <div class="album-container">
      <div class="album-cover">
        <div class="cover-text">相册标题</div>
      </div>
      <div class="album-pages" id="album-pages">
        <!-- Photo pages generated by JS -->
      </div>
    </div>
  </div>

  <!-- Lightbox (full-size photo viewer) -->
  <div id="lightbox" class="lightbox">
    <span class="lightbox-close">&times;</span>
    <img class="lightbox-content" id="lightbox-img">
  </div>

  <script src="script.js"></script>
</body>
</html>
```

#### B. Coil-Bound Photo Album CSS (`style.css`)

This is the most visually impactful part — the album should look like a **real physical book with metal coil binding**.

**Design specs:**
- Deep brown textured cover (leather look with CSS gradient)
- Silver/grey **coil rings** along the top edge (3D effect with CSS shadows)
- Off-white/cream pages with subtle paper texture
- Each "page" = a 2-column × 3-row grid = 6 photos
- Photos have white Polaroid-style borders
- Page flip animation (CSS transform + transition)

```css
/* ========== COIL-BOUND ALBUM ========== */

.album-container {
  max-width: 1100px;
  margin: 20px auto;
  padding: 0 20px;
}

/* Album Cover */
.album-cover {
  position: relative;
  background: linear-gradient(145deg, #3e2723 0%, #5d4037 40%, #4e342e 100%);
  border-radius: 8px 8px 0 0;
  padding: 30px;
  text-align: center;
  min-height: 120px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 15px rgba(0,0,0,0.3), inset 0 1px 0 rgba(255,255,255,0.1);
  border: 1px solid #3e2723;
  border-bottom: none;
}

.cover-text {
  font-family: 'Ma Shan Zheng', 'ZCOOL XiaoWei', cursive;
  font-size: 2.2em;
  color: #d4a574;
  text-shadow: 1px 1px 3px rgba(0,0,0,0.5);
  letter-spacing: 4px;
}

.cover-subtitle {
  font-size: 1em;
  color: #b8956a;
  margin-top: 8px;
  opacity: 0.8;
}

/* Coil Rings */
.coil-binding {
  display: flex;
  justify-content: space-around;
  padding: 6px 15px;
  background: linear-gradient(to bottom, #e0e0e0, #bdbdbd, #9e9e9e);
  border-left: 2px solid #8a8a8a;
  border-right: 2px solid #8a8a8a;
  position: relative;
  z-index: 2;
  box-shadow: 0 2px 4px rgba(0,0,0,0.2);
}

.coil-ring {
  width: 22px;
  height: 18px;
  border: 3px solid #757575;
  border-radius: 50%;
  background: radial-gradient(circle at 30% 30%, #e0e0e0, #9e9e9e);
  box-shadow: inset 0 1px 2px rgba(255,255,255,0.5), 0 2px 3px rgba(0,0,0,0.3);
  position: relative;
  transform: perspective(15px) rotateX(-3deg);
}

/* Page Area */
.album-pages {
  background: linear-gradient(135deg, #faf6ed 0%, #f5edd6 50%, #efe5cc 100%);
  border: 1px solid #d4c5a9;
  border-top: none;
  border-radius: 0 0 8px 8px;
  padding: 20px;
  min-height: 400px;
  box-shadow: 0 6px 20px rgba(0,0,0,0.15), inset 0 1px 0 rgba(255,255,255,0.5);
  position: relative;
}

/* Subtle paper texture overlay */
.album-pages::before {
  content: '';
  position: absolute;
  top: 0; left: 0; right: 0; bottom: 0;
  background: repeating-linear-gradient(
    0deg,
    transparent,
    transparent 30px,
    rgba(210, 180, 140, 0.08) 30px,
    rgba(210, 180, 140, 0.08) 31px
  );
  pointer-events: none;
}

/* Photo Grid Page */
.photo-page {
  display: none;
  grid-template-columns: repeat(3, 1fr);
  gap: 15px;
  animation: pageFadeIn 0.5s ease;
}

.photo-page.active {
  display: grid;
}

@keyframes pageFadeIn {
  from { opacity: 0; transform: rotateY(-8deg); }
  to { opacity: 1; transform: rotateY(0deg); }
}

/* Photo Card (Polaroid-style) */
.photo-card {
  background: white;
  padding: 8px 8px 30px 8px;
  box-shadow: 0 3px 10px rgba(0,0,0,0.15), 0 1px 3px rgba(0,0,0,0.1);
  border-radius: 2px;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
  cursor: pointer;
  position: relative;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.photo-card:hover {
  transform: translateY(-5px) scale(1.02);
  box-shadow: 0 8px 25px rgba(0,0,0,0.2);
}

.photo-card img {
  width: 100%;
  height: 160px;
  object-fit: cover;
  border-radius: 1px;
  display: block;
}

.photo-card .photo-label {
  position: absolute;
  bottom: 8px;
  font-size: 0.75em;
  color: #888;
  font-family: 'ZCOOL XiaoWei', serif;
}

/* Page Navigation */
.page-nav {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 20px;
  margin-top: 20px;
  padding-top: 15px;
  border-top: 1px dashed #d4c5a9;
}

.page-nav button {
  background: linear-gradient(to bottom, #8d6e63, #6d4c41);
  color: white;
  border: none;
  padding: 8px 25px;
  border-radius: 20px;
  cursor: pointer;
  font-size: 1em;
  transition: all 0.3s ease;
  box-shadow: 0 2px 5px rgba(0,0,0,0.2);
}

.page-nav button:hover {
  background: linear-gradient(to bottom, #a1887f, #795548);
  transform: scale(1.05);
}

.page-nav button:disabled {
  background: #ccc;
  cursor: not-allowed;
  transform: none;
  box-shadow: none;
}

.page-nav .page-indicator {
  font-family: 'Ma Shan Zheng', cursive;
  font-size: 1.2em;
  color: #5d4037;
}

/* ========== LIGHTBOX ========== */

.lightbox {
  display: none;
  position: fixed;
  z-index: 1000;
  left: 0;
  top: 0;
  width: 100%;
  height: 100%;
  background: rgba(0,0,0,0.92);
  justify-content: center;
  align-items: center;
}

.lightbox.active {
  display: flex;
}

.lightbox-content {
  max-width: 90%;
  max-height: 90%;
  object-fit: contain;
  border-radius: 4px;
  box-shadow: 0 0 30px rgba(0,0,0,0.5);
}

.lightbox-close {
  position: absolute;
  top: 20px;
  right: 30px;
  color: white;
  font-size: 3em;
  cursor: pointer;
  transition: transform 0.3s;
  z-index: 1001;
}

.lightbox-close:hover {
  transform: rotate(90deg);
}

/* ========== RESPONSIVE ========== */

@media (max-width: 768px) {
  .photo-page {
    grid-template-columns: repeat(2, 1fr);
    gap: 10px;
  }
  .photo-card img {
    height: 120px;
  }
  .cover-text {
    font-size: 1.6em;
  }
}
```

#### C. JavaScript (`script.js`)

```javascript
// ========== DATA ==========

const letters = [
  // Generated from email extraction — one object per event
  // {
  //   id: 1,
  //   title: "信件标题",
  //   date: "2020-03-14",
  //   content: "原始邮件内容..."
  // }
];

const albumPhotos = [
  // { src: "images/photo1.jpg", label: "照片说明" },
  // { src: "images/photo2.jpg", label: "照片说明" }
];

// ========== LETTERS ==========

function renderLetters() {
  const container = document.getElementById('letters-section');
  container.innerHTML = letters.map(l => `
    <div class="letter-card">
      <div class="letter-header">
        <span class="letter-date">${l.date}</span>
        <h2 class="letter-title">${l.title}</h2>
      </div>
      <div class="letter-content">${l.content.replace(/\n/g, '<br>')}</div>
    </div>
  `).join('');
}

// ========== ALBUM (6 photos per page) ==========

const PHOTOS_PER_PAGE = 6;
let currentPage = 0;

function renderAlbum() {
  const container = document.getElementById('album-pages');
  const totalPages = Math.ceil(albumPhotos.length / PHOTOS_PER_PAGE);

  let html = '';
  for (let p = 0; p < totalPages; p++) {
    const pagePhotos = albumPhotos.slice(p * PHOTOS_PER_PAGE, (p + 1) * PHOTOS_PER_PAGE);
    html += `<div class="photo-page ${p === 0 ? 'active' : ''}" data-page="${p}">`;
    pagePhotos.forEach(photo => {
      html += `
        <div class="photo-card" onclick="openLightbox('${photo.src}')">
          <img src="${photo.src}" alt="${photo.label}" loading="lazy">
          <span class="photo-label">${photo.label || ''}</span>
        </div>
      `;
    });
    html += '</div>';
  }

  // Page navigation
  html += `
    <div class="page-nav">
      <button id="prev-page" onclick="changePage(-1)" ${currentPage === 0 ? 'disabled' : ''}>◀ 上一页</button>
      <span class="page-indicator">第 <span id="page-num">${currentPage + 1}</span> / ${totalPages} 页</span>
      <button id="next-page" onclick="changePage(1)" ${currentPage === totalPages - 1 ? 'disabled' : ''}>下一页 ▶</button>
    </div>
  `;

  container.innerHTML = html;
  currentPage = 0;
}

function changePage(delta) {
  const pages = document.querySelectorAll('.photo-page');
  const total = pages.length;
  pages[currentPage].classList.remove('active');
  currentPage = (currentPage + delta + total) % total;
  pages[currentPage].classList.add('active');

  document.getElementById('page-num').textContent = currentPage + 1;
  document.getElementById('prev-page').disabled = currentPage === 0;
  document.getElementById('next-page').disabled = currentPage === total - 1;
}

// ========== LIGHTBOX ==========

function openLightbox(src) {
  const lb = document.getElementById('lightbox');
  const img = document.getElementById('lightbox-img');
  img.src = src;
  lb.classList.add('active');
  document.body.style.overflow = 'hidden';
}

function closeLightbox() {
  document.getElementById('lightbox').classList.remove('active');
  document.body.style.overflow = '';
}

// Close on click outside image, or on X
document.addEventListener('DOMContentLoaded', () => {
  const lb = document.getElementById('lightbox');
  lb.addEventListener('click', (e) => {
    if (e.target === lb) closeLightbox();
  });
  document.querySelector('.lightbox-close').addEventListener('click', closeLightbox);

  // Keyboard navigation
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') closeLightbox();
    if (e.key === 'ArrowLeft') changePage(-1);
    if (e.key === 'ArrowRight') changePage(1);
  });
});

// ========== INIT ==========

renderLetters();
renderAlbum();
```

### Step 6: Deploy to GitHub Pages

```bash
# 1. Create repository on GitHub (or use existing)
# Name: <username>.github.io

# 2. Initialize and push
cd site/
git init
git checkout -b main
git add .
git commit -m "Initial commit: friendship story website"
git remote add origin https://github.com/<username>/<username>.github.io.git
git push -u origin main

# Or use gh CLI:
gh repo create <username>.github.io --public --source=. --remote=origin --push
```

3. In GitHub repo → Settings → Pages → Deploy from branch `main`, folder `/ (root)`
4. Your site will be live at `https://<username>.github.io`

### Step 7: (Optional) Add a Handwriting Font Reference

If you want a realistic handwriting font, add a reference image page (`reference.html`):

```html
<!DOCTYPE html>
<html>
<body>
  <img src="fonts/your-handwriting-sample.jpg" style="max-width:100%">
</body>
</html>
```

Then use Google Fonts like `Ma Shan Zheng` (马善政楷书) or `ZCOOL XiaoWei` (站酷小魏体) as the nearest digital handwriting styles.

## Configuration Options

| Option | Default | Description |
|--------|---------|-------------|
| Photos per page | 6 | Grid: 3 cols × 2 rows |
| Max photo dimension | 1200px | Larger = better quality but slower |
| JPEG quality | 70 | 60-85 range. 70 is good balance |
| Total photo size target | ~3MB | For 18 photos. Adjust for more/fewer |
| Theme colors | Warm brown/cream | Customize in CSS variables |
| Handwriting font | Ma Shan Zheng | Chinese handwritten, Google Fonts |

## Common Pitfalls

1. **Summarizing email content instead of using verbatim text.** The whole point is authenticity. Always use original text. This is the #1 mistake.

2. **Saving corrupted images from base64 decode failures.** Always validate with `PIL.Image.open()` and check file size > 100 bytes. Many "images" extracted from broken base64 are 16-byte garbage.

3. **Skipping photo compression.** Uncompressed photos from phones can be 3-5MB each. 18 photos = 90MB. The site will be unacceptably slow. Always compress to ~150-250KB per photo.

4. **Forgetting to validate image count.** After extraction, count: `ls *.jpg | wc -l`. If count seems wrong, the extraction missed some attachments.

5. **Not testing locally before deployment.** Open `index.html` in a browser directly. Fix layout issues before pushing to GitHub.

6. **Using `cat` or `echo` to write HTML.** The site files are 300-500+ lines. Always use `write_file` tool to avoid escaping issues.

7. **Binding photos to the wrong letter.** Cross-reference email subjects and attachment metadata. A photo may belong to the email before or after it, not the email it was attached to.

## Verification Checklist

- [ ] All letters display original email text (not AI rewrite)
- [ ] All photos display correctly (no broken images)
- [ ] Album shows correct number of pages (ceil(photoCount / 6))
- [ ] Clicking a photo opens lightbox with full-size image
- [ ] Page navigation (prev/next) works, keyboard arrows work
- [ ] Coil binding and cover render correctly
- [ ] Site is responsive on mobile (2 columns instead of 3)
- [ ] All images load within reasonable time (check Network tab)
- [ ] GitHub Pages is live and accessible
- [ ] Navigation tabs switch between Letters and Album sections

## One-Shot Recipe: Quick Start

```bash
# Given: emails.zip in current directory
# 1. Extract
unzip emails.zip -d raw/

# 2. Run extraction script
python extract_emails.py raw/ output.json output/images/

# 3. Compress
python compress_images.py output/images/ site/images/ --max-dim 1200 --quality 70

# 4. Build HTML with data from output.json
# (See HTML/CSS/JS templates above)

# 5. Deploy
cd site/
git init && git add . && git commit -m "Friendship story site"
gh repo create --public --source=. --push
```
