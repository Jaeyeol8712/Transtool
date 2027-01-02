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
    /* 2026-12-26 대표: 주요 이벤트(cta_click)는 브랜드커넥트로 넘어가는 클릭만. 우리 글로 가는 홈·글 속 카드는 inner_click */
    var ev = /^https:\/\/([a-z-]+\.)?(gw-)?brandconnect\.naver\.com\//.test(a.getAttribute('data-web') || a.href) ? 'cta_click' : 'inner_click';
    if (window.gtag) gtag('event', ev, p); try { if (window.clarity) { clarity('event', ev); if (ev === 'cta_click') clarity('set', 'cta_click', 'yes'); } } catch (e) {}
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
    /* data-at-when="half" 인 글은 3초가 지나고 글을 절반쯤 내려 읽었을 때 띄웁니다 */
    var half = pop.getAttribute('data-at-when') === 'half', art = document.querySelector('main article');
    var ready = function () { if (!half || !art) return true; var r = art.getBoundingClientRect(); return window.innerHeight - r.top >= r.height / 2; };
    var shown = 0, last = Date.now();
    var tick = setInterval(function () {
      var now = Date.now();
      if (document.visibilityState === 'visible') shown += now - last;
      last = now;
      if (shown >= 3000 && ready()) { clearInterval(tick); openPop(); }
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
  if (box.matches('.cu')) { var ui = document.createElement('script'); ui.src = '/assets/calc-ui.js?v=1230b'; ui.async = true; document.head.appendChild(ui); }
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
  /* 2026-12-29 E25: 원·만 원 칸에 '3억 5천'처럼 적어도 계산한다. 화면에는 적은 그대로 두고, 계산식이 값을 읽을 때 숫자로 바꿔 준다(쉼표도 뺀다) */
  var MU = { '조': 1e12, '억': 1e8, '만': 1e4 }, SU = { '천': 1e3, '백': 100, '십': 10 };
  var money = function (t, man, big) {       /* 적은 글자 → 원. 숫자로 볼 수 없으면 null */
    t = String(t).replace(/[\s,]|원$/g, ''); if (!/[조억만천백십]/.test(t)) return null; if (/[^\d.조억만천백십]/.test(t) || !/\d/.test(t)) return null;
    var sum = 0, last = 0, m, re = /([\d.천백십]*)([조억만]?)/g, sub = function (s) { var v = 0, n, r = /(\d+(?:\.\d+)?)?([천백십]?)/g; while ((n = r.exec(s)) && n[0]) v += (n[1] ? parseFloat(n[1]) : 1) * (SU[n[2]] || 1); return v; };
    while ((m = re.exec(t)) && m[0]) { var v = sub(m[1]); if (m[2]) { sum += (m[1] ? v : 1) * MU[m[2]]; last = MU[m[2]]; } else if (m[1]) { sum += v * (last === 1e12 ? 1e8 : last === 1e8 ? 1e4 : last ? 1 : man || big ? 1e4 : 1); last = 1; } }
    return isFinite(sum) ? sum : null; };
  var proto = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value');
  var speak = function (el, man) {
    if (el.type !== 'number' || !proto || el.readOnly || el.dataset.uk) return; var ph = parseFloat(String(el.getAttribute('placeholder') || proto.get.call(el) || '').replace(/[^\d.]/g, '')) || 0, big = !man && ph >= 1e7, v0 = proto.get.call(el); el.dataset.uk = 1;
    el.type = 'text'; el.setAttribute('inputmode', 'decimal'); el.setAttribute('autocomplete', 'off'); proto.set.call(el, v0);
    Object.defineProperty(el, 'value', { configurable: true, enumerable: true, get: function () { var t = proto.get.call(el), n = money(t, man, big); return n === null ? t.replace(/(\d),(?=\d)/g, '$1').trim() : String(Math.round(n / (man ? 1e4 : 1) * 1e4) / 1e4); }, set: function (v) { proto.set.call(el, v); } });
    var row = null, thumb = window.matchMedia && matchMedia('(pointer:coarse)').matches; el.addEventListener('focus', function () { if (!thumb) return; if (!row) { row = document.createElement('div'); row.className = 'at-uk'; row.setAttribute('role', 'group'); row.setAttribute('aria-label', '단위 넣기'); ['억', '천', '백', '만'].forEach(function (u) { var b = document.createElement('button'); b.type = 'button'; b.textContent = u; row.appendChild(b); }); var d = document.createElement('button'); d.type = 'button'; d.className = 'd'; d.textContent = '지우기'; row.appendChild(d);
        row.addEventListener('pointerdown', function (e) { e.preventDefault(); }); row.addEventListener('mousedown', function (e) { e.preventDefault(); });
        row.addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return; e.stopPropagation(); var t = proto.get.call(el); if (b.className === 'd') t = ''; else { if (!/\d\s*$/.test(t) && !(/천$|백$/.test(t.trim()) && b.textContent === '만')) return; t = t.replace(/\s+$/, '') + b.textContent + (/억|만/.test(b.textContent) ? ' ' : ''); } proto.set.call(el, t); el.dispatchEvent(new Event('input', { bubbles: true })); if (typeof again === 'function') again({ isTrusted: true, target: el }); el.focus({ preventScroll: true }); try { el.setSelectionRange(t.length, t.length); } catch (x) {} });
        after(el, row); } row.hidden = false; });
    el.addEventListener('blur', function () { if (row) setTimeout(function () { if (document.activeElement !== el) row.hidden = true; }, 400);   /* 바로 숨기면 아래 단추가 움직여 누름이 빗나간다 */
      var t = proto.get.call(el), n = money(t, man, big); if (n !== null || /^\d[\d,]*$/.test(t.trim())) { var q = n !== null ? n / (man ? 1e4 : 1) : parseFloat(t.replace(/,/g, '')); if (isFinite(q) && Math.round(q) === q) proto.set.call(el, q.toLocaleString()); } });
  };
  var fields = [].slice.call(document.querySelectorAll('.at-tool input, main .app input'));
  fields.forEach(function (el) {
    if (!/^(number|text|tel)$/.test(el.type)) return;
    var ph = el.getAttribute('placeholder') || '';
    if (/\d{5,}/.test(ph)) el.setAttribute('placeholder', ph.replace(/\d{5,}/g, function (d) { return (+d).toLocaleString(); }));
    var t = labelOf(el), un = el.parentElement.querySelector('.unit'), u = un ? un.textContent.trim() : '';
    if (!un && el.type !== 'checkbox' && el.offsetWidth > 130) {   /* 2026-12-24 E8: 단위를 칸 안에 크게 */
      if (/만 ?원/.test(t)) el.classList.add('at-u-man'); else if (/(?:^|[\s(,·])원(?=[),]|$)/.test(t)) el.classList.add('at-u-won');
    }
    var isWon = u ? u === '원' : /(?:^|[\s(,·])원(?=[),]|$)/.test(t) && !/만 ?원|원\/|\/원/.test(t), isMan = u ? /^만 ?원$/.test(u) : /만 ?원/.test(t) && !/만 ?원\//.test(t);
    if (isWon || isMan) speak(el, isMan);
    if (!isWon && !isMan) return;
    var r = null;
    var show = function () {
      var n = parseFloat(String(el.value).replace(/,/g, ''));
      if (isMan) n *= 1e4;
      if (!(n >= (isMan ? 1e7 : 10000))) { if (r) r.hidden = true; return; }
      if (!r) { r = document.createElement('p'); r.className = 'at-read'; r.setAttribute('aria-live', 'polite'); after(el, r); }
      r.hidden = false; r.textContent = won(n);
    };
    el.addEventListener('input', show); el.addEventListener('change', show);
    document.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('button') && box.contains(e.target)) setTimeout(show, 0); });
    show();
  });

  /* 2026-12-24 E9: 고르는 자리에 어려운 말 풀이 한 줄. 문자열은 칸 아래, 묶음은 고른 것에 따라 바뀐다 */
  var pg = location.pathname.replace(/^\/|\.html$/g, ''), TIP = {
    loan_calculator: { principal: '빌리는 돈', method: { equal_payment: '매달 내는 돈(원금+이자)이 같아요', equal_principal: '원금을 똑같이 나눠 갚아 매달 내는 돈이 줄어요', lump_sum: '매달 이자만 내고 끝나는 날 원금을 한 번에 갚아요' } },
    loan_refinance_calculator: { lrF: '정한 날보다 먼저 갚을 때 내는 수수료' },
    jeonse_loan_interest_calculator: { jlA: '전세 보증금 가운데 은행에서 빌리는 돈' },
    prepayment_penalty_calculator: { amount: '정한 날보다 먼저 갚는 돈' },
    dsr_calculator: { oldLoan: '1년 동안 갚는 원금과 이자를 더한 돈', newLoan: '1년 동안 갚을 원금과 이자를 더한 돈' },
    ltv_calculator: { priorDebt: '이 집에 먼저 잡혀 있는 빚과 세입자 보증금' },
    car_installment_calculator: { ciD: '살 때 먼저 내는 돈' },
    deposit_interest_calculator: { diT: { '단리': '처음 넣은 돈에만 이자가 붙어요', '월복리': '매달 붙은 이자에도 이자가 붙어요' } },
    jeonwolse_conversion_calculator: { jwRate: '보증금을 월세로 바꿀 때 쓰는 1년 비율' },
    four_insurance_calculator: { fiPay: '세금을 떼기 전 월급에서 식대 같은 비과세를 뺀 돈' },
    freelancer_tax_calculator: { preTax: '돈을 받을 때 미리 떼인 세금', expRate: '번 돈에서 쓴 돈으로 인정해 주는 비율' },
    property_tax_calculator: { ptPrice: '나라에서 매기는 집값. 실제 사고파는 값과 달라요' },
    comprehensive_property_tax_calculator: { cpPrice: '나라에서 매기는 집값. 실제 사고파는 값과 달라요' },
    capital_gains_tax_calculator: { cgExp: '집을 사고팔 때 쓴 돈으로 인정되는 비용' },
    vat_calculator: { vtMode: { 0: '부가세 10%가 빠진 금액을 넣어요', 1: '부가세 10%가 들어 있는 금액을 넣어요' } },
    monthly_rent_tax_credit_calculator: { mrPay: '1년 급여에서 비과세를 뺀 돈' }, medical_expense_tax_credit_calculator: { mePay: '1년 급여에서 비과세를 뺀 돈' }, pension_savings_tax_credit_calculator: { psPay: '1년 급여에서 비과세를 뺀 돈' }
  }[pg] || {};
  Object.keys(TIP).forEach(function (id) {
    var el = document.getElementById(id), v = TIP[id]; if (!el) return;
    var p = document.createElement('p'); p.className = 'at-tip'; p.id = 'tip-' + id; after(el, p); el.setAttribute('aria-describedby', p.id);
    if (typeof v === 'string') { p.textContent = v; return; }
    var set = function () { var o = el.options[el.selectedIndex]; p.textContent = v[el.value] || (o && v[o.textContent.trim()]) || v[el.selectedIndex] || ''; };
    el.addEventListener('change', set); set();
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

  /* 2026-12-23 대표 컨펌 E1~E6 계산기 더 편하게
     E1 자판 '완료·이동'으로 계산 / E2 한 번 계산한 뒤에는 고치는 대로 결과가 바뀜 / E3 결과 복사·보내기
     E4 넣은 값을 이 기기에만 기억(at_calc) / E6 최근 쓴 계산기(at_recent) */
  var app = box.matches('.app'), tail = null, ran = [], quiet = false, fail = false, made = false;
  var res = !app && box.querySelector(':scope > .result, .cu-d > .result');
  if (res) { var wrap = document.createElement('div'); wrap.className = 'at-out'; res.parentNode.insertBefore(wrap, res); wrap.appendChild(res); }
  var name = ((document.querySelector('h1') || {}).textContent || '').trim();
  var store = { get: function (k) { try { return JSON.parse(localStorage.getItem(k) || 'null'); } catch (e) { return null; } }, set: function (k, v) { try { if (v) localStorage.setItem(k, JSON.stringify(v)); else localStorage.removeItem(k); } catch (e) {} } };
  var seen = function (x) { return x.getClientRects().length > 0; };
  var btns = app ? [] : [].filter.call(box.querySelectorAll('button'), function (b) { return !b.closest('.cu-k,.cu-s') && !/추가|복사|다운로드|기준|지우|자동(?!차)|→|^[−+-]$/.test(b.textContent.trim()); });
  var btnFor = function (el) { var a = btns.filter(function (b) { return seen(b) && (el.compareDocumentPosition(b) & 4); }); return a[0] || btns.filter(seen).pop() || null; };
  var out = function () {                    /* 결과가 나오는 곳 */
    var r = app ? box.querySelector('.col-r .card') : box.querySelector('.result');
    if (r) return seen(r) && r.textContent.trim() ? [r] : [];
    return [].filter.call(box.querySelectorAll('[id^=res],.stats,.sets'), function (x) { return seen(x) && /\d/.test(x.textContent); });
  };
  /* 저절로 기억하는 일은 개인정보처리방침에 알린 날(2026-12-30)부터. 건강·생년월일을 넣는 계산기는 기억하지 않는다 */
  var KEEP = Date.now() >= Date.UTC(2026, 11, 29, 15), PRIV = /bmi|bmr|calorie|body_fat|water_intake|due_date|pregnan|ovulation|sleep|blood|protein|caffeine|alcohol|age_calc|age_diff|birth|baby|child|vaccin|smok|height|fortune|tojeong|lotto|qr_|password|heart|period/.test(location.pathname) || /생년|생일|출생|태어난/.test([].map.call(box.querySelectorAll('label,.lb,legend'), function (l) { return l.textContent; }).join(' '));
  var remember = function () {
    if (!name || !KEEP) return;
    var a = (store.get('at_recent') || []).filter(function (x) { return x.u !== location.pathname; });
    a.unshift({ u: location.pathname, n: name }); store.set('at_recent', a.slice(0, 3));
  };
  var lines = function () {
    var L = []; out().forEach(function (r) { L = L.concat(r.innerText.split('\n')); });
    L = L.map(function (x) { return x.replace(/\t+/g, ' ').trim(); }).filter(function (x) { return x && !/^(결과 복사|보내기|처음부터)$/.test(x); });
    var o = [];
    for (var i = 0; i < L.length && o.length < 14; i++) {
      var n = L[i + 1];
      if (n && !/^[약−+\-–]?\s*[\d₩$¥€]/.test(L[i]) && /^[약−+\-–]{0,2}\s*[\d₩$¥€]/.test(n) && L[i].length < 40) { o.push(L[i] + ': ' + n); i++; } else o.push(L[i]);
    }
    return o.join('\n');
  };
  var given = function () {                  /* 넣은 값 한 줄 */
    var o = [].filter.call(box.querySelectorAll('input,select'), function (x) { return seen(x) && x.value && !x.closest('.cp') && !/^(checkbox|radio|button|submit|file)$/.test(x.type); }).map(function (x) {
      var t = labelOf(x), m = t.match(/\(([^()\d]{1,4})\)\s*$/), u = m ? m[1].replace(/^연 /, '') : ((x.parentElement.querySelector('.unit') || {}).textContent || '').trim(), n = parseFloat(x.value);
      if (!t || t.length > 24) return '';
      if (x.tagName === 'SELECT') return t.replace(/\s*\([^()]*\)\s*$/, '') + ' ' + x.options[x.selectedIndex].text.trim();
      return t.replace(/\s*\([^()]*\)\s*$/, '') + ' ' + (u === '원' && n >= 1e4 ? won(n) : (x.type === 'number' || (x.dataset.uk && isFinite(n)) ? n.toLocaleString() : x.value) + u);
    }).filter(Boolean);
    return o.length && o.length < 8 ? '넣은 값: ' + o.join(', ') + '\n' : '';
  };
  var bar = function () {
    if (tail || !out().length || /qr_generator|spell_checker|spacing_checker/.test(location.pathname)) return;
    tail = document.createElement('div'); tail.className = 'at-cbar';
    var add = function (t, f) { var b = document.createElement('button'); b.type = 'button'; b.textContent = t; b.addEventListener('click', f); tail.appendChild(b); return b; };
    var url = location.origin + location.pathname, text = function () { return name + '\n' + given() + lines(); };
    var c = add('결과 복사', function () {
      var t = text() + '\n' + url, ok = function () { c.textContent = '복사했어요'; setTimeout(function () { c.textContent = '결과 복사'; }, 1800); };
      var old = function () { var x = document.createElement('textarea'); x.value = t; x.style.cssText = 'position:fixed;opacity:0'; document.body.appendChild(x); x.select(); try { document.execCommand('copy'); } catch (e) {} x.remove(); ok(); };
      if (navigator.clipboard) navigator.clipboard.writeText(t).then(ok, old); else old();
      if (window.gtag) gtag('event', 'calc_copy', { calc: location.pathname });
    });
    /* 2026-12-28 E15 넣은 값까지 보내기: 값은 주소의 # 뒤에만 둔다(서버로 가지 않고 검색 주소도 늘지 않는다). 건강·생년월일 계산기는 뺀다 */
    var full = function () { var v = pack(); return v ? url + '#v=' + v : url; };
    if (!navigator.share && !PRIV && box.querySelector('input,select')) { var lk = add('값 담긴 링크 복사', function () { var t = full(); (navigator.clipboard ? navigator.clipboard.writeText(t) : Promise.reject()).then(function () { lk.textContent = '복사했어요'; setTimeout(function () { lk.textContent = '값 담긴 링크 복사'; }, 1800); }, function () { prompt('링크', t); }); if (window.gtag) gtag('event', 'calc_link', { calc: location.pathname }); }); }
    /* 2026-12-28 E16 계산한 여행비를 K링크 내 여행 경비로 */
    if (TRIP && cost()) add('내 여행 경비에 담기', function () { var c = cost(); if (window.gtag) gtag('event', 'calc_to_klink', { calc: location.pathname }); location.href = '/klink/#exp:' + c[1] + ':' + c[0] + ':' + encodeURIComponent(name.replace(/ ?계산기.*$/, '').slice(0, 30)); });
    if (navigator.share) add('보내기', function () { navigator.share({ title: name, text: text(), url: full() }).catch(function () {}); if (window.gtag) gtag('event', 'calc_share', { calc: location.pathname }); });
    if (box.querySelector('input,select')) add('처음부터', reset);
    if (!PRIV && box.querySelector('input,select')) { var nt = document.createElement('small'); nt.textContent = '보내는 링크에는 넣은 값이 담겨요'; tail.appendChild(nt); }
    var r = out().pop(); if (app) r.appendChild(tail); else if (box.querySelector('.cu-f')) box.appendChild(tail); else r.insertAdjacentElement('afterend', tail);
    /* 2026-12-28 E17~E19 그림·견주기·거꾸로: 처음 계산한 뒤에만 받는다 */
    if (!PRIV && !/\/embed\//.test(location.pathname) && box.querySelector('input,select')) { var cs = document.createElement('script'); cs.src = '/assets/calc-plus.js?v=1229b'; cs.async = true; cs.onload = function () { try { window.atCalcPlus({ box: box, tail: tail, out: out, lines: lines, press: press, btns: btns.filter(seen), labelOf: labelOf, app: app, given: given, cost: TRIP && /budget|travel|trip/.test(location.pathname) && !/cash_amount|budget_left/.test(location.pathname) ? cost : null }); } catch (e) { console.error(e); } }; document.head.appendChild(cs); }
  };
  /* 2026-12-28 C10: 아주 큰 값을 넣으면 'NaN원·∞원'이 나오던 것 — 결과를 가리고 이유를 알려 준다 */
  var huge = function () { var bad = /NaN|Infinity|∞/.test(out().map(function (r) { return r.textContent; }).join(' ')), p = box.querySelector('.at-huge'); if (!bad) { if (p) p.remove(); [].forEach.call(box.querySelectorAll('.at-hide'), function (r) { r.classList.remove('at-hide'); }); return false; }
    out().forEach(function (r) { r.classList.add('at-hide'); }); if (!p) { p = document.createElement('p'); p.className = 'at-err at-huge'; p.setAttribute('role', 'alert'); p.textContent = '계산할 수 없는 값이에요. 넣은 숫자가 너무 크지 않은지 봐 주세요'; (btns[0] || box.lastElementChild).insertAdjacentElement('afterend', p); } return true; };
  var press = function (b) {                 /* 화면을 움직이거나 알림을 띄우지 않고 다시 계산 */
    quiet = true; fail = false;
    var sv = Element.prototype.scrollIntoView; Element.prototype.scrollIntoView = function () {};
    try { b.click(); } catch (e) { fail = true; }
    Element.prototype.scrollIntoView = sv; quiet = false; [].forEach.call(box.querySelectorAll('.at-hide'), function (r) { r.classList.remove('at-hide'); }); huge();
    out().forEach(function (r) { r.classList.toggle('at-old', fail); });
  };
  var loud = window.alert;
  window.alert = function (m) { if (quiet) { fail = true; return; } fail = true; loud(m); };
  box.addEventListener('click', function () { if (!quiet) fail = false; }, true);
  box.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('button');
    if (!b || quiet || btns.indexOf(b) < 0) return;
    setTimeout(function () {
      [].forEach.call(box.querySelectorAll('.at-hide'), function (r) { r.classList.remove('at-hide'); });
      if (fail || !out().length) return;
      if (huge()) { if (ran.indexOf(b) < 0) ran.push(b); return; }
      if (ran.indexOf(b) < 0) ran.push(b); out().forEach(function (r) { r.classList.remove('at-old'); });
      if (!made) { made = true; remember(); }
      bar();
      var q = out().pop().getBoundingClientRect(); if (q.top > innerHeight - 120 || q.top < 60) scrollBy({ top: q.top - innerHeight / 3, behavior: 'smooth' });
    }, 60);
  });
  var tm = 0;
  var again = function (e) {
    if (quiet || !(e.isTrusted || e.cu)) return;
    clearTimeout(tm);
    if (app || !btns.length) { if (!made) { made = true; remember(); } tm = setTimeout(bar, 300); }
    else if (ran.indexOf(btnFor(e.target)) >= 0 && !/lotto/.test(location.pathname)) { var b = btnFor(e.target); tm = setTimeout(function () { press(b); }, 350); }
    /* 2026-12-30 새 계산기: 칸을 다 채우면 단추를 누르지 않아도 계산한다 */
    else if (box.matches('.cu:not(.cu-x)') && btns.filter(seen).length === 1 && ran.indexOf(btns.filter(seen)[0]) < 0 && ![].some.call(box.querySelectorAll('.cu-f input'), function (x) { return seen(x) && !/^(checkbox|radio)$/.test(x.type) && !String(x.value).trim(); })) tm = setTimeout(function () { var b = btns.filter(seen)[0]; press(b); if (fail || !out().length || huge()) { fail = false; return; } ran.push(b); if (!made) { made = true; remember(); } bar(); if (window.gtag) gtag('event', 'calc_live', { calc: location.pathname }); }, 500);
    save(e.target);
  };
  box.addEventListener('input', again); box.addEventListener('change', again);
  if (app) box.addEventListener('click', function (e) { if (e.isTrusted && e.target.closest('.col-l button')) again({ isTrusted: true, target: e.target }); });

  /* 2026-12-24 대표 확정 E11(시안 1): 긴 계산기는 결과가 화면 아래에 있는 동안 합계를 화면 아래에 붙여 보여 준다. 휴대폰·태블릿만 */
  (function () {
    var el = null, wait = 0;
    var man = function (t) { return t.replace(/(\d[\d,]*)원/g, function (m, n) { n = +n.replace(/,/g, ''); return n >= 1e5 ? Math.round(n / 1e4).toLocaleString() + '만원' : m; }); };
    var sum = function () {                  /* [작은 글자, 큰 글자] */
      var r = out()[0]; if (!r || r.classList.contains('at-old')) return null;
      var n = r.querySelector('.total-num');
      if (n) { var cap = (r.querySelector('h2 .n') || {}).textContent || '', lab = (r.querySelector('.total-lab') || {}).textContent || '', v = n.textContent.trim().replace(/\s+/g, ' '), rg = /~/.test(v); if (rg) v = '약 ' + man(v).replace(/만원 ?~ ?/, '만~'); return /[1-9]/.test(v) ? [[cap.split(' · ')[0].replace(/박(\d)/, '박 $1'), lab.replace(/당$/, '')].filter(Boolean).join(' · '), v] : null; }
      var L = r.innerText.split('\n').map(function (x) { return x.trim(); }).filter(Boolean);
      if (L.length < 2 || L[0].length > 30 || L[1].length > 60 || !/[1-9]/.test(L[1])) return null;
      return [L[0].replace(/\s*\([^()]*\)$/, ''), L[1].replace(/\s*\(.*$/, '')];
    };
    var draw = function () {
      wait = 0;
      var r = innerWidth < 980 && out()[0], q = r && r.getBoundingClientRect(), b = box.getBoundingClientRect(), x = null;
      if (r && q.top - b.top > 900 && q.top > innerHeight - 40 && b.top < innerHeight * .6) x = sum();
      else if (r && box.querySelector('.cu-f') && q.bottom < 60 && b.bottom > innerHeight * .8 && !box.matches('.cu-n')) x = sum();   /* 새 계산기는 결과가 맨 위라, 아래 칸을 고칠 때 띠로 보여 준다 */
      if (!x) { if (el) el.hidden = true; return; }
      if (!el) {
        el = document.createElement('div'); el.className = 'at-sum'; el.innerHTML = '<p><small></small><b></b></p><button type="button">내역 보기</button>'; document.body.appendChild(el);
        el.lastChild.addEventListener('click', function () { var o = out()[0]; if (!o) return; scrollBy({ top: o.getBoundingClientRect().top - 76, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); if (window.gtag) gtag('event', 'calc_sum', { calc: location.pathname }); });
      }
      var sm = el.querySelector('small'), bb = el.querySelector('b');
      if (sm.textContent !== x[0]) sm.textContent = x[0]; if (bb.textContent !== x[1]) bb.textContent = x[1]; el.hidden = false;
    };
    var ask = function () { if (!wait) wait = requestAnimationFrame(draw); };
    addEventListener('scroll', ask, { passive: true }); addEventListener('resize', ask);
    if (window.MutationObserver) new MutationObserver(ask).observe(box, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ['class', 'hidden', 'style'] });
    ask();
  })();

  var typed = function (x) { return x.tagName === 'INPUT' && !/^(checkbox|radio|button|submit|file|range|color|hidden)$/.test(x.type); };
  var nextEmpty = function (el) {
    var a = [].filter.call(box.querySelectorAll('input'), function (x) { return typed(x) && seen(x); }), b = btnFor(el);
    return a.slice(a.indexOf(el) + 1).filter(function (x) { return !x.value && !/없으면|비워|선택/.test(labelOf(x) + (x.placeholder || '')) && (!b || (x.compareDocumentPosition(b) & 4)); })[0];
  };
  box.addEventListener('focusin', function (e) { if (typed(e.target)) e.target.setAttribute('enterkeyhint', nextEmpty(e.target) ? 'next' : 'done'); });
  box.addEventListener('keydown', function (e) {
    if (e.key !== 'Enter' || e.isComposing || !typed(e.target) || e.defaultPrevented) return;
    var el = e.target, n = nextEmpty(el), b = btnFor(el);
    e.preventDefault();
    if (n) { n.focus(); return; }
    el.blur();
    if (b) b.click();
    else { var r = out()[0]; if (r) { var q = r.getBoundingClientRect(); if (q.top > innerHeight - 120) scrollBy({ top: q.top - innerHeight / 3, behavior: 'smooth' }); } }
  });

  /* E4: 고친 칸만 기억한다. 환율·요율처럼 사이트가 바꾸는 값과 오늘 날짜가 저절로 들어가는 칸은 뺀다 */
  var key = 'at_calc', all = store.get(key) || {}, mine = all[location.pathname] || {}, first = {}, day = Math.floor(Date.now() / 864e5);
  var can = function (x) { return x.id && x.matches('input,select') && !/^(file|button|submit|hidden|password)$/.test(x.type) && !/환율|요율|세율|기준 ?연도/.test(labelOf(x)) && !(/^(date|month|time)$/.test(x.type) && first[x.id]); };
  var groups = app ? [].filter.call(box.querySelectorAll('.seg[id],.modes[id],.segs[id]'), function (g) { return !/^(yr|year)$/.test(g.id); }) : [];
  var steps = app ? [].slice.call(box.querySelectorAll('.stepper')) : [];
  var num = function (st) { return parseInt((st.querySelector('.v,[id$=-v]') || st).textContent.replace(/[^\d]/g, ''), 10) || 0; };
  [].forEach.call(box.querySelectorAll('input,select'), function (x) { if (x.id) first[x.id] = x.type === 'checkbox' || x.type === 'radio' ? x.checked : x.value; });
  var base = steps.map(num), seg0 = groups.map(function (g) { return [].indexOf.call(g.children, g.querySelector('.on')); });
  var used = {};
  var save = function (t) {
    if (!KEEP || PRIV) return;
    if (t && t.id && t.matches('input,select')) used[t.id] = 1;
    clearTimeout(save.t); save.t = setTimeout(function () {
      var v = {}, k = 0;
      [].forEach.call(box.querySelectorAll('input,select'), function (x) {
        if (!can(x) || !(used[x.id] || (mine.v && x.id in mine.v))) return;
        var c = x.type === 'checkbox' || x.type === 'radio' ? x.checked : x.value;
        if (c !== first[x.id]) { v[x.id] = [c, first[x.id]]; k++; }
      });
      var g = groups.map(function (q) { return [].indexOf.call(q.children, q.querySelector('.on')); }), st = steps.map(num);
      if (g.join() !== seg0.join() || st.join() !== base.join()) k++;
      var a = store.get(key) || {};
      if (k) a[location.pathname] = { v: v, g: g, s: st, d: day }; else delete a[location.pathname];
      var ks = Object.keys(a).sort(function (x, y) { return a[y].d - a[x].d; });
      ks.forEach(function (x, i) { if (i > 29 || day - a[x].d > 90) delete a[x]; });
      store.set(key, Object.keys(a).length ? a : null);
    }, 500);
  };
  var reset = function () { clearTimeout(save.t); var a = store.get(key) || {}; delete a[location.pathname]; store.set(key, Object.keys(a).length ? a : null); used = {}; mine = {}; try { history.scrollRestoration = 'manual'; } catch (e) {} scrollTo(0, 0); location.reload(); };
  /* 2026-12-28 E15·E16 */
  var TRIP = /여행/.test((document.querySelector('.at-crumb') || {}).textContent || '') && !/\/embed\/|_vs_|compare|domestic_trip_cost|jr_pass/.test(location.pathname);   /* 둘을 견주는 계산기는 어느 쪽을 담을지 몰라 뺀다 */
  var cost = function () {
    var L = lines().split('\n').filter(function (x) { return !/1인|하루|1박|1km|당 |남는|차이|환율|절약/.test(x.split(':')[0]); }), T = L.filter(function (x) { return /합계|총|전체|비용|경비|요금|금액/.test(x.split(':')[0]); }).concat(L), m = null;
    for (var i = 0; i < T.length && !m; i++) { var a = T[i].match(/(\d[\d,]*)\s*(만\s*)?원?\s*~\s*(\d[\d,]*)\s*(만\s*)?원/), b = T[i].match(/(\d[\d,]*)\s*(만\s*)?원/), n = function (x, u) { return +x.replace(/,/g, '') * (u ? 1e4 : 1); }; if (a) m = Math.round((n(a[1], a[2] || a[4]) + n(a[3], a[4])) / 2); else if (b) m = n(b[1], b[2]); if (m && (m < 100 || m > 1e8)) m = null; }
    var p = location.pathname; return m ? [Math.round(m), /ticket|admission|fee_|_fee/.test(p) ? 'ticket' : /toll|fuel|rent|ktx|jr_pass|taxi|flight|train|drive/.test(p) ? 'move' : /hotel|accommodation|lodging/.test(p) ? 'stay' : /food|meal|restaurant/.test(p) ? 'food' : 'etc'] : null;
  };
  var pack = function () {
    var v = {}, g = groups.map(function (q) { return [].indexOf.call(q.children, q.querySelector('.on')); }), st = steps.map(num), k = 0;
    [].forEach.call(box.querySelectorAll('input,select'), function (x) { if (!x.id || !seen(x) || x.closest('.cp') || /^(file|button|submit|hidden|password)$/.test(x.type)) return; var c = x.type === 'checkbox' || x.type === 'radio' ? x.checked : x.value; if (c !== first[x.id] && String(c).length < 40) { v[x.id] = c; k++; } });
    if (g.join() === seg0.join()) g = 0; if (st.join() === base.join()) st = 0; if (!k && !g && !st) return '';
    var j = JSON.stringify([v, g, st]); return j.length > 900 ? '' : btoa(unescape(encodeURIComponent(j))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  };
  var got = null; if (!PRIV) try { var hv = /^#v=([\w-]{4,1400})$/.exec(location.hash); if (hv) got = JSON.parse(decodeURIComponent(escape(atob(hv[1].replace(/-/g, '+').replace(/_/g, '/'))))); } catch (e) { got = null; }
  if (got && got[0] && typeof got[0] === 'object') {
    if (Array.isArray(got[1]) && got[1].length === groups.length) groups.forEach(function (g, i) { var b = g.children[got[1][i]]; if (b && got[1][i] !== seg0[i]) b.click(); });
    if (Array.isArray(got[2]) && got[2].length === steps.length) steps.forEach(function (st, i) { var d = got[2][i] - base[i], b = st.querySelectorAll('button'); if (b.length === 2) for (var n = 0; n < Math.min(30, Math.abs(d)); n++) b[d > 0 ? 1 : 0].click(); });
    Object.keys(got[0]).slice(0, 60).forEach(function (id) { var x = document.getElementById(id), v = got[0][id]; if (!x || !box.contains(x) || !x.matches('input,select')) return; if (x.type === 'checkbox' || x.type === 'radio') x.checked = v === true; else x.value = String(v).slice(0, 40); x.dispatchEvent(new Event('input', { bubbles: true })); x.dispatchEvent(new Event('change', { bubbles: true })); });
    mine = {}; var gn = document.createElement('p'); gn.className = 'at-prev'; gn.innerHTML = '받은 값으로 계산했어요 <button type="button">내 값으로 새로 하기</button>'; gn.querySelector('button').addEventListener('click', function () { history.replaceState(null, '', location.pathname); reset(); });
    (box.querySelector(app ? '.col-l .card' : '.cu-f') || box).insertAdjacentElement('afterbegin', gn);
    setTimeout(function () { var b = btns.filter(seen)[0]; if (b) { press(b); if (!fail && out().length) { if (ran.indexOf(b) < 0) ran.push(b); bar(); } } else bar(); }, 60);
  }
  if (KEEP && !PRIV && mine.d && day - mine.d <= 90) {
    var hit = 0;
    if (mine.g && mine.g.length === groups.length) groups.forEach(function (g, i) { var b = g.children[mine.g[i]]; if (b && mine.g[i] !== seg0[i]) { b.click(); hit++; } });
    if (mine.s && mine.s.length === steps.length) steps.forEach(function (st, i) { var d = mine.s[i] - base[i], b = st.querySelectorAll('button'); if (b.length === 2) for (var n = 0; n < Math.min(30, Math.abs(d)); n++) { b[d > 0 ? 1 : 0].click(); hit = 1; } });
    Object.keys(mine.v || {}).forEach(function (id) {
      var x = document.getElementById(id), v = mine.v[id];
      if (!x || !can(x) || v[1] !== first[id]) return;      /* 사이트가 기본값을 바꿨으면 새 값을 쓴다 */
      if (x.type === 'checkbox' || x.type === 'radio') x.checked = v[0]; else x.value = v[0];
      hit++; x.dispatchEvent(new Event('input', { bubbles: true })); x.dispatchEvent(new Event('change', { bubbles: true }));
    });
    if (hit) {
      var note = document.createElement('p'); note.className = 'at-prev'; note.innerHTML = '지난번에 넣은 값이에요 <button type="button">처음부터</button>';
      note.querySelector('button').addEventListener('click', reset);
      (box.querySelector(app ? '.col-l .card' : '.cu-f') || box).insertAdjacentElement('afterbegin', note);
    }
  }
  /* 2026-12-24 대표 컨펌 U16: 날짜·인원이 이미 들어 있는 계산기는 열자마자 답을 보여 준다(값을 바꾸면 E2 처럼 따라 바뀐다) */
  if (!app && !ran.length && /\/(week_number|sleep|okinawa_rentcar_cost|nami_island_ticket_family|macau_pataca_budget|chuncheon_skywalk_cable_ticket|cny_beijing_budget|andong_trip_budget|mokpo_trip_budget|gapyeong_ticket_combo|paju_gondola_ticket|myr_kualalumpur_budget|hkd_hongkong_budget|sgd_singapore_budget|namhae_trip_budget|beppu_jigoku_fee|hourly_monthly_wage|damyang_ticket_family|sogeumsan_ticket_family|php_manila_budget)_calculator/.test(location.pathname)) {
    var b0 = btns.filter(seen)[0];
    if (b0) { press(b0); if (!fail && out().length) { ran.push(b0); bar(); } }
  }

  /* 2026-12-28 대표 컨펌 E14: 칸이 8개 넘는 계산기는 꼭 필요한 것만 하나씩 묻는다. 계산식·칸·기본값은 그대로이고, 원래 칸에 값을 넣어 준다 */
  (function () {
    var F = [].filter.call(box.querySelectorAll('input,select'), function (x) { return seen(x) && !/^(file|button|submit|hidden|range)$/.test(x.type); });
    box.removeAttribute('data-ask');
    if (app || F.length < 8 || !btns.length || /\/(gpa|subscription_total|christmas_gift)/.test(location.pathname)) return;
    var own = function (x) { return x.labels && x.labels[0] ? x.labels[0].textContent : x.getAttribute('aria-label') || ''; };
    var lab = function (x) { var t = own(x), i = F.indexOf(x), j = i; if (!t && !x.value) { while (j > 0 && !t) t = own(F[--j]); if (t && x.placeholder) t += ' — ' + x.placeholder.replace(/,?\s*예:.*$/, ''); } return t.replace(/\s+/g, ' ').trim(); };
    var must = F.filter(function (x) { if (/^(checkbox|radio)$/.test(x.type)) return false; if (!lab(x)) return false; if (x.tagName === 'SELECT') return true; if (!x.value) return !/선택|없으면|안 가면|안 타면|비우|비움/.test(lab(x) + x.placeholder); return /\((명|박|일|회)\b|\((명|박|일|회)[,)]|인원|어른|성인|어린이|청소년|며칠/.test(lab(x)) && !/원[,)]|요금|환율/.test(lab(x)); });
    if (!must.length || must.length > 10) return;
    var rest = F.filter(function (x) { return must.indexOf(x) < 0 && x.value; }).length;
    var go = document.createElement('p'); go.className = 'at-ask'; go.innerHTML = '<span>칸이 많죠? <b>' + must.length + '개만</b> 물어볼게요</span><button type="button">하나씩 답하기</button>';
    (box.querySelector('.cu-f') || box).insertAdjacentElement('afterbegin', go);
    go.querySelector('button').addEventListener('click', function () {
      var i = 0, w = document.createElement('div'), from = this; w.className = 'at-step'; w.innerHTML = '<div role="dialog" aria-modal="true" aria-label="하나씩 답하기"><button type="button" class="x" aria-label="닫기">×</button><i><u></u></i><small></small><label></label><div class="f"></div><div class="b"><button type="button" class="p">이전</button><button type="button" class="n">다음</button></div></div>'; document.body.appendChild(w);
      var q = function (s) { return w.querySelector(s); }, cur, end = function () { w.remove(); document.removeEventListener('keydown', key2, true); try { from.focus({ preventScroll: true }); } catch (e) {} };
      var put = function () { var x = must[i]; if (cur.value !== x.value) { x.value = cur.value; x.dispatchEvent(new Event('input', { bubbles: true })); x.dispatchEvent(new Event('change', { bubbles: true })); used[x.id] = 1; } };
      var draw = function () {
        while (i < must.length && !seen(must[i])) i++;                 /* 앞에서 고른 것 때문에 숨은 칸은 건너뛴다 */
        var x = must[i]; q('u').style.width = (i + 1) / must.length * 100 + '%'; q('small').textContent = (i + 1) + ' / ' + must.length; q('label').textContent = lab(x);
        cur = x.cloneNode(true); cur.removeAttribute('class'); cur.id = 'at-step-in'; cur.value = x.value; q('label').htmlFor = cur.id; q('.f').innerHTML = ''; q('.f').appendChild(cur); q('.p').disabled = !i; q('.n').textContent = i === must.length - 1 ? '결과 보기' : '다음'; cur.focus(); if (cur.select) try { cur.select(); } catch (e) {}
      };
      var next = function () { put(); if (i < must.length - 1) { i++; if (must.slice(i).some(seen)) { draw(); return; } } end(); var b = btnFor(must[must.length - 1]) || btns.filter(seen)[0]; if (b) b.click(); if (rest && !box.querySelector('.at-ask-n')) { var o = out().pop(); if (o) { var n = document.createElement('p'); n.className = 'at-ask-n'; n.textContent = '요금처럼 묻지 않은 ' + rest + '칸은 넣어 둔 값으로 계산했어요. 위에서 고칠 수 있어요'; o.insertAdjacentElement('beforebegin', n); } } if (window.gtag) gtag('event', 'calc_step', { calc: location.pathname }); };
      var key2 = function (e) { if (e.key === 'Escape') { e.preventDefault(); end(); } else if (e.key === 'Enter' && e.target === cur && !e.isComposing) { e.preventDefault(); e.stopPropagation(); next(); } else if (e.key === 'Tab') { var f = [].filter.call(w.querySelectorAll('button:not([disabled]),input,select'), function () { return true; }), a = document.activeElement; if (e.shiftKey && a === f[0]) { e.preventDefault(); f[f.length - 1].focus(); } else if (!e.shiftKey && a === f[f.length - 1]) { e.preventDefault(); f[0].focus(); } } };
      document.addEventListener('keydown', key2, true); q('.x').addEventListener('click', end); w.addEventListener('click', function (e) { if (e.target === w) end(); });
      q('.n').addEventListener('click', next); q('.p').addEventListener('click', function () { put(); var j = i - 1; while (j > 0 && !seen(must[j])) j--; i = Math.max(0, j); draw(); }); draw(); if (window.gtag) gtag('event', 'calc_step_open', { calc: location.pathname });
    });
  })();
  /* 2026-12-29 대표 컨펌 E30 한 줄로 넣기: 목록(scripts/line_pages.json)에 있는 계산기만. 누를 때 calc-line.js 를 받는다 */
  (function () { if (!box.hasAttribute('data-line')) return; box.removeAttribute('data-line'); var p = document.createElement('p'); p.className = 'at-ask at-line'; p.innerHTML = '<button type="button">숫자 한 줄로 넣기</button>'; (box.querySelector('.cu-f') || box).insertAdjacentElement('afterbegin', p);
    var go = function () { atLine.open(box, function (left) { left = left.filter(seen).filter(function (x) { return !/선택|없으면|비우|비움/.test((x.labels && x.labels[0] ? x.labels[0].textContent : '') + x.placeholder); }); if (left.length) { left[0].focus(); return; } var b = btns.filter(seen)[0]; if (b && !app) b.click(); }); };
    p.querySelector('button').addEventListener('click', function () { if (window.atLine) { go(); return; } var s = document.createElement('script'); s.src = '/assets/calc-line.js?v=1229b'; s.onload = go; document.head.appendChild(s); }); })();
})();

/* 2026-12-23 대표 컨펌 E6: 계산기 목록 맨 위에 이 기기에서 최근 쓴 계산기 3개 */
(function () {
  if (!/\/tools(\.html)?$/.test(location.pathname)) return;
  try {
    var a = JSON.parse(localStorage.getItem('at_recent') || '[]'), h = document.querySelector('.hub h2');
    if (!a.length || !h) return;
    var t = document.createElement('h2'), d = document.createElement('div');
    t.textContent = '최근 쓴 계산기'; d.className = 'hub-tiles';
    a.slice(0, 3).forEach(function (x) { if (!/^\/[\w-]+\.html$/.test(x.u)) return; var l = document.createElement('a'); l.href = x.u; l.textContent = x.n; d.appendChild(l); });
    h.parentNode.insertBefore(t, h); h.parentNode.insertBefore(d, h);
  } catch (e) {}
})();

/* 2026-12-23 대표 컨펌 F1·F6·F12·F13·F14·T1: 글 읽기 돕기 */
(function () {
  var doc = document, get = function (k) { try { return JSON.parse(localStorage.getItem(k) || 'null'); } catch (e) { return null; } },
    put = function (k, v) { try { if (v) localStorage.setItem(k, JSON.stringify(v)); else localStorage.removeItem(k); } catch (e) {} },
    ev = function (n, p) { if (window.gtag) gtag('event', n, p || {}); };
  var say = function (t) {
    var o = doc.querySelector('.at-toast'); if (o) o.remove();
    o = doc.createElement('div'); o.className = 'at-toast'; o.setAttribute('role', 'status'); o.textContent = t; doc.body.appendChild(o);
    setTimeout(function () { o.remove(); }, 2200);
  };

  /* 목차나 링크로 간 곳이 접혀 있으면 펼친다 */
  var open = function (id) {
    var t = id && doc.getElementById(decodeURIComponent(id)); if (!t) return null;
    for (var x = t; x; x = x.parentElement) if (x.tagName === 'DETAILS') x.open = true;
    var d = t.matches('.at-spot') && t.querySelector('details'); if (d) d.open = true;
    return t;
  };
  var first = open(location.hash.slice(1)); if (first && first.matches('.at-spot')) setTimeout(function () { first.scrollIntoView({ block: 'start' }); }, 0);
  doc.addEventListener('click', function (e) { var a = e.target.closest && e.target.closest('a[href^="#"]'); if (a && a.hash.length > 1) open(a.hash.slice(1)); });
  window.addEventListener('hashchange', function () { open(location.hash.slice(1)); });

  /* 예상 경비를 인원수로 (F12) */
  var man = function (n) { return n >= 1e4 ? '약 ' + Math.floor(n / 1e4).toLocaleString() + '만' + (n % 1e4 >= 1e3 ? ' ' + Math.floor(n % 1e4 / 1e3) + '천' : '') + ' 원' : '약 ' + n.toLocaleString() + '원'; };
  doc.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('.kx-p button'); if (!b) return;
    var w = b.closest('.kx-sum'), n = +b.getAttribute('data-n');
    w.querySelectorAll('.kx-p button').forEach(function (x) { x.setAttribute('aria-pressed', x === b); });
    w.querySelector('b').textContent = man(+w.getAttribute('data-one') * n); w.querySelector('.kx-w').textContent = n + '인';
  });

  /* 담아 둔 글: 홈 맨 위 (F13) */
  var saved = get('at_saved') || [], ok = function (x) { return x && /^\/[\w\-\/.]*$/.test(x.u) && x.n; };
  var home = doc.getElementById('my-saved');
  var drawSaved = function () {
    var L = (get('at_saved') || []).filter(ok); if (!home) return; home.hidden = !L.length;
    var ul = home.querySelector('ul'), old = home.querySelector('.my-mk'); ul.textContent = ''; if (old) old.remove();
    L.slice(0, 6).forEach(function (x) { var li = doc.createElement('li'), a = doc.createElement('a'); a.href = x.u; a.textContent = x.n; li.appendChild(a); ul.appendChild(li); });
    /* 2026-12-28 F41 담은 글로 일정 한 번에 */
    if (L.some(function (x) { return /^\/(travel|season)-/.test(x.u); })) { var mk = doc.createElement('a'); mk.className = 'my-mk'; mk.href = '/klink/#saved'; mk.textContent = '담은 글로 일정 만들기'; mk.addEventListener('click', function () { ev('saved_to_trip'); }); ul.insertAdjacentElement('afterend', mk); }
  };
  drawSaved(); window.atSavedDraw = drawSaved;   /* U21 이 계정에서 받아 온 뒤 다시 그린다 */

  /* 2026-12-28 대표 컨펌 U20: 홈에서 짜던 여행 이어 하기. K링크가 남긴 이름·날짜만 읽는다(비회원은 이 탭, 회원은 이 기기). 없으면 홈은 그대로 */
  var nowBox = doc.getElementById('my-now');
  if (nowBox) (function () {
    var t = null; try { t = JSON.parse(sessionStorage.getItem('klink-now') || localStorage.getItem('klink-now') || 'null'); } catch (e) {}
    var today = new Date(Date.now() + 9 * 36e5).toISOString().slice(0, 10), h = '';
    if (t && t.n && !(t.d && t.e && t.e < today)) {
      var dd = t.d ? Math.round((Date.parse(t.d) - Date.parse(today)) / 864e5) : null;
      var li = doc.createElement('a'); li.className = 'my-trip'; li.href = '/klink/#now'; var b = doc.createElement('b'), s = doc.createElement('small'), g = doc.createElement('em');
      b.textContent = String(t.n).slice(0, 40); s.textContent = dd === null ? '날짜를 정하면 며칠 남았는지 보여요' : dd > 0 ? dd + '일 남았어요' : dd === 0 ? '오늘 출발이에요' : '여행 중이에요'; g.textContent = t.f ? '일정 보기' : '이어서 짜기';
      li.appendChild(b); li.appendChild(s); li.appendChild(g); nowBox.appendChild(li); h = 1; li.addEventListener('click', function () { ev('home_resume', { to: 'klink' }); });
    }
    var rc = (get('at_recent') || []).filter(function (x) { return x && /^\/[\w-]+\.html$/.test(x.u) && x.n; }).slice(0, 3);
    if (rc.length) { var u2 = doc.createElement('ul'); u2.className = 'ah-links'; rc.forEach(function (x) { var l = doc.createElement('li'), a = doc.createElement('a'); a.href = x.u; a.textContent = x.n; l.appendChild(a); u2.appendChild(l); }); nowBox.appendChild(u2); h = 1; }
    if (h) nowBox.hidden = false;
  })();

  /* 글 위쪽 버튼: 글자 크게 · 담기 · 공유 (F14 · F13 · F6) */
  var crumb = doc.querySelector('.at-crumb'), h1 = doc.querySelector('h1');
  if (!crumb || !h1 || !doc.querySelector('main, article') || doc.body.classList.contains('hub2') || /^\/(index|search|404|sitemap|about|privacy|terms|contact|editorial|story|klink)?(\.html|\/|$)/.test(location.pathname)) return;
  var box = doc.createElement('div'); box.className = 'at-do';
  var name = doc.title.split(' | ')[0].split(' — ')[0].trim(), path = location.pathname;
  var btn = function (label, short, html, f) { var b = doc.createElement('button'); b.type = 'button'; b.setAttribute('aria-label', label); b.title = label; b.innerHTML = html + '<small aria-hidden="true">' + short + '</small>'; b.addEventListener('click', function () { f(b); }); box.appendChild(b); return b; };
  var root = doc.documentElement;
  var g = btn('글자 크게', '글자 크게', '<span aria-hidden="true">가</span>', function (b) {
    var on = root.classList.toggle('at-big'); b.setAttribute('aria-pressed', on); try { on ? localStorage.setItem('at_big', '1') : localStorage.removeItem('at_big'); } catch (e) {} ev('text_big', { on: on ? 1 : 0 });
  });
  g.setAttribute('aria-pressed', root.classList.contains('at-big'));
  var has = saved.some(function (x) { return x.u === path; });
  var s = btn('나중에 볼 글로 담기', '담기', '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20s-7.5-4.6-7.5-10.2A4.3 4.3 0 0 1 12 7.2a4.3 4.3 0 0 1 7.5 2.6C19.5 15.4 12 20 12 20z"/></svg>', function (b) {
    var a = (get('at_saved') || []).filter(function (x) { return x.u !== path; }), on = b.getAttribute('aria-pressed') !== 'true';
    if (on) a.unshift({ u: path, n: name, t: Date.now() });
    put('at_saved', a.length ? a.slice(0, 50) : null); b.setAttribute('aria-pressed', on); if (window.atKeep) atKeep(on, path); if (window.atSync) atSync(on, path); say(on ? '홈에서 다시 볼 수 있어요' : '담기를 풀었어요'); ev('article_save', { on: on ? 1 : 0 });
  });
  s.setAttribute('aria-pressed', has); s.className = 'at-heart';
  btn('공유하기', '공유', '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 15V4m0 0L8 8m4-4 4 4M6 12v7h12v-7"/></svg>', function () {
    var u = location.origin + path; ev('article_share', { method: navigator.share ? 'share' : 'copy' });
    if (navigator.share) { navigator.share({ title: name, url: u }).catch(function () {}); return; }
    var done = function () { say('링크를 복사했어요'); };
    if (navigator.clipboard) navigator.clipboard.writeText(u).then(done, function () { say(u); }); else say(u);
  });
  /* 2026-12-29 F47 글 읽어 주기: 계산기·추천 글은 빼고, 누를 때 바로 받는다 */
  if (window.speechSynthesis && window.SpeechSynthesisUtterance && !doc.querySelector('.at-tool') && !/^\/shop-/.test(path)) btn('글 읽어 주기', '듣기', '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 10v4h3l4 3.5v-11L8 10zM15.5 9.5a4 4 0 0 1 0 5M18 7a7.5 7.5 0 0 1 0 10"/></svg>', function () {
    if (window.atRead) { if (atRead.tts()) atRead.stop(); else atRead.say(); } else { window.atReadGo = 1; if (window.atReadLoad) atReadLoad(); } });
  /* 2026-12-29 F54 핵심만 보기: 긴 글에만. 누를 때 받아서 표와 답만 남긴다(read-more.js) */
  { var mn = doc.querySelector('main'); if (mn && !doc.querySelector('.at-tool') && mn.querySelectorAll('h2').length > 2 && mn.textContent.replace(/\s+/g, ' ').length > 2600) btn('핵심만 보기', '핵심만', '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 6h14M5 11h8M5 16h11M18 11v6M15.5 14.5L18 17l2.5-2.5"/></svg>', function () {
    if (window.atCore) atCore.set(!atCore.on()); else { window.atCoreGo = 1; if (window.atReadLoad) atReadLoad(); } }).className = 'at-core'; }
  /* 2026-12-29 담기·공유만 밖에 두고 나머지는 '더 보기' 안에. 대표 '심플하게': 새 모양 글뿐 아니라 단추가 넷이 넘는 모든 글에 */
  if (doc.body.classList.contains('lk-art') || box.children.length > 3) {
    var L = [].filter.call(box.children, function (b) { return !b.classList.contains('at-heart') && b.title !== '공유하기'; }), mn_ = doc.createElement('div'); mn_.className = 'lk-menu'; mn_.hidden = true;
    var mb = btn('더 보기', '더 보기', '<svg class="dot" viewBox="0 0 24 24" aria-hidden="true"><circle cx="5" cy="12" r="1.9"/><circle cx="12" cy="12" r="1.9"/><circle cx="19" cy="12" r="1.9"/></svg>', function (b) { mn_.hidden = !mn_.hidden; b.setAttribute('aria-expanded', !mn_.hidden); });
    mb.setAttribute('aria-expanded', 'false'); L.forEach(function (b) { mn_.appendChild(b); }); box.appendChild(mn_);
    var shut = function () { mn_.hidden = true; mb.setAttribute('aria-expanded', 'false'); };
    doc.addEventListener('click', function (e) { if (!mb.contains(e.target) && !(mn_.contains(e.target) && e.target.closest('[aria-pressed]'))) shut(); });
    doc.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !mn_.hidden) { shut(); mb.focus(); } });
  }
  crumb.appendChild(box);

  /* 2026-12-24 F15: 글 끝에 '틀린 정보 알리기' — 메일 제목에 글 이름과 주소를 채워 준다 */
  var end = doc.querySelector('.at-layout main') || doc.querySelector('.at-layout article');
  if (end) {
    var rp = doc.createElement('p'), ra = doc.createElement('a'); rp.className = 'at-report'; ra.textContent = '틀린 정보 알리기';
    ra.href = 'mailto:aroundtool2026@gmail.com?subject=' + encodeURIComponent('[정보 오류] ' + name) + '&body=' + encodeURIComponent('페이지: ' + location.origin + path + '\n틀린 부분: \n맞는 내용(근거가 있으면 함께): \n');
    ra.addEventListener('click', function () { ev('report_error', {}); }); rp.appendChild(ra); end.appendChild(rp);
  }
})();

/* 2026-12-28 U31: 담은 글을 인터넷 없이도. 처리방침에 12-28 에 알리고 2027-01-05 0시부터 켠다. 글마다 저장 칸(saved:/주소) 하나, 담기를 풀면 지운다. 담은 글이 없는 분에게는 아무것도 하지 않는다 */
(function () {
  if (Date.now() < Date.UTC(2027, 0, 4, 15) || !('serviceWorker' in navigator) || !window.caches || /^\/(klink|embed)\//.test(location.pathname)) return;
  var get = function () { try { return JSON.parse(localStorage.getItem('at_saved') || '[]') || []; } catch (e) { return []; } }, me = location.pathname, page = /^\/[\w-]+\.html$/;
  var files = function () { var L = [], add = function (u) { try { var x = new URL(u, location.href); if (x.origin === location.origin && /^\/assets\//.test(x.pathname) && L.indexOf(x.href) < 0) L.push(x.href); } catch (e) {} }; [].forEach.call(document.querySelectorAll('link[rel~=stylesheet],link[rel~=icon],script[src],main img,header img'), function (n) { add(n.currentSrc || n.href || n.src); }); return L.slice(0, 80); };
  var save = function (p) { return caches.open('saved:' + p).then(function (c) { return fetch(p).then(function (r) { if (!r.ok) throw 0; return c.put(location.origin + p, r); }).then(function () { return Promise.all(files().map(function (u) { return c.match(u).then(function (h) { return h || c.add(u).catch(function () {}); }); })); }); }).catch(function () {}); };
  var reg = function () { return navigator.serviceWorker.register('/saved-sw.js', { scope: '/' }).catch(function () {}); };
  window.atKeep = function (on, p) { if (!page.test(p)) return; if (on) reg().then(function () { return save(p); }); else caches.delete('saved:' + p).then(function () { if (!get().length) navigator.serviceWorker.getRegistration('/').then(function (r) { if (r && r.scope === location.origin + '/') r.unregister(); }); }); };
  var L = get().map(function (x) { return x && x.u; }).filter(function (u) { return page.test(u || ''); }); if (!L.length) return;
  addEventListener('load', function () { setTimeout(function () { if (navigator.onLine === false) return; reg(); if (L.indexOf(me) >= 0) save(me); caches.keys().then(function (K) { K.forEach(function (k) { if (/^saved:/.test(k) && L.indexOf(k.slice(6)) < 0) caches.delete(k); }); }); }, 2500); });
})();

/* 2026-12-29 F45~F52 글 읽기 도구(장소 카드·원으로 보기·읽어 주기·목차·오늘 여는 곳·달력·사진 크게): 글이 다 뜬 뒤에 받는다. 추천 글과 목록 쪽에서는 받지 않는다. 계산기는 사진과 날짜만 */
(function () {
  var p = location.pathname; if (!document.querySelector('.at-crumb') || !document.querySelector('main, article') || document.body.classList.contains('hub2') || /^\/(shop-|klink|embed|story|index|search|404|sitemap|about|privacy|terms|contact|editorial)/.test(p) || p === '/') return;
  var on = 0; window.atReadLoad = function () { if (on) return; on = 1; var s = document.createElement('script'); s.src = '/assets/read-plus.js?v=1229b'; s.async = true; document.head.appendChild(s); };
  var go = function () { (window.requestIdleCallback || function (f) { setTimeout(f, 300); })(window.atReadLoad, { timeout: 2500 }); };
  if (document.readyState === 'complete') go(); else addEventListener('load', go);
})();

/* 2026-12-28 F44: 긴 표를 싼 순·짧은 순으로. 6줄 넘고 숫자가 있는 칸만. 처음 순서는 그대로 두고, 누르면 작은 것부터 → 큰 것부터 → 처음 순서. 모르는 값은 늘 맨 아래 */
(function () {
  var T = [].filter.call(document.querySelectorAll('main table'), function (t) { return t.tBodies.length === 1 && t.tBodies[0].rows.length > 6 && t.tHead && t.tHead.rows.length === 1 && !t.closest('.at-tool,.cp,.kx,.at-app,.calendar') && !t.querySelector('[rowspan],[colspan]'); }); if (!T.length || !window.IntersectionObserver) return;
  var U = { '원': 1, '만': 1e4, '천': 1e3, '억': 1e8 }, END = /^(합계|총계|계|총합|평균|전체)( |$|\()/;
  var val = function (s) {                   /* [값, 단위] · 모르면 null */
    s = s.replace(/\s+/g, ' ').trim(); if (!s || /^[-–—·]$|확인|문의|미정|변동|별도|마다 다름/.test(s) && !/\d/.test(s)) return null; if (/^(무료|없음|0원)/.test(s)) return [0, /무료|원/.test(s) ? '원' : ''];
    var m; if ((m = /^(?:약 )?(\d{1,2}):(\d\d)/.exec(s))) return [+m[1] * 60 + +m[2], '시각']; if ((m = /^(?:약 )?(?:(\d+)시간)? ?(?:(\d+)분)?/.exec(s)) && (m[1] || m[2])) return [(+m[1] || 0) * 60 + (+m[2] || 0), '분']; if (/^\d{1,2}월|^\d{1,2}\/\d{1,2}|^\d{4}[.\-]|^\d+·\d/.test(s)) return null;
    if (!(m = /^(?:약|최대|최소|어른|성인|일반|대인|연|월|하루|1인)? ?([₩$¥€£]|NT\$|HK\$|US\$)? ?([+−\-]?\d[\d,]*(?:\.\d+)?)((?: ?[~\-–] ?\d[\d,.]*)?) ?([가-힣A-Za-z%㎡㎥℃°]*)(?: ?(\d[\d,]*)(만|천)?)?/.exec(s))) return null;
    var n = parseFloat(m[2].replace(/,/g, '').replace('−', '-')), u = m[4] || m[1] || '', w = /^(억|만|천)(.*)/.exec(u); if (w) { n *= U[w[1]]; if (m[5] && !m[3]) n += +m[5].replace(/,/g, '') * (U[m[6]] || 1); u = w[2] || '원'; } if (u === 'km') { n *= 1000; u = 'm'; } if (u === 'kg') { n *= 1000; u = 'g'; } return isFinite(n) ? [n, u.replace(/(부터|까지|정도|이상|이하|내외|선)$/, '')] : null; };
  var set = function (t) {
    var R = [].slice.call(t.tBodies[0].rows), H = t.tHead.rows[0].cells, st = [-1, 0]; if (!H[0] || !H[0].getClientRects().length) return; var any = 0;
    [].forEach.call(H, function (h, c) {
      if (!c || h.querySelector('a,button,input') || /알아둘|특징|메모|설명|비고|내용|볼거리|하는 일/.test(h.textContent)) return; var V = R.map(function (x) { return x.cells[c] && !END.test(x.cells[0].textContent.trim()) ? val(x.cells[c].textContent) : null; }), k = V.filter(Boolean), us = {}; k.forEach(function (v) { if (v[0] !== 0 || v[1]) us[v[1]] = 1; }); if (k.length < 5 || k.length < R.length * .6 || Object.keys(us).length > 1) return; var a = k.map(function (v) { return v[0]; }); if (Math.max.apply(null, a) === Math.min.apply(null, a)) return;
      var b = document.createElement('button'); b.type = 'button'; b.className = 'at-sb'; while (h.firstChild) b.appendChild(h.firstChild); h.appendChild(b); any = 1;
      b.addEventListener('click', function () { var d = st[0] === c ? (st[1] === 1 ? -1 : st[1] === -1 ? 0 : 1) : 1; st = [c, d]; var O = R.map(function (x, i) { return [x, V[i], i]; }); if (d) O.sort(function (x, y) { if (!x[1] || !y[1]) return x[1] ? -1 : y[1] ? 1 : x[2] - y[2]; return (x[1][0] - y[1][0]) * d || x[2] - y[2]; }); var f = document.createDocumentFragment(); O.forEach(function (x) { f.appendChild(x[0]); }); t.tBodies[0].appendChild(f);
        [].forEach.call(H, function (q) { q.removeAttribute('aria-sort'); }); if (d) h.setAttribute('aria-sort', d > 0 ? 'ascending' : 'descending'); if (window.gtag) gtag('event', 'table_sort', { p: location.pathname }); });
    }); if (any) t.classList.add('at-sortable'); };
  var io = new IntersectionObserver(function (E) { E.forEach(function (e) { if (e.isIntersecting) { io.unobserve(e.target); set(e.target); } }); }, { rootMargin: '300px' }); T.forEach(function (t) { io.observe(t); });
})();

/* 2026-12-28 F42: 찾기 결과에서 글 속 그 자리로. #h=소제목 이면 글자로 찾고, 접힌 칸 안이면 펼친다 */
(function () {
  var h = location.hash.slice(1); if (!h) return; var n = 0, k = function (s) { return s.replace(/\s/g, ''); }, y0 = null, own = 0, moved = false; ['wheel', 'touchmove', 'keydown'].forEach(function (t) { addEventListener(t, function () { moved = true; }, { passive: true, once: true }); });
  var go = function () {
    var e = null; try { if (/^h=/.test(h)) { var w = k(decodeURIComponent(h.slice(2))); e = [].filter.call(document.querySelectorAll('main h2,main h3,main summary'), function (x) { return k(x.textContent) === w; })[0]; } else if (/^[\w-]+$/.test(h)) e = document.getElementById(h); } catch (z) {}
    if (!e) return; var hid = false, d; for (d = e; d; d = d.parentElement) if (d.tagName === 'DETAILS' && !d.open) { d.open = true; hid = true; }
    if (hid) own = 1; if (!/^h=/.test(h) && !own) return; if (y0 !== null && moved) return;
    var sb = document.documentElement.style; sb.scrollBehavior = 'auto'; scrollTo(0, Math.max(0, e.getBoundingClientRect().top + scrollY - 56)); sb.scrollBehavior = ''; y0 = scrollY; if (!n++) { e.tabIndex = e.tagName === 'SUMMARY' ? 0 : -1; if (e.tagName !== 'SUMMARY') e.style.outline = 'none'; e.focus({ preventScroll: true }); }
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go); else go();
  addEventListener('load', function () { setTimeout(go, 60); });
})();

/* 2026-12-23 대표 컨펌 F2: 검색창을 누르면 자동 후보를 받는다 */
(function () {
  var on = function (e) {
    var i = e.target; if (!i.matches || !i.matches('input[name="q"][type="search"]')) return;
    document.removeEventListener('focusin', on);
    var s = document.createElement('script'); s.src = '/assets/suggest.js?v=1228'; document.head.appendChild(s);
  };
  document.addEventListener('focusin', on);
})();

/* 2026-12-24 R6: 끝난 행사 줄은 다음 빌드 전이라도 숨긴다(한국 날짜) */
(function () { var d = new Date(Date.now() + 9 * 36e5).toISOString().slice(0, 10); [].forEach.call(document.querySelectorAll('.kx-ev[data-end]'), function (a) { if (a.getAttribute('data-end') < d) a.hidden = true; }); })();

/* 2026-12-27 F36: 경비 계산기 → K링크. 누를 때 계산한 날수·인원·합계를 주소에 채운다(개인 정보 없음) */
(function () {
  var a = document.querySelector('a[data-klgo]'); if (!a) return;
  var CITY = { '후쿠오카': 'fukuoka', '오사카': 'osaka', '도쿄': 'tokyo', '삿포로': 'sapporo', '오키나와': 'okinawa', '나고야': 'nagoya' }, num = function (s) { return +String(s || '').replace(/[^0-9]/g, '') || 0; };
  var fill = function () {
    var r = a.getAttribute('data-klgo'), n = 0, p = 0, w = 0, cap = document.getElementById('trip-cap');
    if (cap) { var m = /^(\S+)\s+(\d+)박.*?(\d+)명/.exec(cap.textContent); if (m) { if (CITY[m[1]]) { r = CITY[m[1]]; a.querySelector('b').textContent = m[1] + ' 일정 만들기 ›'; } n = +m[2]; p = +m[3]; } var t = /합계[^~]*~\s*([\d,]+)원/.exec((document.getElementById('total-sub') || {}).textContent || ''); if (t) w = num(t[1]); }
    else { [].forEach.call(document.querySelectorAll('.at-tool label[for]'), function (l) { var i = document.getElementById(l.htmlFor), v = i && num(i.value || (/\d+/.exec(i.placeholder || '') || [])[0]), x = l.textContent; if (!v) return; if (!p && /인원|성인/.test(x) && /명/.test(x)) p = v; if (!n && /박\)|숙박 ?(수|일)/.test(x)) n = v; });
      var o = document.querySelector('.at-tool .result-value'); if (o && /원/.test(o.textContent) && !/~/.test(o.textContent)) w = num(o.textContent); }
    if (n || p) a.href = '/klink/#go:' + r + ':' + Math.min(13, n) + ':' + (p || 2) + ':' + (w > 0 && w < 1e9 ? w : '');
  };
  a.addEventListener('pointerdown', fill); a.addEventListener('click', fill); if (document.getElementById('trip-cap')) { fill(); document.addEventListener('click', function () { setTimeout(fill, 0); }); }
})();

/* 2026-12-27 F29 공휴일 글 달력: 휴대폰은 한 달씩 넘기고, 인쇄는 한 해 */
(function () {
  var box = document.querySelector('.y27'); if (!box) return;
  var M = box.children, nav = document.querySelector('.y27n'), B = nav.querySelectorAll('button'), t = nav.querySelector('b'), now = new Date(), k = now.getFullYear() === 2027 ? now.getMonth() : 0;
  var show = function (n) { k = Math.max(0, Math.min(11, n)); for (var i = 0; i < 12; i++) M[i].classList.toggle('on', i === k); t.textContent = '2027년 ' + (k + 1) + '월'; B[0].disabled = !k; B[1].disabled = k === 11; };
  B[0].onclick = function () { show(k - 1); }; B[1].onclick = function () { show(k + 1); }; show(k);
  document.querySelector('.y27b button').onclick = function () {
    var H = [], e = box; while (e && e !== document.body) { [].forEach.call(e.parentNode.children, function (x) { if (x !== e && !x.classList.contains('y27h')) { x.classList.add('y27h'); H.push(x); } }); e = e.parentNode; }
    document.body.classList.add('y27p');
    var end = function () { document.body.classList.remove('y27p'); H.forEach(function (x) { x.classList.remove('y27h'); }); window.removeEventListener('afterprint', end); };
    window.addEventListener('afterprint', end); window.print();
  };
})();

/* 2026-12-28 F38 여행지 견주기 · F39 맛집 오늘 여는 곳·지도: 목록 두 쪽에서만 받는다 */
(function () { if (!document.body.classList.contains('hub2') || !/\/(travel|food)(\.html)?$/.test(location.pathname)) return; var s = document.createElement('script'); s.src = '/assets/hub-tools.js?v=1229'; s.async = true; document.head.appendChild(s); })();

/* 2026-12-28 F40 여행 글에서 내 날짜로 코스 확인: 날짜를 고를 때만 자료를 받는다. 글 내용은 그대로 */
(function () {
  var a = document.querySelector('.b-ktop a[href*="#course-"], .lk-co a.kx-btn[href*="#course-"]'), m = a && /#course-([a-z_]+)-(\d+)$/.exec(a.getAttribute('href')); if (!m) return;
  var p = a.closest('.b-ktop'), W = '일월화수목금토', D = function (s) { var x = s.split('-'); return new Date(+x[0], x[1] - 1, +x[2]); }, Y = function (d) { return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }, plus = function (s, n) { var d = D(s); d.setDate(d.getDate() + n); return Y(d); }, L = function (s) { var d = D(s); return (d.getMonth() + 1) + '월 ' + d.getDate() + '일(' + W[d.getDay()] + ')'; }, esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; }); };
  var box = document.createElement('div'), today = Y(new Date()), s0 = '', e0 = '', data = null; box.className = 'cd'; box.innerHTML = '<div class="cd-d" role="group" aria-label="여행 날짜"><label><small>가는 날</small><b>고르기</b><input type="date" min="' + today + '"></label><i aria-hidden="true">~</i><label><small>오는 날</small><b>고르기</b><input type="date" min="' + today + '"></label></div><div class="cd-r" aria-live="polite"></div>'; if (p) { p.insertAdjacentElement('afterend', box); p.classList.add('cdx'); } else a.insertAdjacentElement('beforebegin', box);
  var I = box.querySelectorAll('input'), B = box.querySelectorAll('b'), R = box.querySelector('.cd-r');
  box.addEventListener('click', function (e) { var l = e.target.closest('label'); if (!l) return; var i = l.querySelector('input'); if (e.target !== i && i.showPicker) { e.preventDefault(); try { i.showPicker(); } catch (x) { i.focus(); } } });
  var show = function () {
    if (!s0) return; if (!data) { R.innerHTML = '<p>확인하고 있어요…</p>'; fetch('/assets/course-check.json').then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (j) { data = j[m[1]] || []; show(); }).catch(function () { R.innerHTML = '<p>지금은 확인하지 못했어요. 잠시 뒤 다시 골라 주세요</p>'; }); return; }
    var n = e0 ? Math.round((D(e0) - D(s0)) / 864e5) + 1 : 0, k = +m[2]; if (n) data.forEach(function (c, i) { if (Math.abs(c.length - n) < Math.abs(data[k].length - n)) k = i; }); var c = data[k]; if (!c) { R.innerHTML = ''; return; }
    var off = 0, unk = 0, html = c.map(function (d, i) { var dt = plus(s0, i), w = D(dt).getDay(), mo = D(dt).getMonth() + 1; return d.length ? '<li class="d">' + (i + 1) + '일차 · ' + L(dt) + '</li>' + d.map(function (x) { var se = x[2], sea = se && !(se[0] <= se[1] ? mo >= se[0] && mo <= se[1] : mo >= se[0] || mo <= se[1]), cl = x[1].indexOf(w) >= 0, t = sea ? '이 시기에는 운영하지 않아요' : cl ? '이날 쉬어요' : x[3] ? '여는 날이에요' : '시간 확인 필요'; if (sea || cl) off++; else if (!x[3]) unk++; return '<li class="' + (sea || cl ? 'x' : x[3] ? 'o' : 'q') + '"><i aria-hidden="true">' + (sea || cl ? '!' : x[3] ? '✓' : '?') + '</i>' + esc(x[0]) + '<small>' + t + '</small></li>'; }).join('') : ''; }).join('');
    R.innerHTML = '<p><b>' + (off ? off + '곳이 쉬어요' : unk ? '쉬는 곳은 없고, ' + unk + '곳은 확인이 필요해요' : '모두 여는 날이에요') + '</b>' + (n && n !== c.length ? '<small>이 글에서 가장 가까운 ' + (c.length > 1 ? (c.length - 1) + '박 ' + c.length + '일' : '당일') + ' 코스로 확인했어요</small>' : '') + '</p><ul>' + html + '</ul><a href="/klink/#course-' + m[1] + '-' + k + '@' + s0 + '" data-klink-from="' + location.pathname.replace(/^\/|\.html$/g, '') + '" data-klink-kind="date">이 날짜로 일정 만들기 ›</a>'; if (window.gtag) gtag('event', 'course_date', { off: off, unk: unk });
  };
  [0, 1].forEach(function (i) { I[i].addEventListener('change', function () { var x = I[i].value; if (!x) return; if (x < today) x = today; if (!i) { var keep = s0 && e0 ? Math.round((D(e0) - D(s0)) / 864e5) : -1; s0 = x; if (keep >= 0) e0 = plus(x, keep); else if (e0 && e0 < s0) e0 = s0; } else { e0 = x; if (!s0 || s0 > e0) s0 = x; } if (e0 && plus(s0, 13) < e0) e0 = plus(s0, 13); I[0].value = s0; I[1].value = e0; I[1].min = s0; B[0].textContent = L(s0); B[1].textContent = e0 ? L(e0) : '고르기'; show(); }); });
})();
/* 2026-12-28 U25 화면 고장 · U26 느낀 속도: 무엇이 고장 났는지와 세 가지 속도만 GA로 보낸다. 넣은 값·이름·주소 뒤 글자는 보내지 않는다 */
(function () {
  var n = 0, seen = {}, ev = function (k, id, v) { if (window.gtag) gtag('event', k, { link_id: id, value: v }); };
  var clean = function (t) { return String(t || '').replace(/https?:\/\/[^\s?#]*\/|[?#]\S*/g, '').replace(/["'`“”‘’][^"'`“”‘’]*["'`“”‘’]/g, '…').replace(/\d{3,}/g, '#').replace(/[가-힣]{2,}/g, '…').slice(0, 80); };
  var bad = function (m, f, l) { var id = clean(m) + ' @' + clean(String(f || '').split('/').pop()) + ':' + (l || 0); if (n > 3 || seen[id] || /Script error|ResizeObserver|adsbygoogle|googletag|clarity|extension:/i.test(m + f)) return; seen[id] = 1; n++; ev('screen_error', id, 1); };
  addEventListener('error', function (e) { if (e.message) bad(e.message, e.filename, e.lineno); }); addEventListener('unhandledrejection', function (e) { var r = e.reason; bad(r && r.message || 'promise', (r && r.stack || '').split('\n')[1] || '', 0); });
  if (!window.PerformanceObserver) return; var lcp = 0, cls = 0, inp = 0, sent = 0, ob = function (t, f, o) { try { new PerformanceObserver(function (l) { l.getEntries().forEach(f); }).observe(Object.assign({ type: t, buffered: true }, o || {})); } catch (e) {} };
  ob('largest-contentful-paint', function (e) { lcp = e.startTime; }); ob('layout-shift', function (e) { if (!e.hadRecentInput) cls += e.value; }); ob('event', function (e) { if (e.interactionId) inp = Math.max(inp, e.duration); }, { durationThreshold: 40 });
  var go = function () { if (sent || document.visibilityState !== 'hidden' || !lcp) return; sent = 1; var g = function (v, a, b) { return v <= a ? 'good' : v <= b ? 'mid' : 'slow'; }; ev('speed_lcp', g(lcp, 2500, 4000), Math.round(lcp)); ev('speed_cls', g(cls, .1, .25), Math.round(cls * 1000)); if (inp) ev('speed_inp', g(inp, 200, 500), Math.round(inp)); };
  document.addEventListener('visibilitychange', go);
})();

/* 2026-12-28 대표 컨펌 U21: 로그인한 분이 담은 글을 다른 기기에서도. 처리방침에 12-28 에 알리고 2027-01-05 0시부터 켠다. 서버는 그대로 두고, 회원의 K링크 저장 자리(/klink/state)에 art(담은 글)·artx(푼 글과 시각)만 더한다 — 여행 일정 값은 받은 그대로 돌려보낸다.
   합치는 법: 양쪽 글을 모두 살리고, 푼 시각이 담은 시각보다 늦은 글만 뺀다. 로그아웃하면 계정에서 온 목록은 이 기기에서 지운다(계정에는 남는다). K링크(core.js cloudJSON)도 이 두 값을 지킨다 */
(function () {
  if (Date.now() < Date.UTC(2027, 0, 4, 15) || !window.fetch || /^\/(klink|embed)\//.test(location.pathname)) return;
  var API = 'https://aroundtool-api.aroundtool.workers.dev', rd = function (k) { try { return JSON.parse(localStorage.getItem(k) || 'null'); } catch (e) { return null; } }, wr = function (k, v) { try { v == null ? localStorage.removeItem(k) : localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} };
  var au = rd('at_story_auth');
  if (!au || !au.access_token) { if (rd('at_saved_m')) { (rd('at_saved') || []).forEach(function (x) { if (window.atKeep && x) atKeep(false, x.u); }); wr('at_saved', null); wr('at_saved_m', null); wr('at_saved_x', null); if (window.atSavedDraw) atSavedDraw(); } return; }
  var ok = function (x) { return x && typeof x.u === 'string' && /^\/[\w\-\/.]{1,120}$/.test(x.u) && x.n; }, token = function () { if (au.expires_at - Date.now() / 1e3 > 60) return Promise.resolve(au.access_token); if (!au.refresh_token) return Promise.reject();
    return fetch(API + '/auth/refresh', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ refresh_token: au.refresh_token }) }).then(function (r) { return r.ok ? r.json() : null; }).then(function (j) { if (!j || !j.access_token) throw 0; au = j; wr('at_story_auth', j); return j.access_token; }); };
  var merge = function (a, b, xa, xb) { var X = {}, M = {}, old = Date.now() - 120 * 864e5; [xa || {}, xb || {}].forEach(function (o) { Object.keys(o).forEach(function (u) { var t = +o[u] || 0; if (t > old && t > (X[u] || 0)) X[u] = t; }); }); (a || []).concat(b || []).filter(ok).forEach(function (x) { var t = +x.t || 1, c = M[x.u]; if (!c || t > c.t) M[x.u] = { u: x.u, n: String(x.n).slice(0, 80), t: t }; });
    var L = Object.keys(M).map(function (u) { return M[u]; }).filter(function (x) { return !(X[x.u] >= x.t); }).sort(function (p, q) { return q.t - p.t; }).slice(0, 50); L.forEach(function (x) { delete X[x.u]; }); return [L, X]; };
  var key = function (L, X) { return JSON.stringify([(L || []).filter(ok).map(function (x) { return x.u; }).sort(), Object.keys(X || {}).sort()]); }, busy = null;
  var sync = function () { if (busy) return busy; if (Date.now() - (+rd('klink-put') || 0) < 5000) { return new Promise(function (r) { setTimeout(r, 5000); }).then(sync); }   /* K링크가 막 저장했으면 기다린다 */
    return busy = token().then(function (t) { var H = { Authorization: 'Bearer ' + t }; return fetch(API + '/klink/state', { headers: H }).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (j) { var d = j && j.data && j.data.v === 3 && Array.isArray(j.data.saved) ? j.data : { v: 3, saved: [], _at: 0 }, m = merge(rd('at_saved'), d.art, rd('at_saved_x'), d.artx), was = key(rd('at_saved'), {});
      wr('at_saved', m[0].length ? m[0] : null); wr('at_saved_x', Object.keys(m[1]).length ? m[1] : null); wr('at_saved_m', 1); try { sessionStorage.setItem('at_sy', Date.now()); } catch (e) {}
      if (was !== key(m[0], {})) { if (window.atSavedDraw) atSavedDraw(); var h = document.querySelector('.at-heart'); if (h) h.setAttribute('aria-pressed', m[0].some(function (x) { return x.u === location.pathname; })); }
      if (key(d.art, d.artx) === key(m[0], m[1])) return; d.art = m[0]; d.artx = m[1]; var body = JSON.stringify(d); if (body.length > 190000) return; return fetch(API + '/klink/state', { method: 'PUT', headers: { 'Content-Type': 'application/json', Authorization: H.Authorization }, body: body }); }); }).catch(function () {}).then(function () { busy = null; }); };
  var tm = null; window.atSync = function (on, u) { var X = rd('at_saved_x') || {}; if (on) delete X[u]; else X[u] = Date.now(); wr('at_saved_x', Object.keys(X).length ? X : null); clearTimeout(tm); tm = setTimeout(sync, 1200); };
  var last = 0; try { last = +sessionStorage.getItem('at_sy') || 0; } catch (e) {} if (Date.now() - last > (location.pathname === '/' || location.pathname === '/index.html' ? 3e5 : 18e5)) setTimeout(sync, 1500);
  addEventListener('pagehide', function () { if (tm) { clearTimeout(tm); tm = null; try { sessionStorage.removeItem('at_sy'); } catch (e) {} } });   /* 바로 나가면 다음 쪽에서 맞춘다 */
})();
