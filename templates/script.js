// ===== Friendship Story Website — 线圈相册 + 信件 =====

// === DATA — 由 build.py 自动注入 ===
const letters = [];
const albumPhotos = [];

// === 信件渲染 ===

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

// === 相册（6张/页） ===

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
        <div class="photo-card" onclick="openLightbox('${photo.src}')" title="${photo.label}">
          <img src="${photo.src}" alt="${photo.label}" loading="lazy">
          <span class="photo-label">${photo.label || ''}</span>
        </div>
      `;
    });
    html += '</div>';
  }

  // 翻页导航
  html += `
    <div class="page-nav">
      <button id="prev-page" onclick="changePage(-1)" ${currentPage === 0 ? 'disabled' : ''}>◀ 上一页</button>
      <span class="page-indicator">第 <span id="page-num">${currentPage + 1}</span> / ${totalPages} 页</span>
      <button id="next-page" onclick="changePage(1)" ${currentPage >= totalPages - 1 ? 'disabled' : ''}>下一页 ▶</button>
    </div>
  `;

  container.innerHTML = html;
  currentPage = 0;
}

function changePage(delta) {
  const pages = document.querySelectorAll('.photo-page');
  const total = pages.length;
  if (total === 0) return;

  pages[currentPage].classList.remove('active');
  currentPage = Math.max(0, Math.min(currentPage + delta, total - 1));
  pages[currentPage].classList.add('active');

  document.getElementById('page-num').textContent = currentPage + 1;
  document.getElementById('prev-page').disabled = currentPage === 0;
  document.getElementById('next-page').disabled = currentPage === total - 1;
}

// === 灯箱（点击放大） ===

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

// === 标签切换 ===

function switchTab(tabName) {
  document.querySelectorAll('.nav-tab').forEach(t => t.classList.remove('active'));
  document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
  document.querySelector(`.nav-tab[data-tab="${tabName}"]`).classList.add('active');
  document.getElementById(`${tabName}-section`).classList.add('active');
}

// === 初始化 ===

document.addEventListener('DOMContentLoaded', () => {
  renderLetters();
  renderAlbum();

  // 标签点击
  document.querySelectorAll('.nav-tab').forEach(tab => {
    tab.addEventListener('click', () => switchTab(tab.dataset.tab));
  });

  // 灯箱关闭
  const lb = document.getElementById('lightbox');
  lb.addEventListener('click', (e) => { if (e.target === lb) closeLightbox(); });
  document.querySelector('.lightbox-close').addEventListener('click', closeLightbox);

  // 键盘翻页 & 关闭
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') closeLightbox();
    if (e.key === 'ArrowLeft') changePage(-1);
    if (e.key === 'ArrowRight') changePage(1);
  });
});
