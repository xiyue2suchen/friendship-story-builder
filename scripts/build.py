#!/usr/bin/env python3
"""
Friendship Story Website Builder — 一键构建友情回忆网站

用法:
  python3 build.py emails.zip [--output-dir ./my-site] [--title "我们的故事"]

工作流程:
  1. 解压 ZIP → 解析 .eml 邮件
  2. 提取正文（保留原文）+ 照片附件
  3. 压缩照片（~150KB/张）
  4. 生成 HTML/CSS/JS → site/ 目录
  5. 准备好推送 GitHub Pages
"""

import argparse
import email
import hashlib
import json
import os
import re
import shutil
import sys
import zipfile
from datetime import datetime
from email import policy
from email.utils import parsedate_to_datetime

from PIL import Image


# ─── Step 1: 解析邮件 ─────────────────────────────────────────

def parse_eml(filepath: str) -> dict | None:
    """解析单封 .eml 文件，返回 {subject, date, body, attachments: [...]}"""
    try:
        with open(filepath, 'rb') as f:
            msg = email.message_from_binary_file(f, policy=policy.default)
    except Exception:
        return None

    subject = msg['subject'] or '(无主题)'
    # 清理乱码主题
    try:
        subject = email.header.decode_header(subject)
        subject = ''.join(
            part.decode(charset or 'utf-8') if isinstance(part, bytes) else part
            for part, charset in subject
        )
    except Exception:
        subject = str(subject)

    # 日期
    date = None
    try:
        if msg['date']:
            date = parsedate_to_datetime(msg['date'])
    except Exception:
        pass

    # 正文 — 优先 text/plain，备选 text/html
    body = ''
    if msg.is_multipart():
        for part in msg.walk():
            ct = part.get_content_type()
            if ct == 'text/plain':
                try:
                    body = part.get_content()
                except Exception:
                    body = part.get_payload(decode=True, errors='replace')
                    if isinstance(body, bytes):
                        body = body.decode('utf-8', errors='replace')
                break
            elif ct == 'text/html' and not body:
                try:
                    body = part.get_content()
                except Exception:
                    body = ''
    else:
        try:
            body = msg.get_content()
        except Exception:
            body = msg.get_payload(decode=True, errors='replace')
            if isinstance(body, bytes):
                body = body.decode('utf-8', errors='replace')

    # 附件
    attachments = []
    for part in msg.walk():
        if part.get_content_maintype() == 'multipart':
            continue
        fn = part.get_filename()
        if fn:
            data = part.get_payload(decode=True)
            if data and len(data) > 100:
                ext = os.path.splitext(fn)[1].lower()
                if ext in ('.jpg', '.jpeg', '.png', '.gif', '.webp'):
                    attachments.append({'filename': fn, 'data': data})

    if not body and not attachments:
        return None  # 空邮件跳过

    return {
        'subject': subject.strip(),
        'date': date.isoformat() if date else '',
        'body': body.strip(),
        'attachments': attachments,
    }


def extract_emails(zip_path: str, workdir: str) -> list[dict]:
    """解压 ZIP，解析所有 .eml 邮件"""
    extract_dir = os.path.join(workdir, 'raw_emails')
    os.makedirs(extract_dir, exist_ok=True)

    print(f"📦 解压 {zip_path} ...")
    with zipfile.ZipFile(zip_path, 'r') as z:
        z.extractall(extract_dir)

    emails = []
    eml_files = sorted([
        os.path.join(extract_dir, f)
        for f in os.listdir(extract_dir)
        if f.lower().endswith('.eml')
    ])

    print(f"📧 找到 {len(eml_files)} 封邮件，开始解析 ...")
    for i, fp in enumerate(eml_files, 1):
        result = parse_eml(fp)
        if result:
            emails.append(result)
        if i % 50 == 0:
            print(f"  已处理 {i}/{len(eml_files)} ...")

    print(f"✅ 成功解析 {len(emails)} 封有效邮件")
    return emails


# ─── Step 2: 分组事件 ─────────────────────────────────────────

def group_into_events(emails: list[dict]) -> list[dict]:
    """将相关邮件归并为一个事件"""
    events = []
    used = set()

    # 按主题分组（去掉 Re: / Fwd:）
    def clean_subject(s):
        s = re.sub(r'^(Re|Fwd|回复|转发):\s*', '', s, flags=re.IGNORECASE).strip()
        return s

    threads = {}
    for i, e in enumerate(emails):
        key = clean_subject(e['subject'])
        threads.setdefault(key, []).append(i)

    for key, indices in threads.items():
        group_emails = [emails[i] for i in indices]
        first = group_emails[0]

        # 合并正文
        all_bodies = []
        seen_hashes = set()
        for e in group_emails:
            h = hashlib.md5(e['body'].encode()).hexdigest()
            if h not in seen_hashes and e['body']:
                seen_hashes.add(h)
                all_bodies.append(e['body'])

        # 合并照片
        all_photos = []
        for e in group_emails:
            for att in e['attachments']:
                all_photos.append(att)

        used.update(indices)

        events.append({
            'id': len(events) + 1,
            'title': key or f"事件 {len(events) + 1}",
            'date': first['date'],
            'content': '\n\n---\n\n'.join(all_bodies) if all_bodies else '',
            'photos': all_photos,
        })

    # 未分组的单封邮件（没有主题的）
    for i, e in enumerate(emails):
        if i not in used:
            events.append({
                'id': len(events) + 1,
                'title': e['subject'] or f"事件 {len(events) + 1}",
                'date': e['date'],
                'content': e['body'],
                'photos': e['attachments'],
            })

    # 按日期排序
    events.sort(key=lambda e: e['date'] or '')
    for i, ev in enumerate(events, 1):
        ev['id'] = i

    return events


# ─── Step 3: 保存照片 ─────────────────────────────────────────

def save_photos(events: list[dict], photos_dir: str) -> list[dict]:
    """提取所有照片，返回 [{src, label}]"""
    os.makedirs(photos_dir, exist_ok=True)
    album_photos = []
    seen_hashes = set()

    for ev in events:
        for att in ev['photos']:
            data = att['data']
            h = hashlib.md5(data).hexdigest()
            if h in seen_hashes:
                continue
            seen_hashes.add(h)

            # 验证是有效图片
            try:
                from io import BytesIO
                img = Image.open(BytesIO(data))
                img.verify()
            except Exception:
                continue

            # 保存
            ext = os.path.splitext(att['filename'])[1] or '.jpg'
            fname = f"photo_{len(album_photos) + 1}{ext}"
            fpath = os.path.join(photos_dir, fname)
            with open(fpath, 'wb') as f:
                f.write(data)
            album_photos.append({'src': f'images/{fname}', 'label': ev['title']})
            print(f"  📷 保存 {fname} ← {ev['title']}")

    print(f"✅ 共提取 {len(album_photos)} 张有效照片")
    return album_photos


# ─── Step 4: 压缩照片 ─────────────────────────────────────────

def compress_photos(photos_dir: str, max_dim=1200, quality=70):
    """压缩照片到合理大小"""
    for fname in os.listdir(photos_dir):
        if not fname.lower().endswith(('.jpg', '.jpeg', '.png')):
            continue
        fpath = os.path.join(photos_dir, fname)
        try:
            img = Image.open(fpath)
            if img.mode == 'RGBA':
                img = img.convert('RGB')
            img.thumbnail((max_dim, max_dim), Image.LANCZOS)
            img.save(fpath, 'JPEG', quality=quality, optimize=True)
            size_kb = os.path.getsize(fpath) / 1024
            print(f"  🗜️  {fname} → {size_kb:.0f}KB")
        except Exception as e:
            print(f"  ⚠️  压缩失败 {fname}: {e}")


# ─── Step 5: 生成网站 ─────────────────────────────────────────

HTML_TEMPLATE = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{TITLE}</title>
  <link rel="stylesheet" href="style.css">
  <link href="https://fonts.googleapis.com/css2?family=Ma+Shan+Zheng&family=ZCOOL+XiaoWei&display=swap" rel="stylesheet">
</head>
<body>
  <div class="scroll-bg"></div>

  <nav>
    <div class="nav-inner">
      <div class="nav-title">💫 {TITLE}</div>
      <div class="nav-tabs">
        <button class="nav-tab active" data-tab="letters">💌 信件</button>
        <button class="nav-tab" data-tab="album">📕 相册</button>
      </div>
    </div>
  </nav>

  <main>
    <div id="letters-section" class="section active">
      <!-- 由 JS 生成 -->
    </div>

    <div id="album-section" class="section">
      <div class="album-container">
        <div class="album-cover">
          <div class="cover-text">{TITLE}</div>
          <div class="cover-subtitle">{SUBTITLE}</div>
        </div>
        <div class="coil-binding">
          {COIL_RINGS}
        </div>
        <div class="album-pages" id="album-pages">
          <!-- 由 JS 生成 -->
        </div>
      </div>
    </div>
  </main>

  <div id="lightbox" class="lightbox">
    <span class="lightbox-close">&times;</span>
    <img class="lightbox-content" id="lightbox-img">
  </div>

  <script src="script.js"></script>
</body>
</html>'''


def build_site(events: list[dict], album_photos: list[dict], site_dir: str,
               photos_workdir: str,
               title="我们的故事", subtitle="那些闪闪发光的回忆"):
    """生成完整的静态网站"""
    os.makedirs(site_dir, exist_ok=True)
    images_dir = os.path.join(site_dir, 'images')
    os.makedirs(images_dir, exist_ok=True)

    # 1. 复制照片
    for photo in album_photos:
        fname = os.path.basename(photo['src'].replace('images/', ''))
        src = os.path.join(photos_workdir, fname)
        dst = os.path.join(images_dir, fname)
        if os.path.exists(src):
            shutil.copy2(src, dst)

    # 2. 生成 index.html
    coil_rings = '\n'.join('<div class="coil-ring"></div>' for _ in range(30))
    html = HTML_TEMPLATE.replace('{TITLE}', title).replace('{SUBTITLE}', subtitle)
    html = html.replace('{COIL_RINGS}', coil_rings)

    # 3. 生成 style.css
    css_path = os.path.join(os.path.dirname(__file__), '..', 'templates', 'style.css')
    if os.path.exists(css_path):
        shutil.copy2(css_path, os.path.join(site_dir, 'style.css'))

    # 4. 生成 script.js（内嵌数据）
    letters_js = json.dumps([{
        'id': e['id'],
        'title': e['title'],
        'date': e['date'][:10] if e['date'] else '',
        'content': e['content'],
    } for e in events], ensure_ascii=False, indent=2)

    photos_js = json.dumps(album_photos, ensure_ascii=False, indent=2)

    script_path = os.path.join(os.path.dirname(__file__), '..', 'templates', 'script.js')
    with open(script_path, encoding='utf-8') as f:
        script_js = f.read()

    script_js = script_js.replace(
        'const letters = [];',
        f'const letters = {letters_js};'
    )
    script_js = script_js.replace(
        'const albumPhotos = [];',
        f'const albumPhotos = {photos_js};'
    )

    with open(os.path.join(site_dir, 'script.js'), 'w', encoding='utf-8') as f:
        f.write(script_js)

    with open(os.path.join(site_dir, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(html)

    print(f"✅ 网站已生成到 {site_dir}/")
    print(f"   打开 {site_dir}/index.html 预览")


# ─── 主入口 ────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description='友谊回忆网站构建器')
    parser.add_argument('zipfile', help='包含 .eml 邮件的 ZIP 文件路径')
    parser.add_argument('--output-dir', '-o', default='./my-site',
                        help='输出目录（默认: ./my-site）')
    parser.add_argument('--title', default='我们的故事',
                        help='网站标题')
    parser.add_argument('--subtitle', default='那些闪闪发光的回忆',
                        help='网站副标题')
    parser.add_argument('--max-dim', type=int, default=1200,
                        help='照片最大边长（默认: 1200px）')
    parser.add_argument('--quality', type=int, default=70,
                        help='JPEG 压缩质量（默认: 70）')

    args = parser.parse_args()

    if not os.path.exists(args.zipfile):
        print(f"❌ 文件不存在: {args.zipfile}")
        sys.exit(1)

    workdir = os.path.join(args.output_dir, '.build')
    site_dir = args.output_dir

    os.makedirs(workdir, exist_ok=True)

    print("=" * 50)
    print("💫 友谊回忆网站构建器")
    print("=" * 50)

    # Step 1
    emails = extract_emails(args.zipfile, workdir)
    if not emails:
        print("❌ 未找到有效邮件")
        sys.exit(1)

    # Step 2
    print("\n📝 分组事件 ...")
    events = group_into_events(emails)
    print(f"✅ 归并为 {len(events)} 个事件")

    # Step 3
    print("\n📷 提取照片 ...")
    photos_dir = os.path.join(workdir, 'photos')
    album_photos = save_photos(events, photos_dir)

    # Step 4
    if album_photos:
        print(f"\n🗜️  压缩 {len(album_photos)} 张照片 ...")
        compress_photos(photos_dir, max_dim=args.max_dim, quality=args.quality)

    # Step 5
    print(f"\n🌐 生成网站 ({args.title}) ...")
    build_site(events, album_photos, site_dir, photos_dir,
               title=args.title, subtitle=args.subtitle)

    # 清理临时文件
    shutil.rmtree(workdir, ignore_errors=True)

    print(f"\n🎉 完成！下一步：")
    print(f"   cd {site_dir}")
    print(f"   git init && git add . && git commit -m '我的友情回忆网站'")
    print(f"   在 GitHub 创建仓库后推送，开启 Pages 即可上线！")


if __name__ == '__main__':
    main()
