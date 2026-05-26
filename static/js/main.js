// ===== THEME =====
// setTheme() est défini dans base.html (inline) pour être disponible immédiatement.
// Ici on se contente d'initialiser les boutons au chargement.
function initTheme() {
  const current = document.documentElement.getAttribute('data-theme') || 'dark';
  document.querySelectorAll('.theme-btn').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.theme === current);
  });
}

// ===== 3D CARD TILT =====
function initCardTilt() {
  document.querySelectorAll('.listing-card-wrapper').forEach(wrapper => {
    const card = wrapper.querySelector('.listing-card');
    if (!card) return;

    wrapper.addEventListener('mousemove', e => {
      const rect = wrapper.getBoundingClientRect();
      const x = (e.clientX - rect.left) / rect.width;
      const y = (e.clientY - rect.top) / rect.height;
      const rotY = (x - 0.5) * 20;
      const rotX = (0.5 - y) * 10;
      card.style.transform = `perspective(1000px) rotateY(${rotY}deg) rotateX(${rotX}deg) translateZ(20px) translateY(-8px)`;
      card.style.boxShadow = `${rotY * -1.5}px ${rotX * 1.5}px 40px rgba(108,99,255,0.4)`;
    });

    wrapper.addEventListener('mouseleave', () => {
      card.style.transform = '';
      card.style.boxShadow = '';
    });
  });
}

// ===== SCROLL TO TOP =====
function initScrollTop() {
  const btn = document.querySelector('.scroll-top');
  if (!btn) return;
  window.addEventListener('scroll', () => {
    btn.classList.toggle('visible', window.scrollY > 300);
  });
  btn.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
}

// ===== IMAGE GALLERY =====
function initGallery() {
  const main = document.getElementById('main-image');
  if (!main) return;
  document.querySelectorAll('.listing-img-thumb').forEach(thumb => {
    thumb.addEventListener('click', () => {
      document.querySelectorAll('.listing-img-thumb').forEach(t => t.classList.remove('active'));
      thumb.classList.add('active');
      main.style.opacity = '0';
      main.style.transform = 'scale(0.95)';
      setTimeout(() => {
        main.src = thumb.dataset.src || thumb.src;
        main.style.opacity = '1';
        main.style.transform = 'scale(1)';
      }, 150);
    });
  });
  // transition for main image
  if (main) {
    main.style.transition = 'opacity 0.15s ease, transform 0.15s ease';
  }
}

// ===== AUTO-DISMISS ALERTS =====
function initAlerts() {
  setTimeout(() => {
    document.querySelectorAll('.alert').forEach(alert => {
      alert.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
      alert.style.opacity = '0';
      alert.style.transform = 'translateY(-10px)';
      setTimeout(() => alert.remove(), 500);
    });
  }, 4000);
}

// ===== CHAT SCROLL =====
function initChat() {
  const chat = document.querySelector('.chat-container');
  if (chat) chat.scrollTop = chat.scrollHeight;
}

// ===== STAR RATING =====
function initStarRating() {
  const container = document.querySelector('.star-rating');
  if (!container) return;
  const parent = container.closest('.rating-widget') || container.parentElement;
  if (!parent) return;
  const inputs = parent.querySelectorAll('input[type="radio"]');
  const labels = parent.querySelectorAll('label');
  if (inputs.length && labels.length) {
    parent.classList.add('star-rating-input');
  }
}

// ===== NAVBAR ACTIVE =====
function initNavActive() {
  const path = window.location.pathname;
  document.querySelectorAll('.nav-link').forEach(link => {
    if (link.getAttribute('href') === path) link.classList.add('active');
  });
}

// ===== ANIMATED COUNTER =====
function animateCounter(el) {
  const target = parseInt(el.dataset.target || el.textContent);
  if (isNaN(target)) return;
  const duration = 1500;
  const step = target / (duration / 16);
  let current = 0;
  const timer = setInterval(() => {
    current = Math.min(current + step, target);
    el.textContent = Math.floor(current).toLocaleString('fr-FR');
    if (current >= target) clearInterval(timer);
  }, 16);
}

function initCounters() {
  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        animateCounter(entry.target);
        observer.unobserve(entry.target);
      }
    });
  });
  document.querySelectorAll('.counter-anim').forEach(el => observer.observe(el));
}

// ===== FLOATING SHAPES PARALLAX =====
function initParallax() {
  const shapes = document.querySelectorAll('.floating-shape');
  if (!shapes.length) return;
  window.addEventListener('mousemove', e => {
    const xRatio = (e.clientX / window.innerWidth - 0.5) * 20;
    const yRatio = (e.clientY / window.innerHeight - 0.5) * 20;
    shapes.forEach((s, i) => {
      const factor = (i + 1) * 0.3;
      s.style.transform = `translate(${xRatio * factor}px, ${yRatio * factor}px)`;
    });
  });
}

// ===== INIT ALL =====
document.addEventListener('DOMContentLoaded', () => {
  initTheme();
  initCardTilt();
  initScrollTop();
  initGallery();
  initAlerts();
  initChat();
  initStarRating();
  initNavActive();
  initCounters();
  initParallax();
});
