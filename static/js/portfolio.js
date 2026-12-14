/* portfolio.js — behaviour for the public site. Everything degrades without JS. */
(function () {
    'use strict';

    var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var finePointer = window.matchMedia('(hover: hover) and (pointer: fine)').matches;

    document.addEventListener('DOMContentLoaded', function () {
        initNav();
        initScroll();
        initReveal();
        initCounters();
        initFilters();
        initLibrary();
    });

    /* Navigation: scrolled state and mobile menu */
    function initNav() {
        var header = document.querySelector('.nav');
        var toggle = document.querySelector('.nav-toggle');
        var links = document.getElementById('navLinks');
        if (!header) return;

        if (toggle && links) {
            var setOpen = function (open) {
                links.classList.toggle('is-open', open);
                toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
                toggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
            };
            toggle.addEventListener('click', function () { setOpen(!links.classList.contains('is-open')); });
            links.querySelectorAll('a').forEach(function (a) { a.addEventListener('click', function () { setOpen(false); }); });
            document.addEventListener('keydown', function (e) { if (e.key === 'Escape') setOpen(false); });
        }

        // Highlight the section in view on the homepage
        var sections = document.querySelectorAll('main section[id]');
        if (sections.length && 'IntersectionObserver' in window && links) {
            var io = new IntersectionObserver(function (entries) {
                entries.forEach(function (en) {
                    if (!en.isIntersecting) return;
                    links.querySelectorAll('a[href^="#"]').forEach(function (a) {
                        a.setAttribute('aria-current', a.getAttribute('href') === '#' + en.target.id ? 'true' : 'false');
                    });
                });
            }, { rootMargin: '-45% 0px -50% 0px' });
            sections.forEach(function (s) { io.observe(s); });
        }
    }

    /* Scroll progress, nav background, timeline draw-in. Throttled to one frame. */
    function initScroll() {
        var bar = document.getElementById('scroll-progress');
        var header = document.querySelector('.nav');
        var intro = document.querySelector('.intro-screen');
        var timelines = document.querySelectorAll('.timeline');
        var ticking = false;

        function update() {
            ticking = false;
            var y = window.pageYOffset || document.documentElement.scrollTop || 0;
            var max = (document.documentElement.scrollHeight - window.innerHeight) || 1;
            if (bar) bar.style.width = Math.min(100, (y / max) * 100) + '%';
            if (header) {
                header.classList.toggle('is-scrolled', y > 24);
                if (intro) header.classList.toggle('is-visible', y > window.innerHeight * 0.85);
            }

            timelines.forEach(function (tl) {
                var r = tl.getBoundingClientRect();
                var vh = window.innerHeight;
                var p = (vh * 0.7 - r.top) / (r.height || 1);
                tl.style.setProperty('--p', Math.max(0, Math.min(1, p)).toFixed(3));
            });
        }
        function request() {
            if (!ticking) { ticking = true; window.requestAnimationFrame(update); }
        }
        window.addEventListener('scroll', request, { passive: true });
        window.addEventListener('resize', request);
        update();
    }

    /* Reveal-on-scroll for .reveal, .reveal-book, .skill-card, .shelf-wrap, .tl-item */
    function initReveal() {
        var selector = '.reveal, .reveal-book, .skill-card, .shelf-wrap, .tl-item';
        var targets = document.querySelectorAll(selector);
        if (!targets.length) return;
        if (reduceMotion || !('IntersectionObserver' in window)) {
            targets.forEach(function (el) { el.classList.add('is-in'); });
            return;
        }
        var io = new IntersectionObserver(function (entries) {
            entries.forEach(function (en) {
                if (en.isIntersecting) {
                    en.target.classList.add('is-in');
                    io.unobserve(en.target);
                }
            });
        }, { rootMargin: '0px 0px -12% 0px', threshold: 0.12 });
        targets.forEach(function (el) { io.observe(el); });
    }

    /* Count-up for numeric achievement highlights, e.g. "150+" or "9.10" */
    function initCounters() {
        var nodes = document.querySelectorAll('[data-count]');
        if (!nodes.length) return;
        var run = function (el) {
            var m = /^(\d+(?:\.\d+)?)(.*)$/.exec(el.getAttribute('data-count') || '');
            if (!m || reduceMotion) return;
            var end = parseFloat(m[1]), suffix = m[2], decimals = (m[1].split('.')[1] || '').length;
            var start = null, dur = 1400;
            var step = function (ts) {
                if (start === null) start = ts;
                var t = Math.min(1, (ts - start) / dur);
                var eased = 1 - Math.pow(1 - t, 3);
                el.textContent = (end * eased).toFixed(decimals) + suffix;
                if (t < 1) window.requestAnimationFrame(step);
            };
            el.textContent = (0).toFixed(decimals) + suffix;
            window.requestAnimationFrame(step);
        };
        if (!('IntersectionObserver' in window)) return;
        var io = new IntersectionObserver(function (entries) {
            entries.forEach(function (en) {
                if (en.isIntersecting) { run(en.target); io.unobserve(en.target); }
            });
        }, { threshold: 0.6 });
        nodes.forEach(function (n) { io.observe(n); });
    }

    /* Certification filters */
    function initFilters() {
        document.querySelectorAll('[data-filter-group]').forEach(function (group) {
            var buttons = group.querySelectorAll('[data-filter]');
            var scope = document.querySelector(group.getAttribute('data-filter-group'));
            if (!scope) return;
            var items = scope.querySelectorAll('[data-category]');
            buttons.forEach(function (btn) {
                btn.addEventListener('click', function () {
                    var f = btn.getAttribute('data-filter');
                    buttons.forEach(function (b) { b.setAttribute('aria-pressed', b === btn ? 'true' : 'false'); });
                    items.forEach(function (it) {
                        it.hidden = !(f === 'all' || it.getAttribute('data-category') === f);
                    });
                });
            });
        });
    }

    /* ======================================================================
       Interactive Project Bookshelf & Open Book Library
       ====================================================================== */
    function initLibrary() {
        var root = document.querySelector('[data-library]');
        if (!root) return;

        var books = Array.prototype.slice.call(root.querySelectorAll('[data-lib-select]'));
        var spreads = Array.prototype.slice.call(root.querySelectorAll('[data-lib-spread]'));
        var dots = Array.prototype.slice.call(root.querySelectorAll('[data-lib-dot]'));
        var prevBtn = root.querySelector('[data-lib-prev]');
        var nextBtn = root.querySelector('[data-lib-next]');
        var statusEl = root.querySelector('[data-lib-status]');
        var turnLeaf = root.querySelector('[data-lib-turn]');
        var stage = root.querySelector('[data-lib-stage]');
        var total = spreads.length;
        if (!total) return;

        var noun = root.getAttribute('data-lib-noun') || 'Project';
        var current = 0;
        var turnTimer = null;
        var enterTimer = null;

        function pad2(n) { return n < 10 ? '0' + n : String(n); }

        // Graceful fallback if any project screenshot fails to load
        root.querySelectorAll('[data-lib-img]').forEach(function (img) {
            img.addEventListener('error', function () {
                img.hidden = true;
                var fb = img.parentElement && img.parentElement.querySelector('.lib-preview-fallback');
                if (fb) fb.hidden = false;
            });
        });

        function triggerTurn(dir) {
            if (!turnLeaf || reduceMotion) return;
            clearTimeout(turnTimer);
            turnLeaf.classList.remove('is-turning-next', 'is-turning-prev');
            void turnLeaf.offsetWidth;
            turnLeaf.classList.add(dir >= 0 ? 'is-turning-next' : 'is-turning-prev');
            turnTimer = setTimeout(function () {
                turnLeaf.classList.remove('is-turning-next', 'is-turning-prev');
            }, 560);
        }

        function selectProject(index, instant) {
            index = Math.max(0, Math.min(total - 1, index));
            if (index === current && !instant) return;

            if (!instant) root.classList.add('has-interacted');
            var dir = index >= current ? 1 : -1;
            if (!instant) triggerTurn(dir);
            clearTimeout(enterTimer);

            spreads.forEach(function (sp, i) {
                var active = i === index;
                sp.hidden = !active;
                sp.classList.toggle('is-active', active);
                sp.classList.remove('is-entering');
                if (active) {
                    var img = sp.querySelector('[data-lib-img]');
                    if (img && img.loading === 'lazy') img.loading = 'eager';
                    if (!instant && !reduceMotion) {
                        void sp.offsetWidth;
                        sp.classList.add('is-entering');
                        enterTimer = setTimeout(function () { sp.classList.remove('is-entering'); }, 450);
                    }
                }
            });

            books.forEach(function (btn) {
                var idx = parseInt(btn.getAttribute('data-lib-select'), 10);
                var active = idx === index;
                btn.classList.toggle('is-active', active);
                btn.setAttribute('aria-pressed', active ? 'true' : 'false');
                if (active && !instant && btn.scrollIntoView) {
                    btn.scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth', block: 'nearest', inline: 'center' });
                }
            });

            dots.forEach(function (dot, i) {
                var active = i === index;
                dot.classList.toggle('is-active', active);
                dot.setAttribute('aria-current', active ? 'true' : 'false');
            });

            if (prevBtn) prevBtn.disabled = index === 0;
            if (nextBtn) nextBtn.disabled = index === total - 1;
            if (statusEl) {
                var title = spreads[index].getAttribute('data-project-title') || '';
                statusEl.textContent = noun + ' ' + pad2(index + 1) + ' of ' + pad2(total) + (title ? ' \u2014 ' + title : '');
            }

            current = index;
        }

        root.addEventListener('keydown', function (e) {
            if (e.target && /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName)) return;
            if (e.key === 'ArrowRight') { e.preventDefault(); selectProject(current + 1, false); }
            else if (e.key === 'ArrowLeft') { e.preventDefault(); selectProject(current - 1, false); }
            else if (e.key === 'Home') { e.preventDefault(); selectProject(0, false); }
            else if (e.key === 'End') { e.preventDefault(); selectProject(total - 1, false); }
        });

        books.forEach(function (btn) {
            btn.addEventListener('click', function () {
                var idx = parseInt(btn.getAttribute('data-lib-select'), 10);
                if (!isNaN(idx)) selectProject(idx, false);
            });
        });

        dots.forEach(function (dot) {
            dot.addEventListener('click', function () {
                var idx = parseInt(dot.getAttribute('data-lib-dot'), 10);
                if (!isNaN(idx)) selectProject(idx, false);
            });
        });

        if (prevBtn) prevBtn.addEventListener('click', function () { selectProject(current - 1, false); });
        if (nextBtn) nextBtn.addEventListener('click', function () { selectProject(current + 1, false); });

        if (stage) {
            var x0 = null;
            stage.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
            stage.addEventListener('touchend', function (e) {
                if (x0 === null) return;
                var dx = e.changedTouches[0].clientX - x0;
                x0 = null;
                if (Math.abs(dx) > 50) selectProject(current + (dx < 0 ? 1 : -1), false);
            }, { passive: true });
        }

        selectProject(0, true);
    }
})();
