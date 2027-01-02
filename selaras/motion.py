"""Efek gerak antarmuka Selaras POS.

Semua efek dimatikan jika pengguna memilih "kurangi gerakan".
"""
import streamlit.components.v1 as components

JS = r"""
<script>
(function(){
  var D; try{ D = window.parent.document; }catch(e){ return; }
  var W = window.parent;
  if (W.__selarasMotion) return; W.__selarasMotion = true;
  if (W.matchMedia && W.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var transitionBusy = false;
  var CARD = '[class*="st-key-card-"], .sx-card';
  var REVEAL = '[class*="st-key-card-"], .sx-card, .st-key-login-shell, .login-art';
  var revealed = new Set();
  var revealObserver = new W.IntersectionObserver(function(entries){
    entries.forEach(function(entry){
      if (!entry.isIntersecting) return;
      entry.target.classList.add('motion-visible');
      revealObserver.unobserve(entry.target);
    });
  }, {threshold: 0.08});

  function scan(root){
    if (transitionBusy || !root || !root.querySelectorAll) return;
    root.querySelectorAll(REVEAL).forEach(function(el, index){
      if (el.classList.contains('motion-reveal')) return;
      var stableClass = Array.from(el.classList).find(function(name){ return name.indexOf('st-key-card-') === 0; });
      var revealKey = W.location.pathname + '|' + (stableClass || 'item-' + index);
      if (revealed.has(revealKey)) return;
      revealed.add(revealKey);
      el.classList.add('motion-reveal');
      if (el.getBoundingClientRect().top < W.innerHeight * 0.92){
        el.classList.add('motion-visible');
      } else {
        revealObserver.observe(el);
      }
    });
  }

  var main = D.querySelector('[data-testid="stMain"]');
  var lastPage = '';
  var pageTimer;
  function actionFor(button){
    var text = button.innerText.replace(/\s+/g, ' ').trim();
    if (/(?:Mode\s+)?(gelap|terang)$/i.test(text)) return 'theme';
    if (text === 'Masuk' && button.closest('[data-testid="stForm"]')) return 'login';
    if (text.includes('Keluar') || text.includes('Kembali ke halaman masuk')) return 'logout';
    if (text === 'Bayar') return 'checkout';
    if (text.includes('Selesaikan pembayaran') || text.includes('Konfirmasi pembayaran diterima')) return 'payment';
    return '';
  }

  function actionResult(kind, oldTheme){
    if (kind === 'theme'){
      var theme = W.getComputedStyle(D.documentElement).getPropertyValue('--bg').trim();
      return theme && theme !== oldTheme ? 'complete' : '';
    }
    var loginArt = D.querySelector('.login-art');
    if (kind === 'login'){
      if (!loginArt && D.querySelector('[data-testid="stSidebarContent"]')) return 'complete';
      if (loginArt && D.querySelector('[data-testid="stAlert"]')) return 'failed';
    }
    if (kind === 'logout' && loginArt) return 'complete';
    if (kind === 'checkout' && D.querySelector('[data-testid="stDialog"], section[role="dialog"]')) return 'complete';
    if (kind === 'payment'){
      if (D.querySelector('.st-key-payment-success')) return 'complete';
      if (D.querySelector('[data-testid="stAlert"]')) return 'failed';
    }
    return '';
  }

  function waitForAction(kind, oldTheme, transition){
    return new Promise(function(resolve){
      var deadline = Date.now() + 4500;
      function check(){
        var result = actionResult(kind, oldTheme);
        if (result || Date.now() >= deadline){
          if (result !== 'complete' && transition) transition.skipTransition();
          resolve();
          return;
        }
        W.setTimeout(check, 50);
      }
      check();
    });
  }

  function beginActionTransition(e){
    var button = e.target.closest ? e.target.closest('button') : null;
    if (!button || W.__selarasMotionActionReplay) return;
    var kind = actionFor(button);
    if (!kind || !D.startViewTransition || transitionBusy) return;

    e.preventDefault();
    e.stopImmediatePropagation();
    transitionBusy = true;
    var rect = button.getBoundingClientRect();
    var root = D.documentElement;
    if (kind === 'checkout' || kind === 'payment') root.classList.add('selaras-payment-transition');
    else root.classList.add('selaras-action-transition');
    root.style.setProperty('--selaras-origin-x', (rect.left + rect.width / 2) + 'px');
    root.style.setProperty('--selaras-origin-y', (rect.top + rect.height / 2) + 'px');
    var oldTheme = W.getComputedStyle(root).getPropertyValue('--bg').trim();
    var transition;
    transition = D.startViewTransition(function(){
      W.__selarasMotionActionReplay = true;
      button.click();
      W.__selarasMotionActionReplay = false;
      return waitForAction(kind, oldTheme, transition);
    });
    transition.finished.then(function(){
      transitionBusy = false;
      root.classList.remove('selaras-payment-transition');
      root.classList.remove('selaras-action-transition');
      root.style.removeProperty('--selaras-origin-x');
      root.style.removeProperty('--selaras-origin-y');
      scan(D);
      animatePageChange();
    });
  }

  function animatePageChange(){
    var title = main && main.querySelector('h1');
    var signature = W.location.pathname + '|' + (title ? title.textContent.trim() : '');
    if (!lastPage){ lastPage = signature; return; }
    if (signature === lastPage || !title) return;
    lastPage = signature;
    if (transitionBusy) return;
    if (main) main.classList.remove('motion-page-enter');
    if (main){
      void main.offsetWidth;
      main.classList.add('motion-page-enter');
    }
    W.clearTimeout(pageTimer);
    pageTimer = W.setTimeout(function(){
      if (main) main.classList.remove('motion-page-enter');
    }, 680);
  }

  scan(D);
  animatePageChange();
  var domObserver = new W.MutationObserver(function(){
    scan(D);
    animatePageChange();
  });
  domObserver.observe(D.body, {childList:true, subtree:true, characterData:true});

  D.addEventListener('click', beginActionTransition, true);
  D.addEventListener('pointermove', function(e){
    if (e.pointerType !== 'mouse') return;
    var t = e.target.closest ? e.target : null; if (!t) return;
    var card = t.closest(CARD);
    if (card && !card.classList.contains('st-key-card-cart')){
      var r = card.getBoundingClientRect();
      card.style.setProperty('--mx', (e.clientX - r.left) + 'px');
      card.style.setProperty('--my', (e.clientY - r.top) + 'px');
    }
    var button = t.closest('button:not(:disabled)');
    if (button){
      button.classList.add('motion-magnetic');
      var b = button.getBoundingClientRect();
      button.style.setProperty('--mag-x', ((e.clientX - b.left - b.width / 2) / b.width * 4) + 'px');
      button.style.setProperty('--mag-y', ((e.clientY - b.top - b.height / 2) / b.height * 4) + 'px');
    }
  }, true);
  D.addEventListener('pointerout', function(e){
    var button = e.target.closest ? e.target.closest('.motion-magnetic') : null;
    if (!button || (e.relatedTarget && button.contains(e.relatedTarget))) return;
    button.style.setProperty('--mag-x', '0px');
    button.style.setProperty('--mag-y', '0px');
  }, true);
})();
</script>
"""


def inject():
    components.html(JS, height=0)
