// ============================
// 面试题库 - 交互脚本（Brutalist Pixel）
// ============================

(function () {
    'use strict';

    var CATEGORY_LABEL = { python: 'Python', crawler: '爬虫', fastapi: 'FastAPI', mysql: 'MySQL' };
    var CATEGORY_CLASS = { python: 'tag-python', crawler: 'tag-crawler', fastapi: 'tag-fastapi', mysql: 'tag-mysql' };

    var allQuestions = [];
    var currentCategory = 'all';
    var currentSearch = '';

    var listEl, emptyEl, countEl, searchEl, tabsEl, themeToggle, fixedCategory;

    // ---------- 主题 ----------
    function applyTheme(theme) {
        if (theme === 'light') {
            document.documentElement.setAttribute('data-theme', 'light');
            if (themeToggle) themeToggle.textContent = 'DARK';
        } else {
            document.documentElement.removeAttribute('data-theme');
            if (themeToggle) themeToggle.textContent = 'LIGHT';
        }
    }

    function initTheme() {
        themeToggle = document.getElementById('theme-toggle');
        var saved = localStorage.getItem('theme') || 'dark';
        applyTheme(saved);
        if (!themeToggle) return;
        themeToggle.addEventListener('click', function () {
            var next = document.documentElement.getAttribute('data-theme') === 'light' ? 'dark' : 'light';
            localStorage.setItem('theme', next);
            applyTheme(next);
        });
    }

    // ---------- 工具 ----------
    function escapeHtml(s) {
        return String(s)
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;');
    }

    function normalizeText(s) {
        return (s || '').toLowerCase();
    }

    // ---------- 渲染 ----------
    function renderQuestions() {
        if (!listEl) return;

        var keyword = normalizeText(currentSearch);

        var filtered = allQuestions.filter(function (q) {
            var matchCat = currentCategory === 'all' || q.category === currentCategory;
            if (!matchCat) return false;
            if (!keyword) return true;
            var haystack = normalizeText(
                (q.title || '') + ' ' + (q.answer || '') + ' ' + (q.source || '') + ' ' + (q.tags || []).join(' ')
            );
            return haystack.indexOf(keyword) !== -1;
        });

        // 结果计数
        if (countEl) {
            countEl.textContent = 'FOUND ' + filtered.length + ' / ' + allQuestions.length + ' QUESTIONS';
        }

        // 空状态
        if (emptyEl) emptyEl.style.display = filtered.length === 0 ? 'block' : 'none';

        // 清空
        listEl.innerHTML = '';

        filtered.forEach(function (q, index) {
            var a = document.createElement('a');
            a.className = 'question-card';
            a.href = 'detail.html?id=' + encodeURIComponent(q.id);
            a.addEventListener('click', function () {
                try {
                    sessionStorage.setItem('currentQuestion', JSON.stringify(q));
                } catch (e) { /* ignore */ }
            });

            var idx = String(index + 1).padStart(3, '0');
            var catLabel = CATEGORY_LABEL[q.category] || q.category;
            var catClass = CATEGORY_CLASS[q.category] || 'tag-python';

            a.innerHTML =
                '<span class="q-index">' + idx + '</span>' +
                '<span class="q-main">' +
                    '<span class="q-title">' + escapeHtml(q.title) + '</span>' +
                    '<span class="q-meta">' +
                        '<span class="tag ' + catClass + '">' + escapeHtml(catLabel) + '</span>' +
                        '<span class="q-source">' + escapeHtml(q.source || '未知来源') + '</span>' +
                    '</span>' +
                '</span>' +
                '<span class="q-arrow">→</span>';

            listEl.appendChild(a);
        });
    }

    // ---------- 统计数字 ----------
    function updateStats() {
        var counts = { total: allQuestions.length, python: 0, crawler: 0, fastapi: 0, mysql: 0 };
        allQuestions.forEach(function (q) {
            if (counts[q.category] !== undefined) counts[q.category] += 1;
        });

        document.querySelectorAll('[data-stat]').forEach(function (el) {
            var key = el.getAttribute('data-stat');
            if (counts[key] !== undefined) el.textContent = counts[key];
        });
    }

    // ---------- 事件 ----------
    function bindToolbar() {
        tabsEl = document.getElementById('filter-tabs');
        searchEl = document.getElementById('search-input');

        if (tabsEl) {
            tabsEl.querySelectorAll('.tab').forEach(function (tab) {
                tab.addEventListener('click', function () {
                    tabsEl.querySelectorAll('.tab').forEach(function (t) { t.classList.remove('active'); });
                    tab.classList.add('active');
                    currentCategory = tab.getAttribute('data-category') || 'all';
                    renderQuestions();
                });
            });
        }

        if (searchEl) {
            searchEl.addEventListener('input', function (e) {
                currentSearch = e.target.value.trim();
                renderQuestions();
            });
        }
    }

    // ---------- 数据加载 ----------
    function loadQuestions() {
        return fetch('data/questions.json')
            .then(function (r) {
                if (!r.ok) throw new Error('HTTP ' + r.status);
                return r.json();
            })
            .then(function (data) {
                allQuestions = Array.isArray(data) ? data : [];
            })
            .catch(function (err) {
                console.warn('题目数据加载失败：', err);
                allQuestions = [];
            })
            .then(function () {
                updateStats();
                renderQuestions();
            });
    }

    // ---------- 初始化 ----------
    document.addEventListener('DOMContentLoaded', function () {
        initTheme();

        listEl = document.getElementById('question-list');
        emptyEl = document.getElementById('empty-state');
        countEl = document.getElementById('result-count');

        // 分类页：固定初始分类
        fixedCategory = document.body ? document.body.getAttribute('data-fixed-category') : null;
        if (fixedCategory) currentCategory = fixedCategory;

        if (listEl) {
            bindToolbar();
            loadQuestions();
        } else {
            // 无列表页（如详情页）也要更新统计
            loadQuestions();
        }
    });
})();
