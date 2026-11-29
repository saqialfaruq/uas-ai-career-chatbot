(() => {
  'use strict';

  const $ = (s, r = document) => r.querySelector(s);
  const NS = 'http://www.w3.org/2000/svg';
  const REDUCED = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  const S = {
    info: null, busy: false,
    rp: null, rs: null,            // nilai radar saat ini (primer, sekunder), array 8 angka
    primerLabel: 'Kamu', sekunderLabel: '', sekunderId: null,
    overlays: [],                  // kandidat karier untuk dibandingkan dengan profil
    profil: null, mode: 'bebas',
  };

  /* ------------------------------------------------------------ utilitas DOM */
  function h(tag, props, ...kids) {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(props || {})) {
      if (v == null || v === false) continue;
      if (k === 'class') e.className = v;
      else if (k === 'text') e.textContent = v;
      else if (k === 'style') Object.assign(e.style, v);
      else e.setAttribute(k, v === true ? '' : v);
    }
    for (const kid of kids.flat()) {
      if (kid == null || kid === false) continue;
      e.append(kid.nodeType ? kid : document.createTextNode(String(kid)));
    }
    return e;
  }
  function s(tag, attrs) {
    const e = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs || {})) e.setAttribute(k, v);
    return e;
  }
  const fmt = (n, d = 2) => Number(n).toFixed(d).replace('.', ',');
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));

  const stream = $('#stream'), quick = $('#quick'), input = $('#composer-input'), sendBtn = $('#send');
  const formMsg = $('#form-msg'), counter = $('#counter');

  function scrollDown() { stream.scrollTop = stream.scrollHeight; }

  /* ------------------------------------------------------------ teks bot */
  function renderText(parent, text) {
    let list = null, listType = null;
    const closeList = () => { list = null; listType = null; };
    for (const raw of String(text).split('\n')) {
      const line = raw.replace(/\s+$/, '');
      if (!line.trim()) { closeList(); continue; }
      const ol = line.match(/^\s*\d+\.\s+(.*)$/);
      const ul = line.match(/^\s*-\s+(.*)$/);
      if (ol || ul) {
        const type = ol ? 'ol' : 'ul';
        if (!list || listType !== type) { list = h(type); parent.append(list); listType = type; }
        list.append(h('li', { text: (ol || ul)[1] }));
      } else if (list && /^\s{2,}\S/.test(raw)) {
        list.lastChild.append(' ' + line.trim());
      } else {
        closeList();
        const note = /^\((Info ringkas|Melanjutkan)/.test(line.trim());
        parent.append(h('p', { class: note ? 'note' : '', text: line.trim() }));
      }
    }
  }

  const AV = () => {
    const svg = s('svg', { viewBox: '0 0 32 32', 'aria-hidden': 'true' });
    svg.append(s('path', { d: 'M16 6l2.6 7.4L26 16l-7.4 2.6L16 26l-2.6-7.4L6 16l7.4-2.6z' }));
    return h('div', { class: 'av' }, svg);
  };

  function addUser(text) {
    stream.append(h('div', { class: 'msg user' }, h('div', { class: 'bubble' }, h('p', { text }))));
    scrollDown();
  }

  function bubbleText(text, extra) {
    const b = h('div', { class: 'bubble' + (extra ? ' ' + extra : '') });
    renderText(b, text);
    return b;
  }

  function kartuRekomendasi(k) {
    const wrap = h('div', { class: 'reco' });
    for (const it of k.items) {
      wrap.append(h('div', { class: 'reco-item' + (it.rank === 1 ? ' first' : '') },
        h('div', { class: 'reco-top' },
          h('span', { class: 'reco-rank', text: it.rank }),
          h('span', { class: 'reco-name', text: it.nama }),
          h('span', { class: 'reco-pct', text: it.persen + '%' })),
        h('div', { class: 'bar', 'aria-hidden': 'true' }, h('i', { style: { width: it.persen + '%' } })),
        h('p', { class: 'reco-why', text: 'Paling menyumbang: ' + it.alasan.join(', ') })));
    }
    return wrap;
  }

  const pendek = (label) => (S.info.atribut.find((a) => a.label === label) || {}).pendek || label;

  function kartuPerbandingan(k) {
    const rows = k.atribut.slice().sort((x, y) => Math.abs(y.a - y.b) - Math.abs(x.a - x.b));
    const box = h('div', { class: 'versus', role: 'group', 'aria-label': 'Perbandingan ' + k.a.nama + ' dan ' + k.b.nama },
      h('div', { class: 'vs-head' }, h('span', { text: k.a.nama }), h('span'), h('span', { text: k.b.nama })));
    for (const r of rows) {
      box.append(h('div', { class: 'vs-row' },
        h('div', { class: 'vs-bar a' }, h('i', { text: r.a, style: { width: (r.a / 5 * 100) + '%' } })),
        h('div', { class: 'vs-label', text: pendek(r.label) }),
        h('div', { class: 'vs-bar b' }, h('i', { text: r.b, style: { width: (r.b / 5 * 100) + '%' } }))));
    }
    return box;
  }

  function addBot(resp) {
    const body = h('div', { class: 'msg-body' });
    const k = resp.kartu;
    const gagal = resp.penjelasan && resp.penjelasan.validasi === 'gagal';
    if (k && k.jenis === 'rekomendasi') {
      body.append(bubbleText(k.pembuka), kartuRekomendasi(k), bubbleText(k.penutup, ''));
    } else if (k && k.jenis === 'perbandingan') {
      const b = h('div', { class: 'bubble' });
      b.append(h('p', {}, h('strong', { text: k.a.nama + ': ' }), k.a.deskripsi),
               h('p', {}, h('strong', { text: k.b.nama + ': ' }), k.b.deskripsi),
               h('p', { text: 'Perbedaan terbesar ada di bagian atas (skor 0 sampai 5):' }));
      body.append(b, kartuPerbandingan(k), bubbleText(k.penutup));
    } else {
      let teks = resp.jawaban;
      if (resp.mode === 'konsultasi') teks = teks.split('\n').filter((l) => !/^\(Skala:/.test(l.trim())).join('\n');
      body.append(bubbleText(teks, gagal ? 'error' : ''));
    }
    stream.append(h('div', { class: 'msg bot' }, AV(), body));
    scrollDown();
  }

  function addBotError(text) {
    stream.append(h('div', { class: 'msg bot' }, AV(), h('div', { class: 'msg-body' }, h('div', { class: 'bubble error' }, h('p', { text })))));
    scrollDown();
  }

  let typingEl = null;
  function showTyping() {
    typingEl = h('div', { class: 'msg bot', 'aria-hidden': 'true' }, AV(), h('div', { class: 'msg-body' }, h('div', { class: 'bubble typing' }, h('i'), h('i'), h('i'))));
    stream.append(typingEl); scrollDown();
  }
  function hideTyping() { if (typingEl) { typingEl.remove(); typingEl = null; } }

  /* ------------------------------------------------------------ pilihan cepat */
  function setQuick(opsi) {
    quick.replaceChildren();
    if (!opsi || !opsi.length) return;
    const angka = ['1', '2', '3', '4', '5'];
    if (angka.every((a) => opsi.includes(a))) {
      const btns = h('div', { class: 'scale-btns', role: 'group', 'aria-label': 'Skala jawaban 1 sampai 5' });
      angka.forEach((a) => btns.append(h('button', { type: 'button', class: 'scale-btn', 'data-kirim': a, 'aria-label': 'Nilai ' + a }, a)));
      const extra = opsi.filter((o) => !angka.includes(o));
      extra.forEach((o) => btns.append(h('button', { type: 'button', class: 'btn-quiet', 'data-kirim': o }, o)));
      quick.append(h('div', { class: 'scale' }, btns,
        h('div', { class: 'scale-caption', 'aria-hidden': 'true' }, h('span', { text: 'Sama sekali tidak' }), h('span', { text: 'Sangat suka' }))));
      return;
    }
    opsi.forEach((o) => quick.append(h('button', { type: 'button', class: 'chip', 'data-kirim': o, text: o })));
  }

  /* ------------------------------------------------------------ kemajuan */
  function setProgress(p) {
    const box = $('#progress');
    if (!p) { box.hidden = true; return; }
    box.hidden = false;
    $('#progress-label').textContent = p.label;
    const pct = p.mode === 'konsultasi' ? Math.round(((p.langkah - 1) / p.total) * 100) : 100;
    $('#progress-fill').style.width = pct + '%';
    $('.progress-track').setAttribute('aria-valuenow', String(pct));
  }

  /* ------------------------------------------------------------ radar */
  const CX = 180, CY = 160, R = 106;
  const ang = (i, n) => (-90 + (360 / n) * i) * Math.PI / 180;
  const pt = (i, n, v) => [CX + Math.cos(ang(i, n)) * R * v / 5, CY + Math.sin(ang(i, n)) * R * v / 5];
  const pts = (vals) => vals.map((v, i) => pt(i, vals.length, v || 0).map((x) => x.toFixed(1)).join(',')).join(' ');
  let radar = {};

  function buildRadar() {
    const svg = $('#radar'); svg.replaceChildren();
    const attrs = S.info.atribut, n = attrs.length;
    for (let r = 1; r <= 5; r++) svg.append(s('polygon', { class: 'rd-ring' + (r === 5 ? ' outer' : ''), points: pts(Array(n).fill(r)) }));
    attrs.forEach((_, i) => { const [x, y] = pt(i, n, 5); svg.append(s('line', { class: 'rd-axis', x1: CX, y1: CY, x2: x.toFixed(1), y2: y.toFixed(1) })); });
    [1, 3, 5].forEach((r) => { const t = s('text', { class: 'rd-tick', x: CX + 4, y: (CY - R * r / 5 - 2).toFixed(1) }); t.textContent = r; svg.append(t); });
    radar.sec = s('polygon', { class: 'rd-cmp', points: pts(Array(n).fill(0)) });
    radar.pri = s('polygon', { class: 'rd-user', points: pts(Array(n).fill(0)) });
    radar.dots = s('g');
    svg.append(radar.sec, radar.pri, radar.dots);
    radar.labels = attrs.map((a, i) => {
      const [x, y] = pt(i, n, 5);
      const dx = x - CX, dy = y - CY, lr = 1.17;
      const t = s('text', { class: 'rd-label', x: (CX + dx * lr).toFixed(1), y: (CY + dy * lr + 4).toFixed(1), 'text-anchor': Math.abs(dx) < 8 ? 'middle' : (dx > 0 ? 'start' : 'end') });
      t.textContent = a.pendek; svg.append(t); return t;
    });
    S.rp = Array(n).fill(0); S.rs = Array(n).fill(0);
    drawRadar(S.rp, S.rs);
  }

  function drawRadar(p, q) {
    radar.pri.setAttribute('points', pts(p));
    radar.sec.setAttribute('points', pts(q));
    radar.dots.replaceChildren(...p.map((v, i) => { const [x, y] = pt(i, p.length, v || 0); return s('circle', { class: 'rd-dot', cx: x.toFixed(1), cy: y.toFixed(1), r: v ? 3.6 : 0 }); }));
  }

  function animateRadar(tp, tq) {
    const p0 = S.rp.slice(), q0 = S.rs.slice();
    S.rp = tp.slice(); S.rs = tq.slice();
    if (REDUCED) { drawRadar(tp, tq); return; }
    const t0 = performance.now(), dur = 520, ease = (t) => 1 - Math.pow(1 - t, 3);
    cancelAnimationFrame(radar.raf);
    const step = (now) => {
      const t = Math.min(1, (now - t0) / dur), e = ease(t);
      drawRadar(tp.map((v, i) => p0[i] + (v - p0[i]) * e), tq.map((v, i) => q0[i] + (v - q0[i]) * e));
      if (t < 1) radar.raf = requestAnimationFrame(step);
    };
    radar.raf = requestAnimationFrame(step);
  }

  function updateRadarMeta(prim, sec) {
    const attrs = S.info.atribut;
    const svg = $('#radar');
    const ada = !!prim;
    $('#radar-empty').hidden = ada;
    radar.labels.forEach((t, i) => t.classList.toggle('pending', ada && prim[attrs[i].key] == null));
    const desc = ada ? 'Peta minat: ' + attrs.map((a) => a.pendek + ' ' + (prim[a.key] == null ? 'belum diisi' : prim[a.key])).join(', ') : 'Peta minat belum terisi';
    svg.setAttribute('aria-label', desc);
    const tb = $('#radar-table tbody'); tb.replaceChildren();
    $('#th-karier').textContent = sec ? S.sekunderLabel : 'Karier';
    $('#radar-table thead th:nth-child(2)').textContent = S.primerLabel;
    attrs.forEach((a) => tb.append(h('tr', {}, h('td', { text: a.pendek }), h('td', { text: prim && prim[a.key] != null ? prim[a.key] : '-' }), h('td', { text: sec ? sec[a.key] : '-' }))));
  }

  function legend(items) {
    const box = $('#legend'); box.replaceChildren();
    if (!items.length) { box.hidden = true; return; }
    box.hidden = false;
    items.forEach((it) => {
      if (it.toggle) {
        const b = h('button', { type: 'button', class: 'lg cmp', 'aria-pressed': String(!!it.on), 'data-overlay': it.id }, h('i'), it.text);
        box.append(b);
      } else box.append(h('span', { class: 'lg' + (it.cmp ? ' cmp' : '') }, h('i'), it.text));
    });
  }

  function vals(obj) { return S.info.atribut.map((a) => (obj && obj[a.key] != null ? obj[a.key] : 0)); }

  function renderRadarFor(pj, kartu) {
    const attrs = S.info.atribut;
    const pk = pj.profil_karier || null;
    if (pj.mode === 'rekomendasi' && pj.profil_sementara && pk && pj.top) {
      S.overlays = pj.top.map((t) => ({ id: t.id, nama: t.nama }));
      S.sekunderId = S.overlays[0].id; S.sekunderLabel = S.overlays[0].nama; S.profil = pj.profil_sementara; S.primerLabel = 'Kamu';
      S.kar = pk;
      applyOverlay();
    } else if (pj.mode === 'perbandingan' || (pj.tabel_atribut && pk)) {
      const ids = kartu && kartu.a ? [kartu.a.id, kartu.b.id] : Object.keys(pk);
      S.overlays = []; S.primerLabel = S.nama(ids[0]); S.sekunderLabel = S.nama(ids[1]);
      animateRadar(vals(pk[ids[0]]), vals(pk[ids[1]]));
      updateRadarMeta(pk[ids[0]], pk[ids[1]]);
      legend([{ text: S.primerLabel }, { text: S.sekunderLabel, cmp: true }]);
    } else if (pj.profil_sementara) {
      S.overlays = []; S.primerLabel = 'Kamu'; S.sekunderLabel = ''; S.sekunderId = null;
      const pr = pj.profil_sementara;
      animateRadar(vals(pr), Array(attrs.length).fill(0));
      updateRadarMeta(Object.keys(pr).length ? pr : {}, null);
      legend(Object.keys(pr).length ? [{ text: 'Kamu' }] : []);
      $('#radar-empty').hidden = Object.keys(pr).length > 0;
    }
  }

  function applyOverlay() {
    const attrs = S.info.atribut;
    animateRadar(vals(S.profil), vals(S.kar[S.sekunderId]));
    updateRadarMeta(S.profil, S.kar[S.sekunderId]);
    legend([{ text: 'Kamu' }].concat(S.overlays.map((o) => ({ toggle: true, id: o.id, text: o.nama, on: o.id === S.sekunderId }))));
  }

  /* ------------------------------------------------------------ panel proses */
  const attrLabel = (key) => (S.info.atribut.find((a) => a.key === key) || {}).label || key;
  const toks = (arr) => h('div', { class: 'toks' }, (arr || []).map((t) => h('span', { class: 'tok' + (t === 'karierx' ? ' mask' : ''), text: t })));
  const bar = (pct) => h('div', { class: 'bar', 'aria-hidden': 'true' }, h('i', { style: { width: Math.max(0, Math.min(100, pct)) + '%' } }));

  function prosesTanyaJawab(pj) {
    const root = h('div');
    const pre = pj.preprocessing || {};
    if (pre.asli) {
      const st = h('div', { class: 'step' }, h('h4', { text: 'Preprocessing' }));
      st.append(h('div', { class: 'pipe-row' }, h('span', { text: 'Pesan' }), h('span', { class: 'pipe-raw', text: pre.asli })),
        h('div', { class: 'pipe-row' }, h('span', { text: 'Slang dinormalkan' }), toks(pre.normalisasi_slang)),
        h('div', { class: 'pipe-row' }, h('span', { text: 'Tanpa stopword' }), toks(pre.tanpa_stopword)),
        h('div', { class: 'pipe-row' }, h('span', { text: 'Stem' }), toks(pre.stem)));
      root.append(st);
    }
    const koreksi = (pj.koreksi_typo || []).concat(pj.koreksi_karier || []);
    if (koreksi.length) {
      root.append(h('div', { class: 'step' }, h('h4', { text: 'Koreksi typo (fuzzy matching)' }),
        h('div', { class: 'toks' }, koreksi.map((c) => h('span', { class: 'tok fix', text: c[0] + ' \u2192 ' + c[1] + ' (' + fmt(c[2], 1) + ')' })))));
    }
    const kar = (pj.karier_terdeteksi || []).map((id) => S.nama(id));
    root.append(h('div', { class: 'step' }, h('h4', { text: 'Karier yang disebut' }),
      kar.length ? h('div', { class: 'toks' }, kar.map((n) => h('span', { class: 'tok mask', text: n }))) : h('p', { class: 'muted', text: 'Tidak ada karier yang disebut.' })));

    const top = pj.top || [];
    if (top.length) {
      const st = h('div', { class: 'step' }, h('h4', { text: 'Kemiripan dengan intent' }));
      top.forEach((t, i) => {
        const nama = S.info.label_intent[t.tag] || t.tag;
        const row = h('div', { class: 'irow ' + (i === 0 ? 'pick' : 'rest') },
          h('div', { class: 'irow-top' }, h('strong', { text: nama }), h('span', { text: Math.round(t.skor * 100) + '%' })),
          bar(t.skor * 100),
          h('div', { class: 'irow-sub', text: 'cosine ' + fmt(t.cosine) + ' \u00B7 keyword ' + fmt(t.keyword_skor) + (t.keyword_cocok.length ? ' (' + t.keyword_cocok.join(', ') + ')' : '') }));
        st.append(row);
      });
      if (top[0].contoh_terdekat && top[0].skor > 0) st.append(h('p', { class: 'quote', text: 'Contoh latih terdekat: \u201C' + top[0].contoh_terdekat + '\u201D' }));
      root.append(st);
    }
    const T = pj.ambang || {}, d = top.length > 1 ? top[0].skor - top[1].skor : null;
    let teks, warn = false;
    if (pj.validasi === 'gagal') { teks = 'Pesan tidak diproses karena tidak lolos validasi input.'; warn = true; }
    else if (pj.status === 'ok') teks = 'Diterima: skor ' + fmt(top[0].skor) + ' di atas ambang ' + fmt(T.intent) + ', selisih dengan peringkat 2 ' + fmt(d) + ' (batas ' + fmt(T.margin) + ').';
    else if (pj.konteks_dipakai && pj.intent_konteks) { teks = 'Skor intent rendah (' + fmt(top[0].skor) + ', ambang ' + fmt(T.intent) + '), tetapi kamu menyebut karier. Bot melanjutkan topik sebelumnya: ' + (S.info.label_intent[pj.intent_konteks] || pj.intent_konteks) + '.'; }
    else if (pj.status === 'fallback') { teks = top.length ? 'Ditolak: skor tertinggi ' + fmt(top[0].skor) + ' di bawah ambang ' + fmt(T.intent) + '. Bot memakai jawaban fallback.' : 'Ditolak: ' + pj.alasan_keputusan + '.'; warn = true; }
    else { teks = 'Perlu klarifikasi: selisih dua intent teratas ' + fmt(d) + ' di bawah batas ' + fmt(T.margin) + '.'; warn = true; }
    const extra = [];
    if (pj.konteks_dipakai && !pj.intent_konteks) extra.push('Memakai karier yang terakhir dibahas (memori konteks).');
    if (pj.slot_terisi) extra.push('Melengkapi pertanyaan sebelumnya dengan karier yang kamu sebut.');
    if (pj.klarifikasi_dipilih) extra.push('Melanjutkan pilihan klarifikasi.');
    root.append(h('div', { class: 'decision' + (warn ? ' warn' : '') }, h('p', { text: teks }), ...extra.map((x) => h('p', { text: x }))));
    return root;
  }

  function prosesProfil(pj) {
    const root = h('div');
    const pr = pj.profil_sementara || {};
    if (pj.mode === 'rekomendasi') {
      root.append(h('div', { class: 'step' }, h('h4', { text: 'Cara kecocokan dihitung' }),
        h('p', { class: 'muted', text: 'Profilmu dan tiap karier sama-sama vektor 8 atribut. Kecocokan adalah cosine similarity antar vektor; atribut yang paling menyumbang menjadi alasan.' })));
    }
    const st = h('div', { class: 'step' }, h('h4', { text: pj.mode === 'konsultasi' ? 'Jawabanmu sejauh ini' : 'Profilmu' }));
    S.info.atribut.forEach((a) => {
      const v = pr[a.key];
      st.append(h('div', { class: 'prof' }, h('span', { text: a.pendek }), bar((v || 0) / 5 * 100), h('b', { text: v == null ? '-' : v })));
    });
    root.append(st);
    const boost = pj.boost_teks_bebas || {};
    if (Object.keys(boost).length) root.append(h('div', { class: 'step' }, h('h4', { text: 'Dari cerita bebasmu' }),
      h('div', { class: 'toks' }, Object.entries(boost).map(([k, v]) => h('span', { class: 'tok mask', text: attrLabel(k) + ' +' + v })))));
    if (pj.mode === 'rekomendasi' && pj.top) {
      const t = h('div', { class: 'step' }, h('h4', { text: 'Kecocokan' }));
      pj.top.forEach((x, i) => t.append(h('div', { class: 'irow ' + (i === 0 ? 'pick' : 'rest') },
        h('div', { class: 'irow-top' }, h('strong', { text: x.nama }), h('span', { text: Math.round(Math.min(1, x.skor) * 100) + '%' })), bar(Math.min(1, x.skor) * 100),
        h('div', { class: 'irow-sub', text: 'Penyumbang: ' + x.alasan.map(attrLabel).join(', ') }))));
      root.append(t);
      const pm = pj.pembeda_terjawab || {};
      if (Object.keys(pm).length) root.append(h('div', { class: 'step' }, h('h4', { text: 'Pertanyaan pembeda yang dijawab' }),
        h('div', { class: 'toks' }, Object.entries(pm).map(([k, v]) => h('span', { class: 'tok mask', text: S.nama(v) })))));
    }
    if (pj.status === 'perlu_pembeda') {
      root.append(h('div', { class: 'decision warn' }, h('p', { text: 'Skor kandidat teratas terlalu dekat: ' + (pj.kandidat_bersaing || []).map((id) => S.nama(id)).join(', ') + '. Bot mengajukan satu pertanyaan pembeda.' })));
    }
    if (pj.status === 'jawaban_seragam') {
      root.append(h('div', { class: 'decision warn' }, h('p', { text: 'Jawaban hampir seragam, jadi cosine tidak bisa membedakan minat. Bot meminta konsultasi diulang.' })));
    }
    return root;
  }

  function updatePanel(resp) {
    const pj = resp.penjelasan || {};
    $('#raw').textContent = JSON.stringify(pj, null, 2);
    const box = $('#proses-isi'); box.replaceChildren();
    if (pj.mode === 'tanya_jawab') box.append(prosesTanyaJawab(pj));
    else if (['konsultasi', 'teks_bebas', 'rekomendasi', 'pembeda'].includes(pj.mode) || pj.profil_sementara) {
      if (pj.validasi === 'gagal') box.append(h('div', { class: 'decision warn' }, h('p', { text: 'Masukan belum valid. Jawab dengan angka 1 sampai 5.' })));
      else box.append(prosesProfil(pj));
    } else if (pj.mode === 'perbandingan' || pj.tabel_atribut) {
      box.append(h('p', { class: 'muted', text: 'Peta minat menampilkan dua karier yang dibandingkan.' }));
    } else if (pj.mode === 'reset') {
      box.append(h('p', { class: 'muted', text: 'Sesi direset.' }));
    }
    renderRadarFor(pj, resp.kartu);
  }

  /* ------------------------------------------------------------ kirim / reset */
  async function api(url, body) {
    const res = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: body ? JSON.stringify(body) : '{}' });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || 'Permintaan gagal');
    return data;
  }

  function setBusy(b) { S.busy = b; sendBtn.disabled = b || !input.value.trim(); quick.style.pointerEvents = b ? 'none' : ''; quick.style.opacity = b ? '.6' : ''; }

  function msgForm(t) { formMsg.textContent = t || ''; }

  async function kirim(teks, dariKetik) {
    teks = (teks || '').trim();
    if (!teks) { msgForm('Pesan kosong. Ketik pertanyaan atau pilih salah satu opsi.'); return; }
    if (teks.length > S.info.batas_karakter) { msgForm('Pesan terlalu panjang. Maksimal ' + S.info.batas_karakter + ' karakter.'); return; }
    if (S.busy) return;
    msgForm('');
    addUser(teks);
    if (dariKetik) { input.value = ''; autosize(); }
    setBusy(true); quick.replaceChildren(); showTyping();
    const mulai = performance.now();
    try {
      const resp = await api('/api/chat', { pesan: teks });
      const sisa = 420 - (performance.now() - mulai);
      if (sisa > 0 && !REDUCED) await wait(sisa);
      hideTyping();
      S.mode = resp.mode;
      addBot(resp); setQuick(resp.opsi); setProgress(resp.progress); updatePanel(resp);
      scrollDown(); requestAnimationFrame(scrollDown);
    } catch (e) {
      hideTyping();
      addBotError('Tidak bisa menghubungi server. Periksa koneksi, lalu kirim ulang pesanmu.');
    } finally {
      setBusy(false);
      if (dariKetik) input.focus({ preventScroll: true });
    }
  }

  async function mulaiUlang() {
    try { await api('/api/reset'); } catch (e) { /* abaikan; UI tetap direset */ }
    stream.querySelectorAll('.msg').forEach((m) => m.remove());
    $('#hero').hidden = false; stream.scrollTop = 0;
    quick.replaceChildren(); setProgress(null); msgForm('');
    S.overlays = []; S.profil = null; S.sekunderId = null; S.primerLabel = 'Kamu'; S.sekunderLabel = '';
    animateRadar(Array(S.info.atribut.length).fill(0), Array(S.info.atribut.length).fill(0));
    updateRadarMeta(null, null); legend([]);
    $('#proses-isi').replaceChildren(h('p', { class: 'muted', text: 'Kirim pesan untuk melihat langkah-langkahnya: preprocessing, pengenalan intent, dan keputusan bot.' }));
    $('#raw').textContent = '';
    input.value = ''; autosize(); input.focus({ preventScroll: true });
  }

  /* ------------------------------------------------------------ kolom pesan */
  function autosize() {
    input.style.height = 'auto';
    input.style.height = Math.min(input.scrollHeight, 140) + 'px';
    const n = input.value.length;
    counter.textContent = n + '/' + (S.info ? S.info.batas_karakter : 300);
    counter.classList.toggle('limit', n >= 280);
    sendBtn.disabled = S.busy || !input.value.trim();
  }

  /* ------------------------------------------------------------ init */
  async function init() {
    S.info = await (await fetch('/api/info')).json();
    S.nama = (id) => (S.info.karier.find((c) => c.id === id) || {}).nama || id;
    try { await api('/api/reset'); } catch (e) { /* sesi baru dibuat saat pesan pertama */ }
    buildRadar(); updateRadarMeta(null, null);

    input.addEventListener('input', () => { autosize(); if (input.value.trim()) msgForm(''); });
    input.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); kirim(input.value, true); }
    });
    $('#composer').addEventListener('submit', (e) => { e.preventDefault(); kirim(input.value, true); });

    document.addEventListener('click', (e) => {
      const kirimBtn = e.target.closest('[data-kirim]');
      if (kirimBtn) { kirim(kirimBtn.getAttribute('data-kirim'), false); return; }
      const ov = e.target.closest('[data-overlay]');
      if (ov && S.kar) { S.sekunderId = ov.getAttribute('data-overlay'); S.sekunderLabel = S.nama(S.sekunderId); applyOverlay(); }
    });
    $('#btn-mulai').addEventListener('click', () => kirim('Mulai konsultasi', false));
    $('#btn-reset').addEventListener('click', mulaiUlang);

    const dlg = $('#dlg-petunjuk');
    $('#btn-petunjuk').addEventListener('click', () => dlg.showModal());
    dlg.addEventListener('click', (e) => { if (e.target === dlg) dlg.close(); });

    const panel = $('#insight'), toggle = $('#btn-panel');
    const setPanel = (open) => { panel.classList.toggle('open', open); toggle.setAttribute('aria-expanded', String(open)); };
    toggle.addEventListener('click', () => setPanel(!panel.classList.contains('open')));
    $('#close-panel').addEventListener('click', () => setPanel(false));
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape') setPanel(false); });

    autosize();
  }

  init().catch(() => {
    msgForm('Gagal memuat aplikasi. Muat ulang halaman.');
  });
})();
