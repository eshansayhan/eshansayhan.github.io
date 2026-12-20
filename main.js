document.addEventListener('DOMContentLoaded', () => {
    // 1. Service Worker Registration (PWA)
    if ('serviceWorker' in navigator) {
        window.addEventListener('load', () => {
            navigator.serviceWorker.register('sw.js').then(registration => {
                console.log('SW registered');
            }).catch(registrationError => {
                console.log('SW registration failed');
            });
        });
    }

    // 2. Theme Toggle (Dark/Light Mode)
    const themeToggleBtn = document.getElementById('theme-toggle-btn');
    const themeIcon = document.getElementById('theme-icon');
    const currentTheme = localStorage.getItem('theme') || 'dark';

    if (currentTheme === 'light') {
        document.body.classList.add('light-mode');
        if (themeIcon) themeIcon.classList.replace('fa-moon', 'fa-sun');
    }

    if (themeToggleBtn) {
        themeToggleBtn.addEventListener('click', () => {
            document.body.classList.toggle('light-mode');
            let theme = 'dark';
            if (document.body.classList.contains('light-mode')) {
                theme = 'light';
                if(themeIcon) themeIcon.classList.replace('fa-moon', 'fa-sun');
            } else {
                if(themeIcon) themeIcon.classList.replace('fa-sun', 'fa-moon');
            }
            localStorage.setItem('theme', theme);
        });
    }

    // 3. Scroll Reveal Animations
    const revealElements = document.querySelectorAll('.reveal');
    const revealObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('active');
                observer.unobserve(entry.target);
            }
        });
    }, { threshold: 0.1, rootMargin: "0px 0px -50px 0px" });
    revealElements.forEach(el => revealObserver.observe(el));

    // 4. Scroll-to-Top Button
    const scrollTopBtn = document.createElement('button');
    scrollTopBtn.id = 'scrollTopBtn';
    scrollTopBtn.innerHTML = '<i class="fa-solid fa-arrow-up"></i>';
    scrollTopBtn.title = 'Yukarı Çık / Go Top';
    document.body.appendChild(scrollTopBtn);

    window.addEventListener('scroll', () => {
        if (window.pageYOffset > 300) {
            scrollTopBtn.classList.add('show');
        } else {
            scrollTopBtn.classList.remove('show');
        }
    });

    scrollTopBtn.addEventListener('click', () => {
        window.scrollTo({ top: 0, behavior: 'smooth' });
    });

    // 5. Cookie Consent Banner
    const cookieConsent = localStorage.getItem('cookieConsent');
    if (!cookieConsent) {
        const banner = document.createElement('div');
        banner.className = 'cookie-banner';
        banner.innerHTML = `
            <p>Deneyiminizi geliştirmek için çerezleri (cookies) kullanıyoruz. / We use cookies to improve your experience.</p>
            <button id="acceptCookies">Kabul Et / Accept</button>
        `;
        document.body.appendChild(banner);

        document.getElementById('acceptCookies').addEventListener('click', () => {
            localStorage.setItem('cookieConsent', 'true');
            banner.classList.add('hide');
        });
    }

    // 6. Lightbox for Gallery
    const galleryImages = document.querySelectorAll('.gallery-grid img');
    const lightboxModal = document.getElementById('lightbox-modal');
    if (lightboxModal && galleryImages.length > 0) {
        const lightboxImg = document.getElementById('lightbox-img');
        const lightboxClose = document.getElementById('lightbox-close');

        galleryImages.forEach(img => {
            img.style.cursor = 'zoom-in';
            img.addEventListener('click', () => {
                lightboxModal.classList.add('active');
                lightboxImg.src = img.src;
                lightboxImg.alt = img.alt;
            });
        });

        if (lightboxClose) {
            lightboxClose.addEventListener('click', () => {
                lightboxModal.classList.remove('active');
            });
        }

        lightboxModal.addEventListener('click', (e) => {
            if (e.target === lightboxModal) {
                lightboxModal.classList.remove('active');
            }
        });
    }

    // 7. Custom Search System (with live search-index.json dropdown)
    const searchInputs = document.querySelectorAll('#site-search, .site-search');
    let searchIndexData = [];
    fetch('search-index.json')
        .then(r => (r.ok ? r.json() : []))
        .then(data => { if (Array.isArray(data)) searchIndexData = data; })
        .catch(() => {});

    searchInputs.forEach(input => {
        const container = input.closest('.search-container');
        let dropdown = null;
        if (container) {
            dropdown = document.createElement('div');
            dropdown.className = 'search-suggestions';
            dropdown.hidden = true;
            container.appendChild(dropdown);

            input.addEventListener('input', () => {
                const q = input.value.trim().toLowerCase();
                if (!q || !searchIndexData.length) {
                    dropdown.hidden = true;
                    return;
                }
                const matches = searchIndexData
                    .filter(item => `${item.title} ${item.keywords}`.toLowerCase().includes(q))
                    .slice(0, 6);
                if (!matches.length) {
                    dropdown.hidden = true;
                    return;
                }
                dropdown.innerHTML = matches
                    .map(m => `<a href="${m.url}">${m.title}</a>`)
                    .join('');
                dropdown.hidden = false;
            });

            document.addEventListener('click', (e) => {
                if (!container.contains(e.target)) dropdown.hidden = true;
            });
        }

        input.addEventListener('keydown', (e) => {
            if (e.key === 'Enter') {
                const query = e.target.value.trim().toLowerCase();
                if (query.includes('müzik') || query.includes('music') || query.includes('spotify') || query.includes('şarkı')) {
                    window.location.href = 'music.html';
                } else if (query.includes('iletişim') || query.includes('contact')) {
                    window.location.href = 'iletisim.html';
                } else if (query.includes('hakkında') || query.includes('hakkımda') || query.includes('about') || query.includes('biyografi') || query.includes('bio')) {
                    window.location.href = 'about.html';
                } else if (query.includes('galeri') || query.includes('gallery') || query.includes('foto')) {
                    window.location.href = 'galeri.html';
                } else if (query.includes('blog') || query.includes('yazı')) {
                    window.location.href = 'blog.html';
                } else if (query.includes('video') || query.includes('tiktok')) {
                    window.location.href = 'videolar.html';
                } else if (query.includes('instagram')) {
                    window.location.href = 'instagram.html';
                } else if (query.includes('imdb') || query.includes('film')) {
                    window.location.href = 'imdb.html';
                } else if (query.includes('link') || query.includes('bağlantı')) {
                    window.location.href = 'links.html';
                } else if (query.includes('destek') || query.includes('support')) {
                    window.location.href = 'destek.html';
                } else if (query.includes('oyun') || query.includes('arrow')) {
                    window.location.href = 'ArrowEscape/index.html';
                } else {
                    alert('Sonuç bulunamadı. Müzik, Galeri, Videolar, Blog, İletişim, Bağlantılar veya Oyun gibi kelimeler deneyin.');
                }
            }
        });
    });

    // 8. Page Transitions
    const overlay = document.createElement('div');
    overlay.className = 'page-transition-overlay';
    document.body.appendChild(overlay);
    
    // Slight delay to ensure paint
    setTimeout(() => {
        overlay.classList.add('loaded');
    }, 50);

    const links = document.querySelectorAll('a[href]:not([target="_blank"]):not([href^="#"]):not([href^="mailto"]):not([href^="javascript"])');
    links.forEach(link => {
        link.addEventListener('click', e => {
            if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;
            if (link.hostname === window.location.hostname) {
                e.preventDefault();
                const targetUrl = link.href;
                overlay.classList.remove('loaded');
                setTimeout(() => {
                    window.location.href = targetUrl;
                }, 180);
            }
        });
    });

    // 9. Live .txt Content Connection (syncs browser view directly with txt/<page>.txt)
    const txtSource = document.body ? document.body.getAttribute('data-txt') : null;
    if (txtSource && /^https?:$/i.test(window.location.protocol)) {
        fetch(`${txtSource}?v=${Date.now()}`, { cache: 'no-store' })
            .then(res => (res.ok ? res.text() : ''))
            .then(raw => {
                if (!raw) return;
                const meta = {};
                const header = raw.includes('\n---') ? raw.split('\n---', 1)[0] : raw;
                header.split(/\r?\n/).forEach(line => {
                    const idx = line.indexOf(':');
                    if (idx > 0) {
                        meta[line.slice(0, idx).trim().toUpperCase()] = line.slice(idx + 1).trim();
                    }
                });
                if (meta.BASLIK) document.title = meta.BASLIK;
                if (meta.ACIKLAMA) {
                    const descEl = document.querySelector('meta[name="description"]');
                    if (descEl) descEl.setAttribute('content', meta.ACIKLAMA);
                }
                // Homepage structured fields from txt/index.txt
                if (txtSource === 'txt/index.txt') {
                    const nameEl = document.getElementById('profile-name-heading');
                    if (nameEl && meta.AD) {
                        const icon = nameEl.querySelector('i');
                        nameEl.textContent = meta.AD + ' ';
                        if (icon) nameEl.appendChild(icon);
                    }
                    const titleEl = document.querySelector('.profile-title');
                    if (titleEl && meta.UNVAN) titleEl.textContent = meta.UNVAN;
                    const bioEl = document.querySelector('.profile-bio');
                    if (bioEl && meta.BIO) bioEl.textContent = meta.BIO;
                    const statMap = { 'Takipçi': meta.TAKIPCI, 'Dinlenme': meta.DINLENME, 'Entity Rank': meta.RANK };
                    document.querySelectorAll('.stat-item').forEach(item => {
                        const lbl = item.querySelector('.stat-label');
                        const val = item.querySelector('.stat-value');
                        if (lbl && val && statMap[lbl.textContent.trim()]) {
                            val.textContent = statMap[lbl.textContent.trim()];
                        }
                    });
                    const pobiCard = document.querySelector('#karakter .showcase-card');
                    if (pobiCard) {
                        const ph = pobiCard.querySelector('h3');
                        const pp = pobiCard.querySelector('p');
                        if (ph && meta.POBI_BASLIK) ph.textContent = meta.POBI_BASLIK;
                        if (pp && meta.POBI_ACIKLAMA) pp.textContent = meta.POBI_ACIKLAMA;
                    }
                }
            })
            .catch(() => {});
    }

    // 10. Developer Easter Egg
    console.log("%c ESHAN SAYHAN ", "font-size: 40px; font-weight: bold; color: #20D5EC; text-shadow: 2px 2px 0 #000, 4px 4px 0 #ff0055;");
    console.log("%c Welcome to the source code. Are you a developer? Let's talk: hi@eshansayhan.com", "font-size: 16px; color: #fff;");
});
