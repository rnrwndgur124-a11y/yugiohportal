(function(){var el=document.querySelector('.ovp[data-id]');if(!el)return;var id=el.dataset.id;
function W(n){return Math.round(n).toLocaleString('ko-KR')}
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
fetch('/prices.json',{cache:'no-cache'}).then(function(r){return r.ok?r.json():null}).then(function(j){if(!j||!j.p)return;var v=j.p[id];if(!v)return;
var ch='';if(v[1]&&v[1]!==v[0]){var p=(v[0]-v[1])/v[1]*100;ch=' <span class="cg '+(p>0?'up':'dn')+'">'+(p>0?'▲':'▼')+Math.abs(p).toFixed(1)+'%</span>'}
el.innerHTML='<span class="lab">해외 시세 · TCGplayer·Cardmarket 중 낮은 값 원화 환산</span><b>약 '+W(v[0])+'원'+ch+'</b><small>영문판 기준 · '+j.d+' · 전일 대비</small>'}).catch(function(){});
// 우리 게시판 실제 거래 글 (한판 실거래 참고가)
var DB='https://yugiohportal-default-rtdb.asia-southeast1.firebasedatabase.app';
fetch(DB+'/posts/trade.json?orderBy=%22ts%22&limitToLast=200').then(function(r){return r.ok?r.json():false}).then(function(j){if(j===false)return;j=j||{};
var L=Object.keys(j).map(function(k){var p=j[k];p.id=k;return p}).filter(function(p){return String(p.card)===id&&!p.del&&(p.rp||0)<3}).sort(function(a,b){return b.ts-a.ts});
var box=document.createElement('div');box.className='tradebox';
if(!L.length){box.innerHTML='<span class="lab">우리 게시판 거래 글</span><p class="mute">아직 이 카드 거래 글이 없어요. <a href="/#trade">팝니다·삽니다 글 올리기 →</a></p>';el.parentNode.insertBefore(box,el.nextSibling);return}
var sell=L.filter(function(p){return p.cat==='팝니다'&&p.price>0}).map(function(p){return p.price/(p.qty||1)}).sort(function(a,b){return a-b});
var mid=sell.length?sell[Math.floor(sell.length/2)]:0;
box.innerHTML='<span class="lab">우리 게시판 거래 글 '+L.length+'개'+(sell.length?' · 판매 희망가 중간값 <b>'+W(mid)+'원</b>':'')+'</span><ul class="tradel">'+L.slice(0,6).map(function(p){return '<li><a href="/#p-trade-'+esc(p.id)+'"><span class="tcat">'+esc(p.cat)+'</span> '+esc(p.title)+'</a><span>'+(p.price?W(p.price)+'원':'가격 협의')+(p.st&&p.st!=='거래중'?' · '+esc(p.st):'')+'</span></li>'}).join('')+'</ul><p class="mute">회원끼리 올린 희망 가격이에요. 거래 전 <a href="/community/">거래 안전 수칙</a>을 꼭 읽어주세요.</p>';
el.parentNode.insertBefore(box,el.nextSibling)}).catch(function(){})})();
