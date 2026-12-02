(function(){var el=document.querySelector('.ovp[data-id]');if(!el)return;
fetch('/prices.json',{cache:'no-cache'}).then(function(r){return r.ok?r.json():null}).then(function(j){if(!j||!j.p)return;var v=j.p[el.dataset.id];if(!v)return;
var ch='';if(v[1]&&v[1]!==v[0]){var p=(v[0]-v[1])/v[1]*100;ch=' <span class="cg '+(p>0?'up':'dn')+'">'+(p>0?'▲':'▼')+Math.abs(p).toFixed(1)+'%</span>'}
el.innerHTML='<span class="lab">해외 시세 · TCGplayer 최저가 원화 환산</span><b>약 '+Math.round(v[0]).toLocaleString('ko-KR')+'원'+ch+'</b><small>영문판 기준 · '+j.d+' · 전일 대비</small>'}).catch(function(){})})();
