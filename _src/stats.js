/* 방문 통계: 숫자만 +1 (개인정보 저장 없음) + 운영자 패널 */
(function(){
var DB='https://yugiohportal-default-rtdb.asia-southeast1.firebasedatabase.app';
var OWN='43e19aeff4db078aef396a7ca530a8b277dcb05f24c660a99f6f0b4b98cbbfae';
function ls(k,v){try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v)}catch(e){return null}}
function ss(k,v){try{if(v===undefined)return sessionStorage.getItem(k);sessionStorage.setItem(k,v)}catch(e){return null}}
function kst(off){var d=new Date(Date.now()+9*3600e3-(off||0)*864e5);return d.toISOString().slice(0,10).replace(/-/g,'')}
var day=kst();var inc=function(n){return {'.sv':{'increment':n||1}}};
function patch(path,obj){return fetch(DB+'/'+path+'.json',{method:'PATCH',headers:{'Content-Type':'application/json'},body:JSON.stringify(obj),keepalive:true}).catch(function(){})}
function pageKey(){var p=location.pathname.replace(/index\.html$/,'').replace(/^\/|\/$/g,'');var h=(location.hash||'').slice(1).split(/[?&=]/)[0];
  var k=p?p.split('/').slice(0,2).join('-'):(h?'h-'+h:'home');return k.replace(/[^a-z0-9가-힣-]/gi,'').slice(0,40)||'home'}
function src(){var r=document.referrer||'';if(!r||r.indexOf(location.host)>=0)return 'direct';
  if(/google\./.test(r))return 'google';if(/naver\./.test(r))return 'naver';if(/daum\.|kakao/.test(r))return 'daum';
  if(/youtube\.|youtu\.be/.test(r))return 'youtube';if(/dcinside|arca\.live|ruliweb|fmkorea|instiz|theqoo/.test(r))return 'community';if(/bing\./.test(r))return 'bing';return 'etc'}
var owner=false;
try{var m=location.hash.match(/owner=([0-9a-f]{6,40})/);if(m){ls('yp-owner',m[1]);history.replaceState(null,'',location.pathname+location.search)}}catch(e){}
function sha(s){return crypto.subtle.digest('SHA-256',new TextEncoder().encode(s)).then(function(b){return Array.from(new Uint8Array(b)).map(function(x){return x.toString(16).padStart(2,'0')}).join('')})}
function count(){
  if(owner)return; // 운영자 본인 방문은 세지 않음
  var o={pv:inc()};
  if(!ss('yp-sess')){ss('yp-sess','1');o['s_'+src()]=inc();
    var last=ls('yp-last');if(last!==day){o.uv=inc();if(last)o.ret=inc();ls('yp-last',day)}}
  patch('stats/d/'+day,o);
  var pk={};pk[pageKey()]=inc();patch('stats/p/'+day,pk)}
// 체류 시간(초, 페이지당 최대 600)
var t0=Date.now(),sent=false,acc=0;function leave(){if(owner||!t0)return;var s=Math.round((Date.now()-t0)/1000);t0=0;s=Math.min(1800-acc,s);if(s<1)return;acc+=s;var o={dur:inc(s)};if(!sent){sent=true;o.durn=inc()}patch('stats/d/'+day,o)}
document.addEventListener('visibilitychange',function(){if(document.visibilityState==='visible'&&!t0)t0=Date.now()});
addEventListener('pagehide',leave);document.addEventListener('visibilitychange',function(){if(document.visibilityState==='hidden')leave()});
// 지금 보는 사람: 세션 id에 시각만 기록
var sid=ss('yp-sid')||(Math.random().toString(36).slice(2,12));ss('yp-sid',sid);
function ping(){if(owner)return;var o={};o[sid]={'.sv':'timestamp'};patch('stats/on',o)}
var h0=location.hash;addEventListener('hashchange',function(){if(location.hash!==h0&&!owner){h0=location.hash;var pk={};pk[pageKey()]=inc();patch('stats/p/'+day,pk);patch('stats/d/'+day,{pv:inc()})}});
var code=ls('yp-owner');
(code?sha(code):Promise.resolve('')).then(function(h){owner=(h===OWN);count();ping();setInterval(ping,60000);if(owner)panel()});
function g(p,q){return fetch(DB+'/'+p+'.json'+(q?'?'+q:'')).then(function(r){return r.json()}).catch(function(){return null})}
function W(n){return (n||0).toLocaleString('ko-KR')}
function panel(){
  var box=document.createElement('div');box.id='ypstat';
  box.style.cssText='position:fixed;right:14px;bottom:14px;z-index:9999;width:300px;max-height:80vh;overflow:auto;background:#111318;color:#e8e8ea;border:1px solid #e5484d;border-radius:10px;padding:12px 14px;font:13px/1.55 "Noto Sans KR",sans-serif;box-shadow:0 8px 30px rgba(0,0,0,.5)';
  box.innerHTML='<b style="color:#e5484d">운영자 통계</b> <small style="color:#999">(회장님만 보임)</small><button style="float:right;background:none;border:0;color:#999;cursor:pointer" onclick="this.parentNode.style.display=\'none\'">닫기</button><div id="ypsb">불러오는 중…</div>';
  document.body.appendChild(box);
  var days=[];for(var i=0;i<7;i++)days.push(kst(i));
  Promise.all([g('stats/d'),g('stats/p/'+day),g('stats/on','orderBy=%22$value%22&startAt='+(Date.now()-300000))]).then(function(r){
    var D=r[0]||{},P=r[1]||{},ON=r[2]||{};var t=D[day]||{},y=D[kst(1)]||{};
    var tot=0,totpv=0;Object.keys(D).forEach(function(k){tot+=D[k].uv||0;totpv+=D[k].pv||0});
    var srcs=['google','naver','daum','direct','community','youtube','bing','etc'].map(function(s){return [s,t['s_'+s]||0]}).filter(function(x){return x[1]}).sort(function(a,b){return b[1]-a[1]});
    var nm={google:'구글',naver:'네이버',daum:'다음',direct:'직접',community:'커뮤니티',youtube:'유튜브',bing:'빙',etc:'기타'};
    var top=Object.keys(P).map(function(k){return [k,P[k]]}).sort(function(a,b){return b[1]-a[1]}).slice(0,8);
    var avg=t.durn?Math.round(t.dur/t.durn):0;
    var row=function(a,b){return '<div style="display:flex;justify-content:space-between"><span>'+a+'</span><b>'+b+'</b></div>'};
    var h=row('지금 보는 사람',Object.keys(ON).length+'명')+row('오늘 방문',W(t.uv)+'명 (어제 '+W(y.uv)+')')+row('오늘 페이지뷰',W(t.pv))+row('다시 온 사람',W(t.ret)+'명')+row('평균 체류',avg+'초')+row('누적 방문자',W(tot)+'명')+row('누적 페이지뷰',W(totpv));
    h+='<div style="margin-top:8px;color:#999">유입 (오늘)</div>'+(srcs.length?srcs.map(function(s){return row(nm[s[0]],W(s[1]))}).join(''):'<div>-</div>');
    h+='<div style="margin-top:8px;color:#999">인기 페이지 (오늘)</div>'+(top.length?top.map(function(x){return row(x[0],W(x[1]))}).join(''):'<div>-</div>');
    var TL={'life-calculator':'라이프 계산기','pack-sim':'팩 시뮬레이터','hand-calculator':'확률 계산기','card-search':'카드 검색 안내','deck-recommend':'덱 추천','h-deck':'덱 빌더','h-mycol':'내 컬렉션','h-cards':'카드 검색','quiz':'카드 퀴즈','new-cards-2026':'2026 신규 카드','ban-history':'금제 이력'};
    var tools=Object.keys(TL).filter(function(k){return P[k]}).map(function(k){return [TL[k],P[k]]}).sort(function(a,b){return b[1]-a[1]});
    var rec=Object.keys(P).filter(function(k){return /^recipe-/.test(k)}).reduce(function(a,k){return a+(+P[k]||0)},0),gd=Object.keys(P).filter(function(k){return /^guide-/.test(k)}).reduce(function(a,k){return a+(+P[k]||0)},0),cd=Object.keys(P).filter(function(k){return /^card-/.test(k)}).reduce(function(a,k){return a+(+P[k]||0)},0);
    h+='<div style="margin-top:8px;color:#999">도구 사용 (오늘)</div>'+(tools.length?tools.map(function(x){return row(x[0],W(x[1]))}).join(''):'<div>-</div>')+row('덱 레시피 페이지 합계',W(rec))+row('가이드 합계',W(gd))+row('카드 페이지 합계',W(cd));
    h+='<div style="margin-top:8px;color:#999">최근 7일 방문</div>'+days.slice().reverse().map(function(d){var v=(D[d]||{}).uv||0;return '<div style="display:flex;gap:6px;align-items:center"><span style="width:38px">'+d.slice(4,6)+'/'+d.slice(6)+'</span><i style="display:block;height:7px;background:#e5484d;border-radius:3px;width:'+Math.min(180,v)+'px"></i><span>'+v+'</span></div>'}).join('');
    document.getElementById('ypsb').innerHTML=h;Promise.all(['decks','trade','talk'].map(function(b){return g('posts/'+b,'orderBy=%22ts%22&limitToLast=100').then(function(j){return [b,j||{}]})})).then(function(R){var t0=new Date(new Date(Date.now()+9*3600e3).toISOString().slice(0,10)+'T00:00:00+09:00').getTime();var nm2={decks:'덱',trade:'거래',talk:'토론'};var nw=[],rep=[];R.forEach(function(x){var b=x[0];Object.keys(x[1]).forEach(function(k){var p=x[1][k];if(p.del)return;if(p.ts>=t0)nw.push(b);if((p.rp||0)>0)rep.push('<a style="display:block;color:#e8e8ea" href="/#p-'+b+'-'+k+'">['+nm2[b]+'] '+String(p.title).replace(/</g,'&lt;').slice(0,24)+' <b style="color:#e5484d">신고 '+p.rp+'</b></a>')})});
 var el=document.createElement('div');el.innerHTML='<div style="margin-top:8px;color:#999">게시판 (오늘 새 글 '+nw.length+'개)</div>'+['decks','trade','talk'].map(function(b){return row(nm2[b],nw.filter(function(x){return x===b}).length+'개')}).join('')+'<div style="margin-top:8px;color:#999">신고 쌓인 글</div>'+(rep.length?rep.join(''):'<div>없음</div>');document.getElementById('ypsb').appendChild(el)});g('stats/on','orderBy=%22$value%22&endAt='+(Date.now()-86400000)+'&limitToFirst=500').then(function(old){if(old&&Object.keys(old).length){var o={};Object.keys(old).forEach(function(k){o[k]=null});patch('stats/on',o)}});window.__ypstat={today:t,total:tot,online:Object.keys(ON).length}})}
})();
/* 앱 설치(PWA) */
(function(){
  if('serviceWorker' in navigator){addEventListener('load',function(){navigator.serviceWorker.register('/sw.js').catch(function(){})})}
  var dp=null;
  function btns(){return document.querySelectorAll('[data-install]')}
  addEventListener('beforeinstallprompt',function(e){e.preventDefault();dp=e;btns().forEach(function(b){b.hidden=false})});
  var ios=/iphone|ipad|ipod/i.test(navigator.userAgent)&&!window.navigator.standalone;
  if(ios)addEventListener('load',function(){btns().forEach(function(b){b.hidden=false})});
  document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('[data-install]');if(!b)return;e.preventDefault();
    if(dp){dp.prompt();dp.userChoice.finally(function(){dp=null;btns().forEach(function(x){x.hidden=true})})}
    else if(ios){var m=document.getElementById('iosinst');if(m)m.hidden=!m.hidden}});
})();
// 공유하기 버튼 (카톡·문자 등 휴대폰 공유, 안 되면 주소 복사)
document.addEventListener('click',function(ev){var b=ev.target.closest&&ev.target.closest('[data-share]');if(!b)return;ev.preventDefault();
var t=document.title.replace(/ \| 유희왕 정보포털$/,''),u=location.href.split('#')[0];
if(navigator.share){navigator.share({title:t,url:u}).catch(function(){});return}
(navigator.clipboard?navigator.clipboard.writeText(u):Promise.reject()).then(function(){b.textContent='주소 복사됨 ✓';setTimeout(function(){b.textContent='공유하기'},2000)}).catch(function(){prompt('아래 주소를 복사하세요',u)})});
// 표 정렬: 행이 6개 이상인 표는 제목 칸을 누르면 정렬 (숫자는 숫자로)
(function(){function num(t){var m=String(t).replace(/,/g,'').match(/-?\d+(\.\d+)?/);return m?parseFloat(m[0]):null}
document.querySelectorAll('table.tb').forEach(function(tb){var th=tb.querySelectorAll('thead th'),tbody=tb.tBodies[0];if(!th.length||!tbody||tbody.rows.length<6)return;
th.forEach(function(h,ci){h.style.cursor='pointer';h.title='눌러서 정렬';var dir=0;h.addEventListener('click',function(){var rows=[].slice.call(tbody.rows);
var allNum=rows.every(function(r){var c=r.cells[ci];return !c||num(c.textContent)!==null||c.textContent.trim()==='-'});if(!dir)dir=allNum?-1:1;
rows.sort(function(a,b){var x=a.cells[ci]?a.cells[ci].textContent.trim():'',y=b.cells[ci]?b.cells[ci].textContent.trim():'';if(allNum){var nx=num(x),ny=num(y);nx=nx===null?-1e15:nx;ny=ny===null?-1e15:ny;return (nx-ny)*dir}return x.localeCompare(y,'ko')*dir});
dir=-dir;rows.forEach(function(r){tbody.appendChild(r)});th.forEach(function(o){o.removeAttribute('aria-sort')});h.setAttribute('aria-sort',dir<0?'ascending':'descending')})})})})();
// 실제 조회수 표시: 카드·덱 레시피 페이지에서 최근 이틀 조회가 3회 이상일 때만
(function(){var m=location.pathname.match(/^\/(card|recipe)\/([^\/]+)\/?$/);if(!m)return;var key=(m[1]+'-'+m[2]).replace(/[^a-z0-9가-힣-]/gi,'').slice(0,40);
var DB='https://yugiohportal-default-rtdb.asia-southeast1.firebasedatabase.app';function kd(o){return new Date(Date.now()+9*3600e3-o*864e5).toISOString().slice(0,10).replace(/-/g,'')}
Promise.all([0,1].map(function(o){return fetch(DB+'/stats/p/'+kd(o)+'/'+key+'.json').then(function(r){return r.ok?r.json():0}).catch(function(){return 0})})).then(function(v){var n=(+v[0]||0)+(+v[1]||0);if(n<3)return;
var h=document.querySelector('.ch h1, .phead h1');if(!h)return;var b=document.createElement('p');b.className='viewc';b.textContent='👀 최근 이틀 동안 '+n+'번 조회됐어요';h.parentNode.insertBefore(b,h.nextSibling)})})();
