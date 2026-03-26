// ===== FOOD SHOP - MAIN JAVASCRIPT =====

document.addEventListener('DOMContentLoaded', () => {

  // ===== NAVBAR SCROLL EFFECT =====
  const navbar = document.getElementById('navbar');
  window.addEventListener('scroll', () => {
    if (window.scrollY > 20) {
      navbar.classList.add('scrolled');
    } else {
      navbar.classList.remove('scrolled');
    }
  });

  // ===== INTERSECTION OBSERVER - REVEAL ON SCROLL =====
  const revealElements = document.querySelectorAll('.reveal');
  const revealObserver = new IntersectionObserver((entries) => {
    entries.forEach((entry, i) => {
      if (entry.isIntersecting) {
        setTimeout(() => {
          entry.target.classList.add('in-view');
        }, entry.target.dataset.delay || 0);
        revealObserver.unobserve(entry.target);
      }
    });
  }, { threshold: 0.12, rootMargin: '0px 0px -50px 0px' });

  revealElements.forEach((el, i) => {
    if (!el.dataset.delay) el.dataset.delay = i * 60;
    revealObserver.observe(el);
  });

  // ===== SMOOTH COUNTER ANIMATION =====
  const counters = document.querySelectorAll('.counter');
  const counterObserver = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const el = entry.target;
        const target = parseFloat(el.dataset.target);
        const suffix = el.dataset.suffix || '';
        const prefix = el.dataset.prefix || '';
        const isDecimal = String(target).includes('.');
        const duration = 1800;
        const start = Date.now();
        const update = () => {
          const progress = Math.min((Date.now() - start) / duration, 1);
          const eased = 1 - Math.pow(1 - progress, 3);
          const value = eased * target;
          el.textContent = prefix + (isDecimal ? value.toFixed(1) : Math.floor(value).toLocaleString()) + suffix;
          if (progress < 1) requestAnimationFrame(update);
        };
        requestAnimationFrame(update);
        counterObserver.unobserve(el);
      }
    });
  }, { threshold: 0.5 });

  counters.forEach(el => counterObserver.observe(el));

  // ===== ADD TO CART BUTTON ANIMATION =====
  document.querySelectorAll('.btn-add').forEach(btn => {
    btn.addEventListener('click', function (e) {
      e.preventDefault();
      const original = this.innerHTML;
      this.innerHTML = '✓';
      this.style.background = 'linear-gradient(135deg, #4ade80, #22c55e)';
      this.style.boxShadow = '0 4px 15px rgba(74, 222, 128, 0.4)';
      setTimeout(() => {
        this.innerHTML = original;
        this.style.background = '';
        this.style.boxShadow = '';
      }, 1500);

      // Ripple effect
      const ripple = document.createElement('span');
      const rect = this.getBoundingClientRect();
      ripple.style.cssText = `
        position: fixed;
        border-radius: 50%;
        background: rgba(255,107,53,0.25);
        width: 10px; height: 10px;
        left: ${rect.left + rect.width / 2}px;
        top: ${rect.top + rect.height / 2}px;
        transform: translate(-50%,-50%) scale(0);
        animation: ripple 0.6s ease forwards;
        pointer-events: none;
        z-index: 9999;
      `;
      document.body.appendChild(ripple);
      setTimeout(() => ripple.remove(), 700);
    });
  });

  // Add ripple keyframe
  if (!document.getElementById('ripple-style')) {
    const style = document.createElement('style');
    style.id = 'ripple-style';
    style.textContent = `@keyframes ripple { to { transform: translate(-50%,-50%) scale(30); opacity: 0; } }`;
    document.head.appendChild(style);
  }

  // ===== CTA BUTTON GLOW PULSE =====
  const ctaBtn = document.querySelector('.btn-cta');
  if (ctaBtn) {
    let glowIntensity = 0;
    let increasing = true;
    const animateGlow = () => {
      if (increasing) { glowIntensity += 0.5; if (glowIntensity >= 100) increasing = false; }
      else { glowIntensity -= 0.5; if (glowIntensity <= 0) increasing = true; }
      const intensity = glowIntensity / 100;
      const base = 0.4 + intensity * 0.2;
      // Only animate when not hovered
      if (!ctaBtn.matches(':hover')) {
        ctaBtn.style.boxShadow = `0 4px 30px rgba(255, 107, 53, ${base}), 0 0 60px rgba(255, 107, 53, ${intensity * 0.2})`;
      }
      requestAnimationFrame(animateGlow);
    };
    requestAnimationFrame(animateGlow);
  }

  // ===== MOBILE NAV TOGGLE =====
  const hamburger = document.querySelector('.hamburger');
  const navMenu = document.querySelector('.nav-menu');
  if (hamburger && navMenu) {
    hamburger.addEventListener('click', () => {
      navMenu.style.display = navMenu.style.display === 'flex' ? 'none' : 'flex';
      navMenu.style.flexDirection = 'column';
      navMenu.style.position = 'absolute';
      navMenu.style.top = '80px';
      navMenu.style.left = '0';
      navMenu.style.right = '0';
      navMenu.style.background = 'rgba(10,10,15,0.97)';
      navMenu.style.backdropFilter = 'blur(20px)';
      navMenu.style.padding = '1.5rem';
      navMenu.style.borderBottom = '1px solid rgba(255,255,255,0.08)';
      navMenu.style.gap = '0.5rem';
    });
  }

  // ===== SMOOTH SCROLL FOR ANCHOR LINKS =====
  document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
      const target = document.querySelector(this.getAttribute('href'));
      if (target) {
        e.preventDefault();
        target.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    });
  });

  // ===== PARALLAX FOR HERO ORBS =====
  const orbs = document.querySelectorAll('.orb');
  window.addEventListener('mousemove', (e) => {
    const { clientX, clientY } = e;
    const { innerWidth, innerHeight } = window;
    const x = (clientX / innerWidth - 0.5) * 2;
    const y = (clientY / innerHeight - 0.5) * 2;
    orbs.forEach((orb, i) => {
      const factor = (i + 1) * 8;
      orb.style.transform = `translate(${x * factor}px, ${y * factor}px)`;
    });
  });

});
