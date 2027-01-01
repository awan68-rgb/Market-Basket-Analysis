"""Efek interaksi halus untuk Selaras POS (tanpa animasi re-mount / lompat yang mengganggu).

Hanya memasang spotlight lembut saat hover mouse pada kartu.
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

  // spotlight lembut saat hover mouse (tanpa tilt/magnetic/lompat)
  D.addEventListener('pointermove', function(e){
    if (e.pointerType !== 'mouse') return;
    var t = e.target.closest ? e.target : null; if (!t) return;
    var card = t.closest(CARD);
    if (card && !card.classList.contains('st-key-card-cart')){
      var r = card.getBoundingClientRect();
      card.style.setProperty('--mx', (e.clientX - r.left) + 'px');
      card.style.setProperty('--my', (e.clientY - r.top) + 'px');
    }
  }, true);
})();
</script>
"""


def inject():
    components.html(JS, height=0)
