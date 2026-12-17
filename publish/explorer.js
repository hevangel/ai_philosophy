/* Publications explorer for the publish/ folder.
   Registered as window.PublishExplorer and routed by index.html at /publish.
   Index page: every paper with its venues and reply context. Paper page:
   manuscript on the left; right panel shows venue/bibliography/download info,
   and the full material for any reference clicked via its in-text citation. */
(function () {
  'use strict';

  var DATA_PATH = 'publish/papers.json';
  var dataPromise = null;
  var state = { ctx: null, data: null, parts: null, slug: null, view: 'about', refId: null, refText: {}, refFetched: {} };

  var I18N = {
    en: {
      loading: 'Loading the publications…',
      heroKicker: 'Journal & preprint submissions',
      heroTitle: 'Publications',
      heroIntro: 'Papers written in dialogue with AI and sent out to journals and preprint servers. Open a paper to read it alongside its full reference material — every in-text citation links to what it cites.',
      venuesLabel: 'Venues',
      readMore: 'Read the paper',
      reply: 'Reply to',
      about: 'About this paper',
      reference: 'Reference',
      backToAbout: '← About this paper',
      howToCite: 'Cite this paper',
      downloads: 'Download',
      pdf: 'PDF',
      docx: 'DOCX',
      liveCopy: 'Venue record ↗',
      replyPanel: 'The paper this responds to',
      openTarget: 'Read the target paper',
      targetRecord: 'PhilPapers record ↗',
      refsList: 'References',
      refCount: function (n) { return n + ' reference' + (n === 1 ? '' : 's'); },
      fullText: 'full text',
      chapter: 'Where to look in the book',
      noLocal: 'No open-access copy of this work is hosted here — use the links above to reach the publisher or a public record.',
      openLink: 'Open ↗',
      download: 'Download PDF',
      source: 'Source of the copy',
      statusLabels: {
        published: 'Published',
        submitted: 'Submitted',
        planned: 'In preparation',
        'under-review': 'Under review',
        rejected: 'Rejected',
        withdrawn: 'Withdrawn'
      }
    },
    zh: {
      loading: '載入學術出版……',
      heroKicker: '期刊與預印本投稿',
      heroTitle: '學術出版',
      heroIntro: '與人工智能對話而寫成、投交期刊與預印本伺服器的論文。打開一篇論文，即可對照閱讀其完整參考文獻材料——文內每個引用都連結到它所引的文獻。',
      venuesLabel: '投稿紀錄',
      readMore: '閱讀論文',
      reply: '回應',
      about: '論文資料',
      reference: '參考文獻',
      backToAbout: '← 返回論文資料',
      howToCite: '引用本文',
      downloads: '下載',
      pdf: 'PDF',
      docx: 'DOCX',
      liveCopy: '投稿紀錄 ↗',
      replyPanel: '本文所回應的論文',
      openTarget: '閱讀目標論文',
      targetRecord: 'PhilPapers 紀錄 ↗',
      refsList: '參考文獻',
      refCount: function (n) { return '參考文獻 ' + n + ' 種'; },
      fullText: '全文',
      chapter: '書中相關章節',
      noLocal: '此著作沒有可在本站轉載的開放文本——請用上面的連結前往出版社或公共紀錄。',
      openLink: '開啟 ↗',
      download: '下載 PDF',
      source: '文本來源',
      statusLabels: {
        published: '已刊出',
        submitted: '已提交',
        planned: '準備中',
        'under-review': '審稿中',
        rejected: '被拒',
        withdrawn: '已撤回'
      }
    }
  };

  function t(key) {
    var lang = document.documentElement.lang === 'zh-HK' ? 'zh' : 'en';
    return I18N[lang][key];
  }
  // applyChrome() sets documentElement.lang (zh-HK / en) before the route
  // dispatches; dataset.lang is only stamped by the pre-paint head script.
  function zhMode() { return document.documentElement.lang === 'zh-HK'; }

  function e(value) {
    return String(value == null ? '' : value)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;')
      .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  function load(ctx) {
    // Titles/summaries live in content.json (the site-wide source of truth);
    // papers.json carries the pipeline-facing data.
    state.itemBySlug = {};
    (ctx.content.sections || []).forEach(function (s) {
      (s.items || []).forEach(function (it) { state.itemBySlug[it.slug] = it; });
    });
    if (!dataPromise) {
      dataPromise = fetch(ctx.appUrl(DATA_PATH)).then(function (response) {
        if (!response.ok) throw new Error('papers.json HTTP ' + response.status);
        if (/text\/html/i.test(response.headers.get('content-type') || '')) {
          throw new Error('papers.json is missing');
        }
        return response.json();
      }).then(function (data) {
        data._paperBySlug = {};
        data.papers.forEach(function (p) {
          data._paperBySlug[p.slug] = p;
          p._refById = {};
          p._compiled = (p.references || []).map(function (r) {
            p._refById[r.id] = r;
            var patterns = (r.cite || []).map(function (src) {
              try { return new RegExp('(?<![A-Za-z])' + src, 'g'); }
              catch (e2) { return new RegExp(src, 'g'); }  // engines without lookbehind
            });
            return { id: r.id, patterns: patterns };
          });
        });
        return data;
      });
    }
    return dataPromise;
  }

  // ---------- markdown rendering (mirrors index.html's renderMarkdown) ----------

  function dirOf(path) {
    var i = path.lastIndexOf('/');
    return i === -1 ? '' : path.slice(0, i + 1);
  }

  function resolvePath(src, baseDir) {
    if (/^(https?:|data:|#|[a-z]+:|\/)/i.test(src)) return src;
    return baseDir + src;
  }

  function renderMarkdown(text, mdPath) {
    var html = window.marked.parse(text);
    var baseDir = dirOf(mdPath);
    var tpl = document.createElement('template');
    tpl.innerHTML = window.DOMPurify.sanitize(html);
    var body = tpl.content;
    var firstH1 = body.querySelector('h1');
    if (firstH1) firstH1.remove();
    body.querySelectorAll('img[src]').forEach(function (img) {
      img.src = resolvePath(img.getAttribute('src'), baseDir);
      img.loading = 'lazy';
    });
    body.querySelectorAll('a[href]').forEach(function (a) {
      var href = a.getAttribute('href');
      if (/^(https?:)/i.test(href)) {
        a.target = '_blank';
        a.rel = 'noopener noreferrer';
      } else if (/\.md($|[?#])/i.test(href)) {
        a.href = state.ctx.appUrl('md/' + encodeURIComponent(resolvePath(href, baseDir)));
      }
    });
    return tpl.innerHTML;
  }

  function fetchMarkdown(path) {
    return fetch(state.ctx.appUrl(path)).then(function (r) {
      if (!r.ok) throw new Error('HTTP ' + r.status + ' for ' + path);
      if (/text\/html/i.test(r.headers.get('content-type') || '')) {
        throw new Error('missing ' + path);
      }
      return r.text();
    });
  }

  // ---------- citation linking ----------

  // Wrap in-text citations in the rendered manuscript with links to their
  // references. Patterns run per text node; if a match ends by swallowing an
  // opening paren (name + "(2006"), the paren is trimmed back off so the
  // bracket stays plain text.
  function linkCitations(container, paper) {
    if (!paper._compiled || !paper._compiled.length) return;
    var nodes = [];
    var walker = document.createTreeWalker(container, NodeFilter.SHOW_TEXT, {
      acceptNode: function (n) {
        if (!n.nodeValue || !n.nodeValue.trim()) return NodeFilter.FILTER_REJECT;
        var p = n.parentNode;
        while (p && p !== container) {
          if (p.classList && (p.classList.contains('pub-cite') || p.classList.contains('no-cite'))) {
            return NodeFilter.FILTER_REJECT;
          }
          p = p.parentNode;
        }
        return NodeFilter.FILTER_ACCEPT;
      }
    });
    while (walker.nextNode()) nodes.push(walker.currentNode);

    nodes.forEach(function (node) {
      var text = node.nodeValue;
      var hits = [];
      paper._compiled.forEach(function (ref) {
        ref.patterns.forEach(function (re) {
          re.lastIndex = 0;
          var m;
          while ((m = re.exec(text)) !== null) {
            if (!m[0]) { re.lastIndex += 1; continue; }
            var start = m.index;
            var end = start + m[0].length;
            var tail = m[0].slice(-5);
            if (/\(\d{4}$/.test(tail)) end = text.lastIndexOf('(', end - 1);
            while (end > start && /\s$/.test(text.charAt(end - 1))) end -= 1;
            if (end > start) hits.push({ start: start, end: end, id: ref.id });
          }
        });
      });
      if (!hits.length) return;
      hits.sort(function (a, b) { return a.start - b.start || b.end - a.end; });
      var clean = [];
      var lastEnd = -1;
      hits.forEach(function (h) {
        if (h.start >= lastEnd) { clean.push(h); lastEnd = h.end; }
      });
      for (var i = clean.length - 1; i >= 0; i--) {
        var h = clean[i];
        node.splitText(h.end);
        var mid = node.splitText(h.start);
        var a = document.createElement('button');
        a.type = 'button';
        a.className = 'pub-cite';
        a.setAttribute('data-ref', h.id);
        a.title = t('reference');
        node.parentNode.replaceChild(a, mid);
        a.appendChild(mid);
      }
    });
  }

  // ---------- fragments ----------

  function itemField(p, field) {
    var it = state.itemBySlug[p.slug];
    if (!it) return p[field];
    if (zhMode()) {
      var zh = it[field + '_zh'];
      if (zh) return zh;
    }
    return it[field];
  }

  function q(text) { return zhMode() ? '〈' + text + '〉' : '“' + text + '”'; }

  function statusClass(status) {
    return { published: 'ok', submitted: 'sent', planned: 'prep' }[status] || 'prep';
  }
  function statusLabel(v) {
    return v.status_label || t('statusLabels')[v.status] || v.status;
  }

  function venueChip(v) {
    var href = v.record_url || (state.data.venues[v.id] || {}).url;
    var label = (state.data.venues[v.id] || {}).name || v.id;
    var chip = '<span class="pub-chip pub-chip-' + statusClass(v.status) + '" title="' + e(v.note || '') + '">' +
      e(label) + ' · ' + e(statusLabel(v)) + '</span>';
    if (v.status === 'published' && v.record_url) {
      return '<a class="pub-chip pub-chip-ok" href="' + e(v.record_url) + '" target="_blank" rel="noopener noreferrer">' +
        e(label) + ' · ' + e(statusLabel(v)) + ' ↗</a>';
    }
    if (v.status === 'submitted' && v.record_url) {
      return '<a class="pub-chip pub-chip-sent" href="' + e(v.record_url) + '" target="_blank" rel="noopener noreferrer">' +
        e(label) + ' · ' + e(statusLabel(v)) + ' ↗</a>';
    }
    return chip;
  }

  function refLabel(r) {
    var m = r.full.match(/^([\s\S]{0,120}?(?:\((?:19|20)\d{2}[a-z]?\)|\.\s*(?:19|20)\d{2}\.))/);
    var label = m ? m[1] : r.full.slice(0, 90);
    return label.replace(/\s+/g, ' ').replace(/\s*$/, '');
  }

  function paperHref(slug) {
    return state.ctx.appUrl('publish/' + encodeURIComponent(slug));
  }

  // ---------- index page ----------

  function indexPage() {
    var cards = state.data.papers.map(function (p) {
      var meta = state.data.venues;
      var chips = p.venues.map(venueChip).join(' ');
      var reply = p.reply_to
        ? '<div class="pub-reply-line"><span>' + e(t('reply')) + '</span> ' +
          '<a href="' + e(p.reply_to.url || p.reply_to.doi || '') + '" target="_blank" rel="noopener noreferrer">' +
          e(p.reply_to.author) + e(q(p.reply_to.title)) + (p.reply_to.venue ? '，' + e(p.reply_to.venue) : '') + ' ↗</a></div>'
        : '';
      var nRefs = (p.references || []).length;
      var summary = itemField(p, 'summary');
      var title = itemField(p, 'title');
      return '<article class="pub-index-card">' +
        '<h2><a href="' + paperHref(p.slug) + '">' + e(title) + '</a></h2>' +
        '<div class="pub-meta"><span class="pub-date">' + e(p.date) + '</span> · ' +
        '<span>' + e(t('refCount')(nRefs)) + '</span>' +
        (p.reply_to ? ' · <span>' + e(t('reply')) + '</span>' : '') + '</div>' +
        '<div class="pub-chips">' + chips + '</div>' +
        reply +
        '<p class="pub-summary">' + e(summary) + '</p>' +
        '<a class="pub-read" href="' + paperHref(p.slug) + '">' + e(t('readMore')) + ' →</a>' +
        '</article>';
    }).join('');
    return '<div class="pub-shell">' +
      '<header class="pub-hero">' +
        '<div class="pub-kicker">' + e(t('heroKicker')) + '</div>' +
        '<h1>' + e(t('heroTitle')) + '</h1>' +
        '<p class="pub-intro">' + e(t('heroIntro')) + '</p>' +
      '</header>' +
      '<div class="pub-index-list">' + cards + '</div>' +
      '</div>';
  }

  // ---------- paper page: left panel ----------

  function leftPanel(p) {
    var chips = p.venues.map(venueChip).join(' ');
    var reply = p.reply_to
      ? '<div class="pub-reply-banner"><span class="pub-reply-kicker">' + e(t('reply')) + '</span>' +
        '<div class="pub-reply-title">' + e(q(p.reply_to.title)) + '</div>' +
        '<div class="pub-reply-meta">' + e(p.reply_to.author) + (p.reply_to.venue ? ' · ' + e(p.reply_to.venue) : '') + '</div></div>'
      : '';
    return '<div class="pub-left">' +
      '<header class="pub-head">' +
        chips +
        '<h1>' + e(itemField(p, 'title')) + '</h1>' +
        '<div class="pub-meta">' + e(p.author || '') + (p.author ? ' · ' : '') + '<span class="pub-date">' + e(p.date) + '</span></div>' +
        reply +
      '</header>' +
      '<div class="prose pub-body" id="pub-paper-body"><div class="pub-status">' + e(t('loading')) + '</div></div>' +
      '</div>';
  }

  function loadManuscript(p) {
    var body = document.getElementById('pub-paper-body');
    if (!body) return;
    fetchMarkdown(p.manuscript.md).then(function (text) {
      body.innerHTML = renderMarkdown(text, p.manuscript.md);
      linkCitations(body, p);
      var wanted = new URLSearchParams(location.search).get('ref');
      if (wanted && p._refById[wanted]) openRef(wanted, false);
    }).catch(function (err) {
      body.innerHTML = '<div class="pub-status">' + e(err.message) + '</div>';
    });
  }

  // ---------- paper page: right panel ----------

  function downloadsBlock(p) {
    var m = p.manuscript;
    var items = '';
    if (m.pdf) {
      items += '<a class="pub-btn" href="' + e(state.ctx.appUrl(m.pdf)) + '" download>' + e(t('download')) + ' (' + e(t('pdf')) +
        (m.pages ? ', ' + m.pages + ' pp' : '') + ')</a>';
    }
    if (m.docx) {
      items += '<a class="pub-btn pub-btn-ghost" href="' + e(state.ctx.appUrl(m.docx)) + '" download>' + e(t('docx')) + '</a>';
    }
    return items ? '<div class="pub-downloads">' + items + '</div>' : '';
  }

  function refRow(r) {
    var full = r.md ? '<span class="pub-ref-flag">' + e(t('fullText')) + '</span>' : '';
    return '<li><button type="button" class="pub-ref-item" data-ref="' + e(r.id) + '">' +
      '<span>' + e(refLabel(r)) + '</span>' + full + '</button></li>';
  }

  function aboutView(p) {
    var venues = p.venues.map(function (v) {
      var link = v.record_url
        ? '<a class="pub-venue-link" href="' + e(v.record_url) + '" target="_blank" rel="noopener noreferrer">' + e(t('liveCopy')) + '</a>'
        : (state.data.venues[v.id] ? '<a class="pub-venue-link" href="' + e(state.data.venues[v.id].url) + '" target="_blank" rel="noopener noreferrer">' + e(t('openLink')) + '</a>' : '');
      return '<div class="pub-venue-row">' +
        '<div class="pub-venue-name">' + e((state.data.venues[v.id] || {}).name || v.id) +
        ' <span class="pub-chip pub-chip-' + statusClass(v.status) + '">' + e(statusLabel(v)) + '</span></div>' +
        (v.note ? '<div class="pub-venue-note">' + e(v.note) + '</div>' : '') +
        (link ? '<div class="pub-venue-actions">' + link + '</div>' : '') +
        '</div>';
    }).join('');

    var reply = p.reply_to
      ? '<div class="pub-card pub-reply-card"><h4>' + e(t('replyPanel')) + '</h4>' +
        '<p class="pub-card-title">' + e(q(p.reply_to.title)) + '</p>' +
        '<p class="pub-card-meta">' + e(p.reply_to.author) + (p.reply_to.venue ? ' · ' + e(p.reply_to.venue) : '') + '</p>' +
        '<div class="pub-card-actions">' +
        '<button type="button" class="pub-btn pub-btn-ghost" data-ref="' + e(p.reply_to.ref || '') + '">' + e(t('openTarget')) + '</button>' +
        (p.reply_to.url ? '<a class="pub-btn pub-btn-ghost" href="' + e(p.reply_to.url) + '" target="_blank" rel="noopener noreferrer">' + e(t('targetRecord')) + '</a>' : '') +
        '</div></div>'
      : '';

    var refs = p.references || [];
    return '<div class="pub-side-inner">' +
      '<div class="pub-card"><h4>' + e(t('howToCite')) + '</h4><p class="pub-bib">' + e(p.bibliography) + '</p></div>' +
      '<div class="pub-card"><h4>' + e(t('venuesLabel')) + '</h4>' + venues + '</div>' +
      (downloadsBlock(p) ? '<div class="pub-card"><h4>' + e(t('downloads')) + '</h4>' + downloadsBlock(p) + '</div>' : '') +
      reply +
      '<div class="pub-card"><h4>' + e(t('refsList')) + '</h4><ul class="pub-ref-list">' +
      refs.map(refRow).join('') +
      '</ul></div>' +
      '</div>';
  }

  function refView(p, r) {
    var links = '';
    if (r.url) links += '<a class="pub-btn pub-btn-ghost" href="' + e(r.url) + '" target="_blank" rel="noopener noreferrer">' + e(r.url_label || t('openLink')) + '</a>';
    (r.extra_links || []).forEach(function (l) {
      links += '<a class="pub-btn pub-btn-ghost" href="' + e(l.url) + '" target="_blank" rel="noopener noreferrer">' + e(l.label) + '</a>';
    });
    if (r.pdf) links += '<a class="pub-btn" href="' + e(state.ctx.appUrl(r.pdf)) + '" download>' + e(t('download')) + '</a>';
    if (r.source) links += '<a class="pub-btn pub-btn-ghost" href="' + e(r.source) + '" target="_blank" rel="noopener noreferrer">' + e(t('source')) + ' ↗</a>';

    var chapter = r.chapter
      ? '<div class="pub-chapter"><h5>' + e(t('chapter')) + '</h5><p>' + renderMarkdown(r.chapter, r.md || 'publish/').replace(/^<p>|<\/p>$/g, '') + '</p></div>'
      : '';
    // note: chapter strings may contain *italics* — run them through markdown
    var note = r.note ? '<p class="pub-ref-note">' + e(r.note) + '</p>' : '';
    var bodyId = 'pub-ref-body';
    var body = '<div class="pub-ref-body" id="' + bodyId + '"></div>';

    var html = '<div class="pub-side-inner">' +
      '<button type="button" class="pub-back" data-pub-back>' + e(t('backToAbout')) + '</button>' +
      '<div class="pub-card"><h4>' + e(t('reference')) + '</h4>' +
      '<p class="pub-bib">' + renderMarkdown(r.full, 'publish/').replace(/^<p>|<\/p>$/g, '') + '</p>' +
      chapter + note + '</div>' +
      (links ? '<div class="pub-card"><div class="pub-card-actions">' + links + '</div></div>' : '') +
      body +
      '</div>';

    if (r.md) {
      if (state.refText[r.id]) {
        setTimeout(function () { fillRefBody(p, r); }, 0);
      } else if (!state.refFetched[r.id]) {
        state.refFetched[r.id] = true;
        fetchMarkdown(r.md).then(function (text) {
          state.refText[r.id] = text;
          fillRefBody(p, r);
        }).catch(function (err) {
          state.refText[r.id] = null;
          fillRefBody(p, r);
        });
      }
    } else {
      setTimeout(function () {
        var el = document.getElementById(bodyId);
        if (el) el.innerHTML = '<div class="pub-status">' + e(t('noLocal')) + '</div>';
      }, 0);
    }
    return html;
  }

  function fillRefBody(p, r) {
    var el = document.getElementById('pub-ref-body');
    if (!el) return;
    var text = state.refText[r.id];
    if (text == null) {
      el.innerHTML = '<div class="pub-status">' + e(t('noLocal')) + '</div>';
      return;
    }
    el.innerHTML = renderMarkdown(text, r.md);
  }

  function paperPage(p) {
    return '<div class="pub-shell">' +
      '<a class="pub-back" href="' + state.ctx.appUrl('publish') + '">← ' + e(t('heroTitle')) + '</a>' +
      '<div class="pub-cols">' +
      leftPanel(p) +
      '<aside class="pub-side" id="pub-side"></aside>' +
      '</div></div>';
  }

  function renderSide() {
    var p = state.data._paperBySlug[state.slug];
    var side = document.getElementById('pub-side');
    if (!side) return;
    if (state.view === 'ref' && p._refById[state.refId]) {
      side.innerHTML = refView(p, p._refById[state.refId]);
    } else {
      state.view = 'about';
      state.refId = null;
      side.innerHTML = aboutView(p);
    }
    side.scrollTop = 0;
  }

  function openRef(refId, updateUrl) {
    state.view = refId ? 'ref' : 'about';
    state.refId = refId || null;
    renderSide();
    var side = document.getElementById('pub-side');
    if (side) {
      var mobile = window.matchMedia('(max-width: 1020px)').matches;
      if (mobile && refId) side.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
    if (updateUrl !== false) {
      var url = paperHref(state.slug);
      if (refId) url += '?ref=' + encodeURIComponent(refId);
      try { history.replaceState(null, '', url); } catch (e2) {}
    }
  }

  // ---------- routing ----------

  function route(parts, ctx) {
    state.ctx = ctx;
    state.parts = parts;
    ctx.setNav('publish');
    ctx.showStatus(t('loading'));
    return load(ctx).then(function (data) {
      state.data = data;
      if (parts[1]) {
        var p = data._paperBySlug[parts[1]];
        if (!p) {
          ctx.setTitle(t('heroTitle'));
          ctx.app.innerHTML = indexPage();
          return;
        }
        state.slug = p.slug;
        state.view = 'about';
        state.refId = null;
        ctx.setTitle(itemField(p, 'title'));
        ctx.app.innerHTML = paperPage(p);
        renderSide();
        loadManuscript(p);
        bindEvents();
        window.scrollTo(0, 0);
      } else {
        state.slug = null;
        ctx.setTitle(t('heroTitle'));
        ctx.app.innerHTML = indexPage();
        window.scrollTo(0, 0);
      }
    }).catch(function (error) {
      ctx.showError('Could not load the publications — ' + error.message);
    });
  }

  function bindEvents() {
    if (document.documentElement.dataset.pubExplorerBound === '1') return;
    document.documentElement.dataset.pubExplorerBound = '1';
    document.addEventListener('click', function (event) {
      if (event.defaultPrevented || event.button !== 0 ||
          event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      var cite = event.target.closest ? event.target.closest('[data-ref]') : null;
      if (cite && !cite.hasAttribute('data-pub-back')) {
        var refId = cite.getAttribute('data-ref');
        if (!refId) return;
        if (state.data && state.slug) {
          var p = state.data._paperBySlug[state.slug];
          if (p && p._refById[refId]) {
            event.preventDefault();
            openRef(refId, true);
          }
        }
        return;
      }
      var back = event.target.closest ? event.target.closest('[data-pub-back]') : null;
      if (back) {
        event.preventDefault();
        openRef(null, true);
      }
    });
  }

  window.PublishExplorer = { route: route, bindEvents: bindEvents };
})();
