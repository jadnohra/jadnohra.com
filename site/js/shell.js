// shell.js — injects tabs, breadcrumb, and statusbar into every page
// Usage: set data-page="pagename" on <body>, include this script

(function () {
  var tabs = [
    { name: 'index', href: '/' },
    { name: 'tech', href: '/tech/' },
    { name: 'writing', href: '/writing/' },
    { name: 'singularity', href: '/singularity/' },
    { name: 'math-quotes', href: '/quotes/' },
    { name: 'learn-rust', href: '/learn-rust/' },
    { name: 'music', href: '/music/' },
    { name: 'turbomark', href: '/turbomark/' },
    { name: 'cv', href: '/cv/' }
  ];

  var page = document.body.getAttribute('data-page') || '';
  var path = window.location.pathname;

  // Determine which tab is active
  function isActive(tab) {
    if (tab.name === page) return true;
    if (tab.name === 'index' && (path === '/' || path === '/index.html')) return true;
    if (tab.name === 'writing' && path.indexOf('/writing') === 0) return true;
    return false;
  }

  // Build tabs
  var tabsHtml = '<div class="tabs">';
  for (var i = 0; i < tabs.length; i++) {
    var t = tabs[i];
    var cls = isActive(t) ? ' active' : '';
    tabsHtml += '<a class="tab' + cls + '" href="' + t.href + '">' + t.name + '</a>';
  }
  tabsHtml += '</div>';

  // Build breadcrumb from URL path
  var parts = path.replace(/\/index\.html$/, '/').replace(/\.html$/, '').split('/').filter(Boolean);
  var crumbHtml = '<div class="breadcrumb">jadnohra.com';
  for (var j = 0; j < parts.length; j++) {
    crumbHtml += '<span class="sep">/</span>' + parts[j];
  }
  crumbHtml += '</div>';

  // Build statusbar
  var statusPath = parts.length > 0 ? parts.join(' / ') : 'index';
  var statusHtml = '<div class="statusbar"><span>jadnohra.com / ' + statusPath + '</span><span>UTF-8</span></div>';

  // Inject favicon links into <head>
  if (!document.querySelector('link[rel="icon"]')) {
    var head = document.head;
    head.insertAdjacentHTML('beforeend',
      '<link rel="icon" type="image/x-icon" href="/favicon.ico">' +
      '<link rel="icon" type="image/png" sizes="32x32" href="/assets/img/favicons/favicon-32x32.png">' +
      '<link rel="icon" type="image/png" sizes="16x16" href="/assets/img/favicons/favicon-16x16.png">' +
      '<link rel="apple-touch-icon" sizes="180x180" href="/assets/img/favicons/apple-touch-icon.png">'
    );
  }

  // Inject at start of body (before content)
  var shell = document.createElement('div');
  shell.innerHTML = tabsHtml + crumbHtml;
  document.body.insertBefore(shell, document.body.firstChild);

  // Inject statusbar at end
  document.body.insertAdjacentHTML('beforeend', statusHtml);

  // TOC generator — activate with data-toc="true" on <body>
  if (document.body.getAttribute('data-toc') === 'true') {
    var content = document.querySelector('.content');
    if (content) {
      var headings = content.querySelectorAll('h2, h3');
      if (headings.length > 2) {
        // Add IDs to headings
        var tocHtml = '<div class="toc"><p class="toc-title">CONTENTS</p>';
        for (var k = 0; k < headings.length; k++) {
          var h = headings[k];
          var id = h.textContent.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
          h.id = id;
          var indent = h.tagName === 'H3' ? 'toc-h3' : 'toc-h2';
          tocHtml += '<a class="toc-item ' + indent + '" href="#' + id + '">' + h.textContent + '</a>';
        }
        tocHtml += '</div>';
        content.insertAdjacentHTML('afterbegin', tocHtml);
      }
    }
  }

  // Neon touches (styles in editor.css): cursor after the page title, a bar before list labels
  // like "Posts:", and dates at the start of list lines ("* 2026-03-08 ...") in the second accent.
  var main = document.querySelector('.content, .content-wide');
  if (main) {
    var title = main.querySelector('h1, h2');
    if (title) title.classList.add('tt');
    var ps = main.querySelectorAll('p');
    for (var n = 0; n < ps.length; n++) {
      var p = ps[n], txt = p.textContent.trim();
      if (!p.className && txt.length < 40 && /:$/.test(txt) && p.children.length === 0) p.classList.add('lab');
      if (/\bsub\b/.test(p.className) && p.firstChild && p.firstChild.nodeType === 3) {
        var m = /^(\s*\*\s*)(\d{4}-\d{2}-\d{2})(\s)/.exec(p.firstChild.nodeValue);
        if (m) {
          p.firstChild.nodeValue = p.firstChild.nodeValue.slice(m[0].length);
          var d = document.createElement('span'); d.className = 'date'; d.textContent = m[2];
          p.insertBefore(document.createTextNode(m[3]), p.firstChild);
          p.insertBefore(d, p.firstChild);
          p.insertBefore(document.createTextNode(m[1]), p.firstChild);
        }
      }
    }

    // Whole list rows are clickable (easier on phones): a click anywhere on a "* ..." row opens its
    // main link; inside a nested part like "↳ LinkedIn post" it opens that part's link instead.
    var rows = main.querySelectorAll('p.sub');
    for (var r = 0; r < rows.length; r++) {
      if (rows[r].querySelector('a[href]')) rows[r].classList.add('rowlink');
    }
    main.addEventListener('click', function (e) {
      var row = e.target.closest && e.target.closest('.rowlink');
      if (!row || e.target.closest('a')) return;                 // real links work as usual
      var sel = window.getSelection && String(window.getSelection());
      if (sel) return;                                            // selecting text, not clicking
      var part = e.target.closest('.post');
      var link = (part && part.querySelector('a[href]')) || row.querySelector('a[href]');
      if (!link) return;
      if (e.metaKey || e.ctrlKey) window.open(link.href, '_blank'); else window.location.href = link.href;
    });
  }
})();
