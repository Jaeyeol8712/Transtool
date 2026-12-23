/* 어라운드툴 공통 스크립트 (assets/site.js)
   - 탭 전환 (홈 지역별 맛집)
   - 게시판 목록 필터 (생활툴 · 맛집 허브)
   - 사이트 검색 (search.html)
   스크립트가 없어도 모든 링크와 목록은 그대로 보입니다. */
(function () {
  'use strict';

  /* ---------- 휴대폰 헤더: 검색 아이콘을 누르면 검색칸이 열림 (스크립트가 없으면 검색 페이지로 이동) ---------- */
  var sOpen = document.querySelector('.at-search-open');
  if (sOpen) sOpen.addEventListener('click', function (e) {
    var h = sOpen.closest('.at-header');
    if (!h) return;
    e.preventDefault();
    h.classList.add('is-search');
    var q = h.querySelector('.at-search input');
    if (q) q.focus();
  });

  /* ---------- 현재 게시판 탭을 보이게 ---------- */
  document.querySelectorAll('.at-board-tabs [aria-current="page"]').forEach(function (a) {
    var ul = a.closest('.at-board-tabs');
    if (ul && ul.scrollWidth > ul.clientWidth) ul.scrollLeft = a.parentNode.offsetLeft - ul.offsetLeft - 16;
  });

  /* ---------- 탭 ---------- */
  document.querySelectorAll('[data-at-tabs]').forEach(function (list) {
    var tabs = list.querySelectorAll('[role="tab"]');
    tabs.forEach(function (tab) {
      tab.addEventListener('click', function () {
        tabs.forEach(function (t) {
          var on = t === tab;
          t.setAttribute('aria-selected', on ? 'true' : 'false');
          t.tabIndex = on ? 0 : -1;
          var pane = document.getElementById(t.getAttribute('aria-controls'));
          if (pane) pane.hidden = !on;
        });
      });
      tab.addEventListener('keydown', function (e) {
        var i = Array.prototype.indexOf.call(tabs, tab);
        if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
          var next = tabs[(i + (e.key === 'ArrowRight' ? 1 : tabs.length - 1)) % tabs.length];
          next.focus(); next.click(); e.preventDefault();
        }
      });
    });
  });

  /* 주소의 #id 로 해당 탭 열기 (예: /connect.html#travel) */
  var openHash = function () {
    var t = location.hash && document.querySelector('[role="tab"][aria-controls="' + location.hash.slice(1) + '"]');
    if (t) { t.click(); var l = t.closest('[role="tablist"]'); if (l) setTimeout(function () { l.scrollIntoView({ block: 'start' }); }, 0); }
  };
  openHash();
  window.addEventListener('hashchange', openHash);

  /* ---------- 방문자 수 (GA4 기준, 매시간 갱신) ---------- */
  var vBoxes = document.querySelectorAll('[data-visitors]');
  if (vBoxes.length && window.fetch) {
    var bust = Math.floor(Date.now() / 600000);
    var show = function (d) {
      if (!d || typeof d.total !== 'number' || d.total <= 0) return;
      vBoxes.forEach(function (box) {
        box.querySelectorAll('[data-v]').forEach(function (el) {
          var v = d[el.getAttribute('data-v')];
          if (typeof v === 'number') el.textContent = v.toLocaleString('ko-KR');
        });
        box.hidden = false;
      });
    };
    fetch('https://raw.githubusercontent.com/Jaeyeol8712/Transtool/main/assets/visitors.json?t=' + bust)
      .then(function (r) { if (!r.ok) throw 0; return r.json(); })
      .catch(function () { return fetch('/assets/visitors.json?t=' + bust).then(function (r) { return r.ok ? r.json() : null; }); })
      .then(show).catch(function () {});
  }

  /* ---------- 휴대폰: 제휴 버튼은 같은 탭에서 열기 ----------
     새 탭으로 열면 일부 안드로이드 브라우저가 '어떤 앱으로 열기' 선택창을 띄우는 경우가 있어
     터치 기기에서는 현재 탭에서 바로 이동합니다. (뒤로 가기로 글에 돌아올 수 있음) */
  if (window.matchMedia && matchMedia('(hover: none) and (pointer: coarse)').matches) {
    document.querySelectorAll('a[rel~="sponsored"][target="_blank"]').forEach(function (a) { a.removeAttribute('target'); });
  }

  /* ---------- 휴대폰: 네이버 제휴 링크는 웹 주소로 바로 ----------
     브랜드 커넥트 연결 페이지는 휴대폰에서 네이버 앱을 열려고 해서 '열기 — 삼성 브라우저 / NAVER'
     선택창이 뜹니다. 연결 페이지의 '웹으로 보기'와 같은 주소(data-web, 제휴 추적 포함)로 같은 탭에서
     바로 이동해 선택창 없이 상품 페이지를 엽니다. PC는 기존 주소 그대로(선택창 없음). */
  var mobile = /android|iphone|ipad|ipod/i.test(navigator.userAgent || '') ||
    (window.matchMedia && matchMedia('(hover: none) and (pointer: coarse)').matches);
  /* ---------- 버튼 클릭 추적 (GA4 이벤트 'cta_click') ----------
     버튼마다 고유 이름(id = data-track)이 있습니다. 예) cta-galaxy-s26-ultra-top
       cta-<글>-top  첫 번째 버튼 · cta-<글>-mid 중간 버튼 · cta-<글>-end 글 끝 버튼 · cta-<글>-pop 팝업 버튼
       hub-<글>  추천 모음 목록의 '자세히 보기' · promo-<글>  다른 페이지의 추천 카드
     GA4 보고서: 이벤트 'cta_click' → 매개변수 link_id(버튼 이름)·post_slug·button_position·cta_type */
  /* 이 방문이 처음 어디서 왔는지 (외부 사이트에서 들어온 첫 페이지 기준, 방문 동안 유지)
     네이버·다음·줌은 검색 결과 주소에 검색어(query/q)가 남는 경우가 있어 함께 기록합니다. */
  var entry = { ref: '', q: '', page: location.pathname };
  try {
    var saved = sessionStorage.getItem('at_entry');
    if (saved) entry = JSON.parse(saved);
    else {
      var r = document.referrer || '';
      if (r && r.indexOf(location.host) === -1) {
        entry.ref = r.slice(0, 300);
        try { var u = new URL(r); entry.q = (u.searchParams.get('query') || u.searchParams.get('q') || u.searchParams.get('wd') || '').slice(0, 100); } catch (e2) {}
      }
      sessionStorage.setItem('at_entry', JSON.stringify(entry));
    }
  } catch (e) {}
  var track = function (a, extra) {
    var refHost = '';
    try { refHost = entry.ref ? new URL(entry.ref).hostname : ''; } catch (e) {}
    var p = {
      search_term: entry.q || (entry.ref ? '(검색어 미전달)' : '(직접·내부)'),
      entry_source: refHost || '(direct)',
      entry_page: entry.page,
      link_id: a.getAttribute('data-track'),
      link_text: (a.textContent || '').trim().slice(0, 100),
      link_url: (mobile && a.getAttribute('data-web')) || a.href,
      post_slug: a.getAttribute('data-track-post') || '',
      button_position: a.getAttribute('data-track-pos') || '',
      cta_type: a.getAttribute('data-track-type') || '',
      transport_type: 'beacon'
    };
    for (var k in (extra || {})) p[k] = extra[k];
    if (window.gtag) gtag('event', 'cta_click', p); try { if (window.clarity) { clarity('event', 'cta_click'); clarity('set', 'cta_click', 'yes'); } } catch (e) {}
  };
  /* 2026-12-23: 이어서 보기·함께 쓰는 계산기·지도·전화를 얼마나 누르는지 */
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[data-nx]');
    if (a && window.gtag) gtag('event', 'next_click', { next_kind: a.getAttribute('data-nx'), link_url: a.href, transport_type: 'beacon' });
  }, true);
  if (mobile) {
    document.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('a[data-web]');
      if (!a) return;
      e.preventDefault();
      var w = a.getAttribute('data-web'), done = false;
      var go = function () { if (done) return; done = true; window.location.href = w; };
      if (a.hasAttribute('data-track')) track(a, { method: 'mobile_web', event_callback: go });
      setTimeout(go, 400);   /* GA 응답이 늦어도 0.4초 안에 이동 */
    }, true);
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[data-track]');
    if (!a || (mobile && a.hasAttribute('data-web'))) return;   /* 휴대폰 제휴 버튼은 위에서 처리 */
    track(a, { method: mobile ? 'mobile' : 'desktop' });
  }, true);

  /* ---------- 여행 글 → K링크 (2026-11-13 컨펌 i261113-01) ----------
     여행 가이드 '일정별 추천' 아래 'K링크에서 이 코스 담기' 버튼. GA4 이벤트 klink_from_travel
     (post_slug = 여행 글, klink_kind = course 코스 담기 · region 지역 · home K링크 첫 화면) */
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[data-klink-from]');
    if (!a || !window.gtag) return;
    gtag('event', 'klink_from_travel', { post_slug: a.getAttribute('data-klink-from'), klink_kind: a.getAttribute('data-klink-kind') || '',
      link_url: a.getAttribute('href'), method: mobile ? 'mobile' : 'desktop', transport_type: 'beacon' });
  }, true);

  /* ---------- 유료 광고로 들어온 방문 ----------
     구글 애즈·네이버·카카오 키워드 광고 랜딩은 광고 정책(Better Ads Standards의 팝업·깜빡이는 광고 금지,
     이용자 의도와 무관한 화면 변화 금지)에 맞춰 팝업을 띄우지 않고 버튼 깜빡임도 멈춥니다.
     광고 클릭 주소의 gclid·gad_source·n_media·utm_medium=cpc/paid_social 등으로만 판별하고('?ad=' 같은 모호한 값은 제외), 같은 방문(세션) 동안 유지합니다. */
  var adVisit = /[?&](gclid|gbraid|wbraid|gad_source|n_media|n_query|n_ad|napm|kakao_ad)=|[?&]utm_medium=(cpc|ppc|paid|paidsearch|paid_social|paidsocial|display|keyword)(&|$)/i.test(location.search);
  try {
    if (adVisit) sessionStorage.setItem('at_ad_visit', '1');
    else adVisit = sessionStorage.getItem('at_ad_visit') === '1';
  } catch (e) {}
  if (adVisit) document.documentElement.classList.add('at-ad-visit');

  /* ---------- 추천 글: 3초 이상 읽으면 '자세히 알아보기' 팝업 ---------- */
  var pop = document.querySelector('[data-at-popup]');
  if (pop && !adVisit) {
    /* 글을 열 때마다(페이지를 볼 때마다) 한 번 뜹니다. 닫으면 그 화면에서는 다시 뜨지 않습니다. */
    var seen = false, prevFocus = null;
    var openPop = function () {
      if (seen) return; seen = true;
      prevFocus = document.activeElement;   /* 닫으면 원래 자리로 초점을 돌려줍니다 */
      pop.hidden = false; document.documentElement.classList.add('at-pop-open');
      var go = pop.querySelector('[data-pop-go]'); if (go) go.focus();
      if (window.gtag) gtag('event', 'popup_view', { post: pop.getAttribute('data-at-popup') }); try { if (window.clarity) clarity('event', 'popup_view'); } catch (e) {}
    };
    var closePop = function () {
      if (pop.hidden) return;
      pop.hidden = true; document.documentElement.classList.remove('at-pop-open');
      if (prevFocus && prevFocus.focus && document.contains(prevFocus)) { try { prevFocus.focus({ preventScroll: true }); } catch (e) { prevFocus.focus(); } }
      prevFocus = null;
    };
    pop.querySelectorAll('[data-pop-close]').forEach(function (b) { b.addEventListener('click', closePop); });
    var goBtn = pop.querySelector('[data-pop-go]');
    if (goBtn) goBtn.addEventListener('click', function () {
      try { if (window.clarity) { clarity('event', 'popup_click'); clarity('set', 'popup_click', 'yes'); } } catch (e) {}
      if (window.gtag) gtag('event', 'popup_click', { post: pop.getAttribute('data-at-popup'), transport_type: 'beacon' });
      closePop();
    });
    document.addEventListener('keydown', function (e) {
      if (pop.hidden) return;
      if (e.key === 'Escape') { e.preventDefault(); closePop(); return; }
      if (e.key !== 'Tab') return;
      /* 팝업이 열려 있는 동안 Tab 초점이 팝업 안에서만 돕니다 */
      var f = Array.prototype.filter.call(pop.querySelectorAll('a[href],button:not([disabled])'), function (el) { return el.offsetParent !== null; });
      if (!f.length) return;
      var first = f[0], lastEl = f[f.length - 1];
      if (!pop.contains(document.activeElement)) { e.preventDefault(); first.focus(); }
      else if (e.shiftKey && document.activeElement === first) { e.preventDefault(); lastEl.focus(); }
      else if (!e.shiftKey && document.activeElement === lastEl) { e.preventDefault(); first.focus(); }
    });
    /* 탭이 보이는 동안만 3초를 셉니다 (다른 탭에 가 있던 시간은 제외) */
    var shown = 0, last = Date.now();
    var tick = setInterval(function () {
      var now = Date.now();
      if (document.visibilityState === 'visible') shown += now - last;
      last = now;
      if (shown >= 3000) { clearInterval(tick); openPop(); }
    }, 500);
  }


  /* ---------- 목록 5개씩 페이지 나누기 (data-paginate) ---------- */
  document.querySelectorAll('[data-paginate]').forEach(function (list) {
    var per = +list.getAttribute('data-paginate') || 5, items = Array.prototype.slice.call(list.children);
    if (items.length <= per) return;
    var pages = Math.ceil(items.length / per), nav = document.createElement('nav');
    nav.className = 'at-pager'; nav.setAttribute('aria-label', '페이지');
    var show = function (n, scroll) {
      items.forEach(function (li, i) { li.hidden = Math.floor(i / per) !== n; });
      nav.querySelectorAll('button').forEach(function (b, i) {
        if (i === n) b.setAttribute('aria-current', 'page'); else b.removeAttribute('aria-current');
      });
      if (scroll) { var top = list.getBoundingClientRect().top + window.pageYOffset - 120; window.scrollTo({ top: top, behavior: 'smooth' }); }
    };
    for (var i = 0; i < pages; i++) {
      var b = document.createElement('button'); b.type = 'button'; b.textContent = i + 1;
      (function (n) { b.addEventListener('click', function () { show(n, true); }); })(i);
      nav.appendChild(b);
    }
    list.parentNode.insertBefore(nav, list.nextSibling);
    show(0, false);
  });

  /* ---------- 코드 복사 ---------- */
  document.querySelectorAll('[data-copy]').forEach(function (b) {
    b.addEventListener('click', function () {
      var t = document.getElementById(b.getAttribute('data-copy'));
      if (!t) return;
      var done = function () { b.textContent = '복사했습니다'; setTimeout(function () { b.textContent = '코드 복사'; }, 2000); };
      if (navigator.clipboard) navigator.clipboard.writeText(t.value).then(done, function () { t.select(); document.execCommand('copy'); done(); });
      else { t.select(); document.execCommand('copy'); done(); }
    });
  });

  /* ---------- 목록 필터 ---------- */
  var norm = function (s) { return (s || '').toLowerCase().replace(/\s+/g, ''); };
  document.querySelectorAll('[data-at-filter]').forEach(function (input) {
    var target = document.getElementById(input.getAttribute('data-at-filter'));
    if (!target) return;
    var rows = target.querySelectorAll('tbody tr:not(.at-gr)');
    var groups = target.querySelectorAll('tbody tr.at-gr');
    var empty = document.getElementById(input.getAttribute('data-at-empty'));
    input.addEventListener('input', function () {
      var q = norm(input.value), shown = 0;
      rows.forEach(function (r) {
        var hit = !q || norm(r.textContent).indexOf(q) > -1 || norm(r.getAttribute('data-k')).indexOf(q) > -1;
        r.hidden = !hit; if (hit) shown++;
      });
      groups.forEach(function (g) {
        var n = g.nextElementSibling, any = false;
        while (n && !n.classList.contains('at-gr')) { if (!n.hidden) any = true; n = n.nextElementSibling; }
        g.hidden = !any;
      });
      if (empty) empty.hidden = shown > 0;
    });
  });

  /* ---------- 사이트 검색 ---------- */
  var box = document.getElementById('at-search-results');
  if (!box) return;
  var params = new URLSearchParams(location.search);
  var q = (params.get('q') || '').trim();
  var field = document.getElementById('at-search-page-q');
  if (field) field.value = q;
  document.querySelectorAll('.at-search input[name="q"]').forEach(function (i) { i.value = q; });
  var info = document.getElementById('at-search-info');
  if (!q) { info.textContent = '찾고 싶은 계산기나 지역, 음식 이름을 입력하세요.'; return; }

  var esc = function (s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  };
  var terms = q.toLowerCase().split(/\s+/).filter(Boolean);
  var mark = function (text) {
    var out = esc(text);
    terms.forEach(function (t) {
      var re = new RegExp('(' + t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')', 'gi');
      out = out.replace(re, '<mark>$1</mark>');
    });
    return out;
  };

  fetch('/assets/search-index.json').then(function (r) { return r.json(); }).then(function (items) {
    var scored = items.map(function (it) {
      var title = it.t.toLowerCase(), body = (it.d + ' ' + it.k + ' ' + it.s).toLowerCase(), score = 0;
      terms.forEach(function (t) {
        if (title.indexOf(t) > -1) score += 10;
        else if (body.indexOf(t) > -1) score += 3;
        else score -= 100;
      });
      return { it: it, score: score };
    }).filter(function (x) { return x.score > 0; })
      .sort(function (a, b) { return b.score - a.score; });

    info.textContent = '‘' + q + '’ 검색 결과 ' + scored.length + '건';
    if (!scored.length) {
      box.innerHTML = '<li class="at-empty">일치하는 페이지가 없습니다. 지역명(예: 해운대)이나 계산기 이름(예: 퇴직금)처럼 짧게 입력해 보세요.</li>';
      return;
    }
    box.innerHTML = scored.slice(0, 60).map(function (x) {
      return '<li><span class="u">' + esc(x.it.s) + '</span><br><a href="' + esc(x.it.u) + '">' + mark(x.it.t) +
        '</a><p>' + mark(x.it.d) + '</p></li>';
    }).join('');
  }).catch(function () {
    info.textContent = '검색 색인을 불러오지 못했습니다. 잠시 후 다시 시도하거나 사이트맵을 이용하세요.';
  });
})();

/* 2026-12-07 회원 로그인(카카오): 헤더 오른쪽. 로그인 정보는 /story/ 와 같은 localStorage(at_story_auth·at_story_me)를 쓴다. */
(function(){
  try{
    var box=document.getElementById('at-auth'); if(!box) return;
    var a=JSON.parse(localStorage.getItem('at_story_auth')||'null'), me=JSON.parse(localStorage.getItem('at_story_me')||'null');
    var login=box.querySelector('.at-login');
    /* 2026-12-14 수정: 로그인 직후 원래 보던 글로 바로 돌아오면 at_story_me 가 아직 없어 헤더가 '로그인'으로 남던 문제 → 여기서 /me 로 채운다 */
    if(a && a.access_token && !(me && me.name) && (a.expires_at||0)-Date.now()/1e3>30){
      fetch('https://aroundtool-api.aroundtool.workers.dev/me',{headers:{Authorization:'Bearer '+a.access_token}})
        .then(function(r){return r.ok?r.json():null}).then(function(j){
          var u=j&&j.user; if(!u) return;
          var m=u.need_nick?{name:'닉네임 정하기',pic:u.pic}:u;
          try{localStorage.setItem('at_story_me',JSON.stringify(m))}catch(x){}
          if(m.name) drawMe(m);
        }).catch(function(){});
    }
    function drawMe(me){
      box.innerHTML='';
      var l=document.createElement('a'); l.className='at-me'; l.href='/story/?me=1'; l.setAttribute('aria-label','마이페이지 ('+me.name+')');
      var im; if(me.pic){im=document.createElement('img'); im.src=me.pic; im.alt='';} else im=document.createElement('i');
      var s=document.createElement('span'); s.textContent=me.name; l.appendChild(im); l.appendChild(s); box.appendChild(l);
    }
    if(a && me && me.name){ drawMe(me); } else if(login){
      /* 2026-12-14 구글 로그인 추가: 로그인 버튼 → 카카오·구글 고르는 창 */
      var go=function(prov){
        try{sessionStorage.setItem('story_next',location.pathname+location.search)}catch(x){}
        try{window.gtag&&gtag('event','story_login_start',{from:'header',method:prov})}catch(x){}
        location.href='https://aroundtool-api.aroundtool.workers.dev/auth/'+prov+'?to='+encodeURIComponent('https://www.aroundtool.com/story/');
      };
      login.addEventListener('click',function(e){
        e.preventDefault();
        var A='https://aroundtool-api.aroundtool.workers.dev/auth/', TO='?to='+encodeURIComponent('https://www.aroundtool.com/story/');
        var ov=document.createElement('div'); ov.className='at-lg'; ov.setAttribute('role','dialog'); ov.setAttribute('aria-modal','true'); ov.setAttribute('aria-labelledby','at-lg-t');
        ov.innerHTML='<div class="at-lg-box"><button type="button" class="at-lg-x" aria-label="닫기">×</button><b id="at-lg-t">어라운드툴 시작하기</b><p>여행 이야기 쓰기, K링크 여행기록 저장에 쓰여요</p>'+
          '<a class="at-lg-k" data-p="kakao" href="'+A+'kakao'+TO+'">카카오로 시작하기</a>'+
          '<a class="at-lg-g" data-p="google" href="'+A+'google'+TO+'"><svg viewBox="0 0 48 48" aria-hidden="true"><path fill="#EA4335" d="M24 9.5c3.5 0 6.6 1.2 9.1 3.6l6.8-6.8C35.8 2.4 30.3 0 24 0 14.6 0 6.6 5.4 2.7 13.3l7.9 6.1C12.5 13.6 17.8 9.5 24 9.5z"/><path fill="#4285F4" d="M46.5 24.5c0-1.6-.1-3.1-.4-4.5H24v9h12.7c-.6 3-2.3 5.5-4.8 7.2l7.7 6c4.5-4.2 6.9-10.3 6.9-17.7z"/><path fill="#FBBC05" d="M10.6 28.6c-.5-1.4-.8-3-.8-4.6s.3-3.2.8-4.6l-7.9-6.1C1 16.6 0 20.2 0 24s1 7.4 2.7 10.7l7.9-6.1z"/><path fill="#34A853" d="M24 48c6.5 0 11.9-2.1 15.9-5.8l-7.7-6c-2.2 1.5-5 2.3-8.2 2.3-6.2 0-11.5-4.1-13.4-9.9l-7.9 6.1C6.6 42.6 14.6 48 24 48z"/></svg>Google로 시작하기</a>'+
          '<small>만 14세 이상만 가입할 수 있어요. <a href="/privacy.html">개인정보처리방침</a></small></div>';
        var close=function(){if(ov.parentNode)ov.parentNode.removeChild(ov);document.removeEventListener('keydown',esc);try{login.focus()}catch(x){}};
        var esc=function(ev){if(ev.key==='Escape')close()};
        ov.addEventListener('click',function(ev){var t=ev.target;while(t&&t!==ov&&!(t.getAttribute&&t.getAttribute('data-p')))t=t.parentNode;
          if(t&&t!==ov){try{sessionStorage.setItem('story_next',location.pathname+location.search)}catch(x){}try{window.gtag&&gtag('event','story_login_start',{from:'header',method:t.getAttribute('data-p')})}catch(x){}return}   /* 링크(href)로 이동: 일부 휴대폰 브라우저에서 스크립트 이동이 막히는 경우 대비 */
          if(ev.target===ov||(ev.target.closest&&ev.target.closest('.at-lg-x')))close()});
        document.addEventListener('keydown',esc); document.body.appendChild(ov);
        try{ov.querySelector('.at-lg-k').focus()}catch(x){}
      });
    }
  }catch(e){}
})();

/* 2026-12-23 대표 컨펌 U7·U8 계산기 입력 돕기
   U7: 원 단위 칸 아래에 읽는 금액(1억 2,000만 원)을 보여 주고, 예시 숫자에 쉼표를 넣는다
   U8: 알림창 대신 비어 있는 칸으로 옮겨 가서 그 자리에 알려 준다 */
(function () {
  var box = document.querySelector('.at-tool, main .app');
  if (!box) return;
  var labelOf = function (el) {
    var l = el.id && document.querySelector('label[for="' + el.id + '"]');
    if (!l) l = el.closest('label');
    if (!l) { var p = el.parentElement; for (var i = 0; i < 3 && p && !l; i++, p = p.parentElement) l = p.querySelector('label,.lb'); }
    return (l ? l.textContent : el.getAttribute('aria-label') || '').replace(/\s+/g, ' ').trim();
  };
  var after = function (el, node) {           /* 칸 바로 아래에 놓는다(칸 옆에 단위가 붙은 줄이면 그 줄 아래) */
    var t = el, d = getComputedStyle(t.parentElement).display;
    if (/flex|grid/.test(d) && !t.parentElement.matches('.at-tool,.app')) t = t.parentElement;
    var n = t.nextElementSibling;
    while (n && n.matches('.at-read,.at-err')) { t = n; n = t.nextElementSibling; }
    t.insertAdjacentElement('afterend', node);
  };
  var won = function (n) {
    var o = [], u = [[1e12, '조'], [1e8, '억'], [1e4, '만']];
    n = Math.round(n);
    for (var i = 0; i < u.length; i++) { var q = Math.floor(n / u[i][0]); if (q) { o.push(q.toLocaleString() + u[i][1]); n -= q * u[i][0]; } }
    if (n) o.push(n.toLocaleString());
    return o.join(' ') + ' 원';
  };
  var fields = [].slice.call(document.querySelectorAll('.at-tool input, main .app input'));
  fields.forEach(function (el) {
    if (!/^(number|text|tel)$/.test(el.type)) return;
    var ph = el.getAttribute('placeholder') || '';
    if (/\d{5,}/.test(ph)) el.setAttribute('placeholder', ph.replace(/\d{5,}/g, function (d) { return (+d).toLocaleString(); }));
    var t = labelOf(el), un = el.parentElement.querySelector('.unit'), u = un ? un.textContent.trim() : '';
    var isWon = u ? u === '원' : /(?:^|[\s(,·])원(?=[),]|$)/.test(t) && !/만 ?원|원\/|\/원/.test(t);
    if (!isWon) return;
    var r = null;
    var show = function () {
      var n = parseFloat(String(el.value).replace(/,/g, ''));
      if (!(n >= 10000)) { if (r) r.hidden = true; return; }
      if (!r) { r = document.createElement('p'); r.className = 'at-read'; r.setAttribute('aria-live', 'polite'); after(el, r); }
      r.hidden = false; r.textContent = won(n);
    };
    el.addEventListener('input', show); el.addEventListener('change', show);
    document.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('button') && box.contains(e.target)) setTimeout(show, 0); });
    show();
  });

  var btn = null;
  document.addEventListener('click', function (e) { btn = e.target.closest ? e.target.closest('button,input[type=button],input[type=submit]') : null; }, true);
  var clear = function () { [].forEach.call(document.querySelectorAll('.at-err'), function (x) { x.remove(); }); [].forEach.call(document.querySelectorAll('.at-bad'), function (x) { x.classList.remove('at-bad'); x.removeAttribute('aria-invalid'); }); };
  var keys = function (t) { return (t.replace(/\(.*?\)/g, ' ').match(/[가-힣A-Za-z0-9]{1,}/g) || []).filter(function (w) { return w.length > 1 || /[키팁]/.test(w); }); };
  var sys = window.alert;
  window.alert = function (msg) {
    msg = String(msg || '');
    try {
      clear();
      var area = (btn && btn.closest('.at-tool, .app')) || box;
      var fs = [].filter.call(area.querySelectorAll('input,textarea,select'), function (x) { return !/^(checkbox|radio|hidden|button|submit|file)$/.test(x.type) && x.offsetWidth; });
      var hit = function (x) { return keys(labelOf(x)).some(function (w) { return msg.indexOf(w) >= 0; }); };
      var must = function (x) { return !/없으면|비워|선택/.test(labelOf(x) + (x.placeholder || '')); };
      var empty = fs.filter(function (x) { return !String(x.value).trim(); });
      var el = empty.filter(function (x) { return must(x) && hit(x); })[0] || empty.filter(must)[0] || empty.filter(hit)[0] ||
        fs.filter(function (x) { return hit(x) && !(parseFloat(x.value) > 0) && x.tagName !== 'SELECT'; })[0];
      var isEmpty = el && !String(el.value).trim();
      if (!el) el = fs.filter(hit)[0];
      var p = document.createElement('p'); p.className = 'at-err'; p.setAttribute('role', 'alert');
      p.textContent = isEmpty && empty.filter(must).length > 1 ? '이 칸부터 채워 주세요.' : isEmpty ? '이 칸을 채워 주세요.' : msg;
      if (el) {
        after(el, p); el.classList.add('at-bad'); el.setAttribute('aria-invalid', 'true');
        var y = el.getBoundingClientRect(); if (y.top < 120 || y.bottom > innerHeight - 80) scrollBy({ top: y.top - innerHeight / 3, behavior: 'smooth' });
        try { el.focus({ preventScroll: true }); } catch (x) { el.focus(); }
        var off = function () { p.remove(); el.classList.remove('at-bad'); el.removeAttribute('aria-invalid'); el.removeEventListener('input', off); el.removeEventListener('change', off); };
        el.addEventListener('input', off); el.addEventListener('change', off);
      } else if (btn) { btn.insertAdjacentElement('afterend', p); }
      else sys.call(window, msg);
    } catch (x) { sys.call(window, msg); }
  };
})();
