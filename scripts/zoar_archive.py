"""Страница «Книга Зоар в открытках» (/zoar/): все отрывки ZOHAR_Q из project/Main.dc.html сеткой.
Вызывается из build_static.py. Чтобы добавить открытку: новая строка в ZOHAR_Q (в макете и в project/)
и картинка static/zoar/zoar-NN.jpg (NN — номер по порядку). Миниатюры static/zoar/thumbs/ не обязательны.
"""
import html, json, os, re, sys

# темы для кнопок на /zoar/ (#lyubov, #edinstvo, #molitva) и отрывки, которые не показываем (11 — «Новый Зоар»)
THEMES = {1: 'lyubov', 2: 'lyubov', 6: 'lyubov', 12: 'lyubov', 3: 'edinstvo', 5: 'edinstvo', 8: 'edinstvo', 14: 'edinstvo', 4: 'molitva', 7: 'molitva'}
HIDE = {11}

BASE = 'https://stupeni-k-svetu.pages.dev/'


def collect(src, static_zoar):
    s = open(os.path.join(src, 'Main.dc.html'), encoding='utf-8').read()
    start = s.index('const ZOHAR_Q = [')
    block = s[start:s.index('];', start)]
    out = []
    for i, (t, src_) in enumerate(re.findall(r'\{ t: "((?:[^"\\]|\\.)*)", s: "((?:[^"\\]|\\.)*)" \}', block), 1):
        if i in HIDE:
            continue
        nn = '%02d' % i
        img = 'zoar-%s.jpg' % nn
        if not os.path.exists(os.path.join(static_zoar, img)):
            continue
        thumb = 'thumbs/' + img if os.path.exists(os.path.join(static_zoar, 'thumbs', img)) else img
        out.append({'n': i, 't': json.loads('"%s"' % t), 's': json.loads('"%s"' % src_), 'img': img, 'th': thumb, 'th2': THEMES.get(i, '')})
    return out


PAGE = r'''<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Книга Зоар в открытках · Ступени к свету</title>
<meta name="description" content="Отрывки из Книги Зоар в открытках: выберите, сохраните и отправьте близким.">
<meta property="og:title" content="Книга Зоар в открытках"><meta property="og:description" content="Отрывки из Книги Зоар: выберите открытку и поделитесь.">
<meta property="og:image" content="__BASE__zoar/zoar-01.jpg"><meta property="og:url" content="__BASE__zoar/">
<link rel="manifest" href="/manifest.webmanifest"><meta name="theme-color" content="#02234C">
<link rel="icon" type="image/png" sizes="32x32" href="/app/favicon-32.png"><link rel="apple-touch-icon" href="/app/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,400;0,600;1,500&family=Manrope:wght@600;700;800&display=swap">
<style>
:root{color-scheme:light}*{box-sizing:border-box;min-width:0}
body{margin:0;background:#F3F6FA;color:#14233A;font:17px/1.55 Lora,Georgia,serif;overflow-x:clip}
.w{max-width:1180px;margin:0 auto;padding:0 20px}h1,h2{margin:0;line-height:1.15}button{font:inherit;cursor:pointer}
:focus-visible{outline:3px solid #F5872A;outline-offset:2px}
.hero{background:#02234C;color:#EAF0F7}.hero .w{padding-top:36px;padding-bottom:34px}
.k{font-family:Manrope,sans-serif;font-weight:800;font-size:13px;letter-spacing:.08em;color:#F5872A}
.hero h1{font-family:Manrope,sans-serif;font-weight:800;font-size:clamp(34px,5.4vw,54px);color:#FFFFFF;margin:6px 0 10px}
.hero p{max-width:36em;margin:0 0 20px;font-size:clamp(17px,2vw,19px)}
.btns{display:flex;flex-wrap:wrap;gap:10px}.b{min-height:46px;padding:0 20px;border-radius:999px;display:inline-flex;align-items:center;text-decoration:none;font-family:Manrope,sans-serif;font-weight:700;font-size:15px;border:1px solid #5B7896;color:#fff;background:none}.b.p{background:#F5872A;border-color:#F5872A;color:#02234C}
.bar{position:sticky;top:0;z-index:5;background:#F3F6FAf2;backdrop-filter:blur(6px);border-bottom:1px solid #D3DEEC;padding:10px 0}
.bar .w{display:flex;gap:12px;align-items:center}.bar input{flex:1;min-height:46px;padding:0 16px;border:1px solid #C9D7E6;border-radius:999px;font:inherit;font-size:16px;background:#fff}
.cnt{font-size:15px;color:#50637D;white-space:nowrap}
.bar .th{flex-wrap:wrap;gap:8px;margin-top:10px}.th button{min-height:44px;padding:0 16px;border-radius:999px;border:1px solid #C9D7E6;background:#fff;color:#02234C;font:700 14px Manrope,sans-serif}.th button[aria-pressed=true]{background:#02234C;border-color:#02234C;color:#fff}
main{padding:26px 0 40px}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,220px),1fr));gap:20px}
.c{scroll-margin-top:80px;display:flex;flex-direction:column;gap:8px}
.pic{position:relative;display:block;width:100%;padding:0;border:0;background:none;border-radius:12px;overflow:hidden;box-shadow:0 6px 18px rgba(2,35,76,.16)}
.pic img{display:block;width:100%;height:auto;aspect-ratio:1;background:#2B3F66}
.num{position:absolute;left:8px;top:8px;background:rgba(2,35,76,.85);color:#fff;font:800 12px/1 Manrope,sans-serif;padding:5px 9px;border-radius:999px}
.c .s{font-size:14px;color:#50637D;line-height:1.35}
.acts{display:flex;gap:6px}.acts>*{flex:1 1 0;min-height:40px;padding:0 6px;border-radius:999px;border:1px solid #C9D7E6;background:#fff;color:#02234C;font:700 13px Manrope,sans-serif;text-decoration:none;display:inline-flex;align-items:center;justify-content:center}
.acts>:first-child{background:#02234C;border-color:#02234C;color:#fff}
.empty{padding:30px 0;color:#50637D;font-size:18px}
.src{border-top:1px solid #D3DEEC;padding:22px 0 44px;color:#50637D;font-size:16px}.src a{color:#02234C}
dialog{border:0;padding:0;background:none;max-width:none;max-height:none;width:100%;height:100%;margin:0}dialog::backdrop{background:#020f22f0}
.lb{height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;padding:12px}
.lb img{width:min(96vw,calc(100dvh - 140px),860px);aspect-ratio:1;border-radius:12px;display:block}
.cap{color:#C9D7E6;font:700 14px Manrope,sans-serif;text-align:center}
.lc{display:flex;flex-wrap:wrap;justify-content:center;gap:8px}.lc>*{min-height:46px;min-width:46px;padding:0 16px;border-radius:999px;border:1px solid #8FA9C6;background:#02234C;color:#fff;font:700 15px Manrope,sans-serif;text-decoration:none;display:inline-flex;align-items:center;justify-content:center}
.lc button:disabled{opacity:.35}
.toast{position:fixed;left:50%;bottom:24px;transform:translateX(-50%);background:#14233A;color:#fff;padding:11px 20px;border-radius:999px;opacity:0;transition:opacity .2s;pointer-events:none;z-index:9}.toast.on{opacity:1}
@media(max-width:560px){.grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}.c .s{display:none}.acts{flex-direction:column}.acts>*{min-height:38px}}
@media(prefers-reduced-motion:reduce){*{transition:none!important}}
</style></head><body>
<header class="hero"><div class="w"><div class="k">КНИГА ЗОАР</div><h1>Книга Зоар в открытках</h1>
<p>Отрывки из Книги Зоар с комментарием «Сулам». Нажмите на открытку, чтобы открыть её крупно, сохраните и отправьте тем, кто дорог.</p>
<div class="btns"><a class="b p" href="#box">Смотреть открытки</a><a class="b" href="/">На главную</a></div></div></header>
<div class="bar"><div class="w"><input id="q" type="search" placeholder="Найти по слову: любовь, молитва, единство…" aria-label="Поиск по отрывкам"></div><div class="w th" id="th"><button data-t="">Все</button><button data-t="lyubov">О любви</button><button data-t="edinstvo">О единстве</button><button data-t="molitva">О молитве</button></div></div>
<main><div class="w"><div class="grid" id="box"></div></div></main>
<footer class="w"><div class="src">Отрывки из Книги Зоар с комментарием «Сулам», издание Международной академии каббалы.<br>Между нами о науке Каббала · <a href="/">Ступени к свету</a></div></footer>
<dialog id="dlg" aria-label="Открытка крупно"><div class="lb"><img id="li" alt=""><div class="cap" id="lcap"></div><div class="lc"><button id="lp" aria-label="Предыдущая">‹</button><a id="ldl">Скачать</a><button id="lcp">Копировать</button><button id="lsh">Поделиться</button><button id="lx">Закрыть</button><button id="ln" aria-label="Следующая">›</button></div></div></dialog>
<div class="toast" id="toast" role="status"></div>
<script>
const Z=__DATA__,LINK=location.origin+'/zoar/';
const $=i=>document.getElementById(i);let tt,list=Z,at=0,tema='';
const say=m=>{$('toast').textContent=m;$('toast').classList.add('on');clearTimeout(tt);tt=setTimeout(()=>$('toast').classList.remove('on'),1900)};
const txt=z=>z.t+'\n\n'+z.s+'\n'+LINK+'#'+z.n;
const fname=z=>'Книга Зоар - отрывок '+String(z.n).padStart(2,'0')+'.jpg';
const copy=z=>{try{navigator.clipboard.writeText(txt(z)).then(()=>say('Текст скопирован'),()=>say('Не получилось скопировать'))}catch(e){say('Не получилось скопировать')}};
async function share(z){try{const b=await (await fetch(z.img)).blob();const f=new File([b],fname(z),{type:'image/jpeg'});if(navigator.canShare&&navigator.canShare({files:[f]})){await navigator.share({files:[f],text:z.s+' · '+LINK});return}}catch(e){if(e&&e.name==='AbortError')return}
  try{if(navigator.share){await navigator.share({title:'Книга Зоар',text:txt(z)});return}}catch(e){if(e&&e.name==='AbortError')return}copy(z)}
function card(z){const e=document.createElement('div');e.className='c';e.id=String(z.n);
  e.innerHTML='<button class="pic"><img loading="lazy" width="440" height="440" alt=""></button><div class="s"></div><div class="acts"><a>Скачать</a><button>Копировать</button><button>Поделиться</button></div>';
  const i=e.querySelector('img');i.src=z.th;i.alt=z.t;e.querySelector('.s').textContent=z.s;
  const p=e.querySelector('.pic');p.setAttribute('aria-label','Открыть крупно: '+z.s);p.onclick=()=>openZ(z);
  const a=e.querySelector('a');a.href=z.img;a.download=fname(z);const b=e.querySelectorAll('.acts button');b[0].onclick=()=>copy(z);b[1].onclick=()=>share(z);return e}
const norm=s=>s.toLowerCase().replace(/ё/g,'е');
const word=n=>n%10==1&&n%100!=11?'открытка':[2,3,4].includes(n%10)&&![12,13,14].includes(n%100)?'открытки':'открыток';
function draw(){const q=norm($('q').value.trim());list=Z.filter(z=>(!tema||z.th2===tema)&&(!q||norm(z.t+' '+z.s).includes(q)));document.querySelectorAll('#th button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.t===tema));const o=$('box');o.innerHTML='';list.forEach(z=>o.append(card(z)));
  if(!list.length)o.innerHTML='<p class="empty">Ничего не нашлось. Попробуйте другое слово.</p>'}
function show(){const z=list[at];$('li').src=z.img;$('li').alt=z.t;$('lcap').textContent=z.s;$('ldl').href=z.img;$('ldl').download=fname(z);$('lp').disabled=!at;$('ln').disabled=at===list.length-1;history.replaceState(null,'','#'+z.n)}
function openZ(z){at=Math.max(0,list.indexOf(z));show();$('dlg').showModal()}
const go=d=>{const k=at+d;if(k>=0&&k<list.length){at=k;show()}};
$('lp').onclick=()=>go(-1);$('ln').onclick=()=>go(1);$('lx').onclick=()=>$('dlg').close();$('lcp').onclick=()=>copy(list[at]);$('lsh').onclick=()=>share(list[at]);
$('dlg').addEventListener('close',()=>history.replaceState(null,'',location.pathname+(tema?'#'+tema:'')));
$('dlg').onclick=e=>{if(e.target===$('dlg')||e.target.className==='lb')$('dlg').close()};
let sx=0;$('li').addEventListener('touchstart',e=>{sx=e.touches[0].clientX},{passive:true});$('li').addEventListener('touchend',e=>{const d=e.changedTouches[0].clientX-sx;if(Math.abs(d)>45)go(d<0?1:-1)});
document.addEventListener('keydown',e=>{if(!$('dlg').open)return;if(e.key==='ArrowLeft')go(-1);if(e.key==='ArrowRight')go(1)});
$('q').oninput=draw;
const setT=t=>{tema=t;$('q').value='';history.replaceState(null,'',location.pathname+(t?'#'+t:''));draw()};document.querySelectorAll('#th button').forEach(b=>b.onclick=()=>setT(b.dataset.t));
const h0=location.hash.slice(1);if(['lyubov','edinstvo','molitva'].includes(h0))tema=h0;draw();
const h=+location.hash.slice(1);if(h){const z=Z.find(x=>x.n===h);if(z)setTimeout(()=>openZ(z),80)}
</script></body></html>
'''


def build(src, static_zoar, out):
    items = collect(src, static_zoar)
    if not items:
        return 0
    n = len(items)
    word = 'открытка' if n % 10 == 1 and n % 100 != 11 else ('открытки' if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else 'открыток')
    page = (PAGE.replace('__DATA__', json.dumps(items, ensure_ascii=False).replace('</', '<\\/'))
            .replace('__COUNT__', html.escape('%d %s' % (n, word)).upper()).replace('__BASE__', BASE))
    os.makedirs(os.path.join(out, 'zoar'), exist_ok=True)
    open(os.path.join(out, 'zoar', 'index.html'), 'w', encoding='utf-8').write(page)
    return n


if __name__ == '__main__':
    print('zoar:', build(sys.argv[1], sys.argv[2], sys.argv[3]))
