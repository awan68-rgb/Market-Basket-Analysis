"""Efek gerak lewat JavaScript yang dipasang ke halaman Streamlit (tilt, spotlight, magnetic, liquid pill).

Skrip berjalan di iframe kecil dan memasang event listener ke dokumen induk (satu kali saja).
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
  var CARD = '[class*="st-key-card-"], .sx-card';

  // spotlight di kartu, tilt di kartu kecil (produk dan paket), magnetic di tombol
  D.addEventListener('pointermove', function(e){
    if (e.pointerType !== 'mouse') return;
    var t = e.target.closest ? e.target : null; if (!t) return;
    var card = t.closest(CARD);
    if (card){
      var r = card.getBoundingClientRect();
      card.style.setProperty('--mx', (e.clientX - r.left) + 'px');
      card.style.setProperty('--my', (e.clientY - r.top) + 'px');
      if (r.width < 420 && r.height < 520 && !card.querySelector(CARD)){
        var x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
        card.style.transform = 'perspective(800px) rotateX(' + (-y*6).toFixed(2) + 'deg) rotateY(' + (x*6).toFixed(2) + 'deg) translateY(-2px)';
      }
    }
    var btn = t.closest('.stButton button, .stFormSubmitButton button');
    if (btn && !btn.disabled){
      var b = btn.getBoundingClientRect();
      btn.style.setProperty('--tx', ((e.clientX - b.left - b.width/2) * .12).toFixed(1) + 'px');
      btn.style.setProperty('--ty', ((e.clientY - b.top - b.height/2) * .2).toFixed(1) + 'px');
    }
  }, true);
  D.addEventListener('pointerout', function(e){
    var t = e.target; if (!t.closest) return;
    var card = t.closest(CARD);
    if (card && !card.contains(e.relatedTarget)) card.style.transform = '';
    var btn = t.closest('.stButton button, .stFormSubmitButton button');
    if (btn && !btn.contains(e.relatedTarget)){ btn.style.setProperty('--tx','0px'); btn.style.setProperty('--ty','0px'); }
  }, true);

  // liquid pill: pilihan terpilih meluncur dari posisi pilihan sebelumnya (FLIP)
  var last = {};
  function groups(){ return D.querySelectorAll('div[data-testid="stButtonGroup"]'); }
  D.addEventListener('pointerdown', function(e){
    var g = e.target.closest && e.target.closest('div[data-testid="stButtonGroup"]');
    if (!g) return;
    var sel = g.querySelector('button[aria-checked="true"]');
    if (sel){ var r = sel.getBoundingClientRect(); last['g:' + Array.prototype.indexOf.call(groups(), g)] = {x:r.left, w:r.width}; }
  }, true);
  new MutationObserver(function(){
    groups().forEach(function(g, i){
      var key = 'g:' + i, prev = last[key]; if (!prev) return;
      var sel = g.querySelector('button[aria-checked="true"]');
      if (!sel) return;
      var r = sel.getBoundingClientRect(); delete last[key];
      if (Math.abs(prev.x - r.left) < 2) return;
      sel.animate([{transform:'translateX(' + (prev.x - r.left) + 'px) scaleX(' + (prev.w / r.width) + ')'}, {transform:'none'}],
                  {duration:320, easing:'cubic-bezier(.34,1.35,.5,1)'});
    });
  }).observe(D.body, {childList:true, subtree:true});
})();
</script>
"""


def inject():
    components.html(JS, height=0)
