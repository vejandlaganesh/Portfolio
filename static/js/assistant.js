/* assistant.js — the "Ask Ganesh AI" widget. Talks to /ai/chat/ and /ai/chat/reset/. */
(function () {
    'use strict';

    var fab = document.getElementById('assistant-fab');
    var panel = document.getElementById('assistant-panel');
    var body = document.getElementById('assistant-body');
    var input = document.getElementById('assistant-input');
    var send = document.getElementById('assistant-send');
    if (!fab || !panel) return;

    var csrf = function () {
        var el = document.querySelector('[name=csrfmiddlewaretoken]');
        return el ? el.value : '';
    };

    function openPanel() {
        panel.classList.add('is-open');
        fab.hidden = true;
        input.focus();
    }
    function closePanel() {
        panel.classList.remove('is-open');
        fab.hidden = false;
        fab.focus();
    }
    window.openAssistant = openPanel;

    function render(role, text) {
        var div = document.createElement('div');
        div.className = 'msg msg--' + role;
        if (role === 'bot' && window.marked && window.DOMPurify) {
            div.innerHTML = window.DOMPurify.sanitize(window.marked.parse(text), { USE_PROFILES: { html: true } });
            div.querySelectorAll('a').forEach(function (a) { a.target = '_blank'; a.rel = 'noopener noreferrer'; });
        } else {
            div.textContent = text;
        }
        body.appendChild(div);
        body.scrollTop = body.scrollHeight;
        return div;
    }

    function ask(message) {
        if (!message) return;
        input.value = '';
        render('user', message);
        var pending = document.createElement('div');
        pending.className = 'msg msg--bot';
        pending.innerHTML = '<span class="typing" aria-label="Thinking"><i></i><i></i><i></i></span>';
        body.appendChild(pending);
        body.scrollTop = body.scrollHeight;
        input.disabled = send.disabled = true;

        fetch('/ai/chat/', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrf() },
            body: JSON.stringify({ message: message })
        }).then(function (res) {
            return res.json().catch(function () { return { success: false }; }).then(function (data) {
                pending.remove();
                if (res.ok && data.success) render('bot', data.response);
                else render('system', data.error || 'Something went wrong. Please try again.');
            });
        }).catch(function () {
            pending.remove();
            render('system', 'Connection problem. Please try again.');
        }).finally(function () {
            input.disabled = send.disabled = false;
            input.focus();
        });
    }

    function reset() {
        body.querySelectorAll('.msg').forEach(function (m) { if (!m.classList.contains('msg--intro')) m.remove(); });
        render('system', 'Chat cleared. What would you like to know?');
        fetch('/ai/chat/reset/', { method: 'POST', headers: { 'X-CSRFToken': csrf() } }).catch(function () {});
    }

    fab.addEventListener('click', openPanel);
    panel.querySelector('[data-assistant-close]').addEventListener('click', closePanel);
    panel.querySelector('[data-assistant-clear]').addEventListener('click', reset);
    send.addEventListener('click', function () { ask(input.value.trim()); });
    input.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); ask(input.value.trim()); }
    });
    panel.querySelectorAll('[data-suggest]').forEach(function (b) {
        b.addEventListener('click', function () { ask(b.getAttribute('data-suggest')); });
    });
    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape' && panel.classList.contains('is-open')) closePanel();
    });
})();
