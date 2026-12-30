"""Архив «Зёрна дня»: собирает страницу /zerna/ из всех стенограмм (project/Lesson-*.dc.html, const ZERNA).
Вызывается из build_static.py, поэтому каждое новое зерно попадает в архив само при утренней сборке.
Использование отдельно: python3 zerna_archive.py <папка project> <папка blobs> <выходная папка сайта>
"""
import html, json, os, re, sys

BASE = 'https://stupeni-k-svetu.pages.dev/'


def collect(src, blobs):
    days = []
    for name in sorted(os.listdir(src), reverse=True):
        m = re.fullmatch(r'Lesson-(\d{4})-(\d\d)-(\d\d)(-\d+)?\.dc\.html', name)
        if not m:
            continue
        h = open(os.path.join(src, name), encoding='utf-8').read()
        z = re.search(r'const ZERNA = (\{.*?\});\n', h)
        if not z:
            continue
        data = json.loads(z.group(1))
        y, mo, d = m.group(1), m.group(2), m.group(3)
        srcline = data.get('src', '')
        title = srcline.split(' · ')[-1] if ' · ' in srcline else ''
        items = []
        for i, it in enumerate(data.get('items', []), 1):
            bid = re.search(r'[a-f0-9]{32}', it.get('img', ''))
            if not bid or not it.get('t'):
                continue
            ext = next((e for e in ('png', 'jpg', 'webp') if os.path.exists(os.path.join(blobs, bid.group(0) + '.' + e))), 'png')
            items.append({'n': i, 't': it['t'], 'img': '/_blob/' + bid.group(0), 'ext': ext})
        if items:
            days.append({'id': '%s-%s-%s%s' % (y, mo, d, m.group(4) or ''), 'date': '%s.%s.%s' % (d, mo, y),
                         'title': title, 'src': srcline, 'lesson': name, 'items': items})
    return days


PAGE = r'''<!DOCTYPE html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Зёрна дня — архив · Ступени к свету</title>
<meta name="description" content="Все «Зёрна дня» — главные мысли утренних уроков Михаэля Лайтмана в открытках. Сохраняйте, копируйте и делитесь.">
<meta property="og:title" content="Зёрна дня — архив"><meta property="og:description" content="Главные мысли утренних уроков в открытках. Берите и делитесь.">
<meta property="og:image" content="__OGIMG__"><meta property="og:url" content="__BASE__zerna/">
<link rel="manifest" href="/manifest.webmanifest"><meta name="theme-color" content="#02234C">
<link rel="icon" type="image/png" sizes="32x32" href="/app/favicon-32.png"><link rel="apple-touch-icon" href="/app/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,400;0,600;1,500&family=Manrope:wght@600;700;800&display=swap">
<style>
:root{color-scheme:light}*{box-sizing:border-box;min-width:0}
body{margin:0;background:#FBF7EF;color:#2E2117;font:17px/1.55 Lora,Georgia,serif;overflow-x:clip}
.w{max-width:1180px;margin:0 auto;padding:0 20px}
h1,h2{margin:0;line-height:1.15}button{font:inherit;cursor:pointer}
:focus-visible{outline:3px solid #F5872A;outline-offset:2px}
.hero{background:#02234C;color:#F3ECDC}
.hero .w{display:grid;grid-template-columns:1.2fr .8fr;gap:28px;align-items:center;padding-top:40px;padding-bottom:44px}
.hero h1{font-family:Manrope,sans-serif;font-weight:800;font-size:clamp(38px,6vw,62px);color:#F6D79A;display:flex;align-items:center;gap:14px}
.hero p{font-size:clamp(17px,2vw,20px);margin:14px 0 22px;max-width:34em}
.hero .stat{font-family:Manrope,sans-serif;font-weight:700;color:#F5872A;font-size:15px;letter-spacing:.02em}
.btns{display:flex;flex-wrap:wrap;gap:10px}
.b{min-height:48px;padding:0 22px;border-radius:999px;display:inline-flex;align-items:center;text-decoration:none;font-family:Manrope,sans-serif;font-weight:700;font-size:16px;border:1px solid #F6D79A;color:#F3ECDC;background:none}
.b.p{background:#F5872A;border-color:#F5872A;color:#02234C}
.art{position:relative;height:300px}.art img{position:absolute;width:220px;height:220px;border-radius:12px;box-shadow:0 18px 40px #00000066}
.art img:nth-child(1){left:6%;top:50px;transform:rotate(-8deg)}.art img:nth-child(2){left:30%;top:20px;transform:rotate(3deg);z-index:2}.art img:nth-child(3){left:52%;top:62px;transform:rotate(10deg)}
.bar{position:sticky;top:0;z-index:5;background:#FBF7EFf2;backdrop-filter:blur(6px);border-bottom:1px solid #EADFC9;padding:10px 0}
.bar .w{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.bar input{flex:1 1 260px;min-height:46px;padding:0 16px;border:1px solid #D9C9A8;border-radius:999px;font:inherit;font-size:16px;background:#fff;color:#2E2117}
.bar select{min-height:46px;padding:0 14px;border:1px solid #D9C9A8;border-radius:999px;font:inherit;font-size:16px;background:#fff;color:#2E2117;max-width:100%}
.cnt{font-size:15px;color:#6B5A4A;white-space:nowrap}
main{padding:28px 0 40px}.day{margin-bottom:40px;scroll-margin-top:80px}
.dh{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 14px;margin-bottom:14px;border-bottom:1px solid #EADFC9;padding-bottom:10px}
.dh h2{font-family:Manrope,sans-serif;font-weight:800;font-size:clamp(22px,3vw,28px);color:#02234C}
.dh .t{color:#6B5A4A;font-size:17px;font-style:italic}.dh a{margin-left:auto;color:#9C702E;font-family:Manrope,sans-serif;font-weight:700;font-size:15px;text-decoration:none}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,250px),1fr));gap:22px}
.c{scroll-margin-top:90px}.pic{display:block;width:100%;padding:0;border:0;background:none;border-radius:12px;overflow:hidden;box-shadow:0 8px 22px rgba(122,90,32,.18)}
.pic img{display:block;width:100%;height:auto;aspect-ratio:1;background:#F3EADA}
.acts{display:flex;gap:6px;margin-top:10px}.acts>*{flex:1 1 0;min-height:42px;padding:0 6px;border-radius:999px;border:1px solid #D9C9A8;background:#fff;color:#5A4320;font-family:Manrope,sans-serif;font-weight:700;font-size:13px;text-decoration:none;display:inline-flex;align-items:center;justify-content:center}
.acts>:first-child{background:#9C702E;border-color:#9C702E;color:#fff}
.empty{padding:40px 0;color:#6B5A4A;font-size:18px}
.src{border-top:1px solid #EADFC9;padding:24px 0 48px;color:#6B5A4A;font-size:16px}.src a{color:#02234C}
dialog{border:0;padding:0;background:none;max-width:none;max-height:none;width:100%;height:100%;margin:0}dialog::backdrop{background:#0a0810ee}
.lb{height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;padding:12px}
.lb img{width:min(96vw,calc(100dvh - 130px),900px);aspect-ratio:1;border-radius:10px;display:block}
.lb .cap{color:#F3ECDC;font-size:15px;text-align:center}
.lc{display:flex;flex-wrap:wrap;justify-content:center;gap:8px}.lc>*{min-height:46px;min-width:46px;padding:0 16px;border-radius:999px;border:1px solid #F6D79A;background:#1A1420;color:#F3ECDC;font-family:Manrope,sans-serif;font-weight:700;font-size:15px;text-decoration:none;display:inline-flex;align-items:center;justify-content:center}
.lc button:disabled{opacity:.35}
.toast{position:fixed;left:50%;bottom:24px;transform:translateX(-50%);background:#2E2117;color:#fff;padding:11px 20px;border-radius:999px;opacity:0;transition:opacity .2s;pointer-events:none;z-index:9}.toast.on{opacity:1}
@media(max-width:760px){.hero .w{grid-template-columns:1fr;padding-top:22px}.art{order:-1;height:190px;max-width:340px;width:100%;margin:0 auto}.art img{width:140px;height:140px}.art img:nth-child(1){top:34px}.art img:nth-child(3){top:40px}.dh a{margin-left:0}.bar{position:static}.bar input{flex-basis:100%}.bar select{flex:1 1 0}}
@media(prefers-reduced-motion:reduce){*{transition:none!important;scroll-behavior:auto!important}}
</style></head><body>
<header class="hero"><div class="w"><div>
<div class="stat">__STAT__</div>
<h1><svg aria-hidden="true" width="38" height="44" viewBox="0 0 26 30"><ellipse cx="13" cy="21" rx="6" ry="8" fill="#F6D79A"/><path d="M13 14V5" stroke="#F6D79A" stroke-width="2"/><ellipse cx="7" cy="5" rx="5" ry="3.2" fill="#F6D79A"/><ellipse cx="19" cy="3.5" rx="5.5" ry="3.2" fill="#F6D79A"/></svg>Зёрна дня</h1>
<p>Главные мысли утренних уроков Михаэля Лайтмана в открытках. Каждый день — пять зёрен. Берите их: сохраняйте, копируйте текст и отправляйте тем, кому они нужны.</p>
<div class="btns"><a class="b p" href="#box">Смотреть зёрна</a><a class="b" href="/">На главную</a></div>
</div><div class="art" aria-hidden="true">__ART__</div></div></header>
<div class="bar"><div class="w"><input id="q" type="search" placeholder="Найти зерно: вера, товарищи, молитва…" aria-label="Поиск по зёрнам"><select id="d" aria-label="Выбрать урок"><option value="">Все уроки</option></select><span class="cnt" id="cnt"></span></div></div>
<main><div class="w" id="box"></div></main>
<footer class="w"><div class="src">Дословные цитаты из утренних уроков Михаэля Лайтмана. Полные стенограммы уроков — на сайте <a href="/">«Ступени к свету»</a>.<br>Между нами о науке Каббала</div></footer>
<dialog id="dlg" aria-label="Зерно крупно"><div class="lb"><img id="li" alt=""><div class="cap" id="lcap"></div><div class="lc"><button id="lp" aria-label="Предыдущее">‹</button><button id="lcopy">Копировать</button><a id="ldl">Скачать</a><button id="lsh">Поделиться</button><button id="lx">Закрыть</button><button id="ln" aria-label="Следующее">›</button></div></div></dialog>
<div class="toast" id="toast" role="status"></div>
<script>
const D=__DATA__;
const LINK=location.origin+'/zerna/';
const $=i=>document.getElementById(i);let tt,list=[],at=0;
const all=[];D.forEach(d=>d.items.forEach(z=>{z.day=d;z.key=d.id+'-'+z.n;all.push(z)}));
const say=m=>{$('toast').textContent=m;$('toast').classList.add('on');clearTimeout(tt);tt=setTimeout(()=>$('toast').classList.remove('on'),1900)};
const txt=z=>'«'+z.t+'»\n'+z.day.src+'\n\nВсе зёрна дня: '+LINK+'#'+z.key;
const fname=z=>'Зерно дня '+z.day.date+' - '+z.n+'.'+z.ext;
const copy=z=>{try{navigator.clipboard.writeText(txt(z)).then(()=>say('Текст скопирован'),()=>say('Не получилось скопировать'))}catch(e){say('Не получилось скопировать')}};
async function share(z){
  try{const r=await fetch(z.img);const b=await r.blob();const f=new File([b],fname(z),{type:b.type||'image/png'});
    if(navigator.canShare&&navigator.canShare({files:[f]})){await navigator.share({files:[f],text:txt(z)});return}}catch(e){if(e&&e.name==='AbortError')return}
  try{if(navigator.share){await navigator.share({title:'Зерно дня',text:txt(z),url:LINK+'#'+z.key});return}}catch(e){if(e&&e.name==='AbortError')return}
  copy(z)}
function card(z){const e=document.createElement('div');e.className='c';e.id=z.key;
  e.innerHTML='<button class="pic"><img loading="lazy" width="540" height="540" alt=""></button><div class="acts"><button>Копировать</button><a>Скачать</a><button>Поделиться</button></div>';
  const i=e.querySelector('img');i.src=z.img;i.alt='Зерно дня: '+z.t;const b=e.querySelectorAll('button');b[0].setAttribute('aria-label','Открыть крупно: '+z.t);
  const a=e.querySelector('a');a.href=z.img;a.download=fname(z);b[0].onclick=()=>openZ(z);b[1].onclick=()=>copy(z);b[2].onclick=()=>share(z);return e}
const norm=s=>s.toLowerCase().replace(/ё/g,'е');
function draw(){const q=norm($('q').value.trim()),dd=$('d').value,o=$('box');o.innerHTML='';list=[];
  for(const d of D){if(dd&&d.id!==dd)continue;const its=d.items.filter(z=>!q||norm(z.t).includes(q));if(!its.length)continue;
    const s=document.createElement('section');s.className='day';s.id=d.id;
    s.innerHTML='<div class="dh"><h2></h2><span class="t"></span><a>Стенограмма урока →</a></div>';s.querySelector('h2').textContent=d.date;s.querySelector('.t').textContent=d.title;s.querySelector('a').href='/'+d.lesson;
    const g=document.createElement('div');g.className='grid';its.forEach(z=>{g.append(card(z));list.push(z)});s.append(g);o.append(s)}
  $('cnt').textContent=list.length+' '+(list.length%10==1&&list.length%100!=11?'зерно':[2,3,4].includes(list.length%10)&&![12,13,14].includes(list.length%100)?'зерна':'зёрен');
  if(!list.length)o.innerHTML='<p class="empty">Ничего не нашлось. Попробуйте другое слово.</p>'}
function show(){const z=list[at];$('li').src=z.img;$('li').alt='Зерно дня: '+z.t;$('lcap').textContent=z.day.date+' · '+z.day.title;$('ldl').href=z.img;$('ldl').download=fname(z);$('ln').disabled=at===list.length-1;$('lp').disabled=!at;history.replaceState(null,'','#'+z.key)}
function openZ(z){at=Math.max(0,list.indexOf(z));show();$('dlg').showModal()}
const go=n=>{const k=at+n;if(k>=0&&k<list.length){at=k;show()}};
$('lp').onclick=()=>go(-1);$('ln').onclick=()=>go(1);$('lx').onclick=()=>$('dlg').close();
$('lcopy').onclick=()=>copy(list[at]);$('lsh').onclick=()=>share(list[at]);
$('dlg').addEventListener('close',()=>history.replaceState(null,'',location.pathname));
$('dlg').onclick=e=>{if(e.target===$('dlg')||e.target.className==='lb')$('dlg').close()};
let sx=0;$('li').addEventListener('touchstart',e=>{sx=e.touches[0].clientX},{passive:true});$('li').addEventListener('touchend',e=>{const d=e.changedTouches[0].clientX-sx;if(Math.abs(d)>45)go(d<0?1:-1)});
document.addEventListener('keydown',e=>{if(!$('dlg').open)return;if(e.key==='ArrowLeft')go(-1);if(e.key==='ArrowRight')go(1)});
D.forEach(d=>{const o=document.createElement('option');o.value=d.id;o.textContent=d.date+(d.title?' · '+d.title:'');$('d').append(o)});
$('q').oninput=draw;$('d').onchange=()=>{draw();window.scrollTo({top:$('box').offsetTop-70})};
draw();
const h=location.hash.slice(1);if(h){const z=all.find(x=>x.key===h);if(z)setTimeout(()=>{openZ(z)},80);else{const s=$(h);if(s)setTimeout(()=>s.scrollIntoView(),80)}}
</script></body></html>
'''


def build(src, blobs, out):
    days = collect(src, blobs)
    if not days:
        return 0
    total = sum(len(d['items']) for d in days)
    first = days[0]['items']
    art = ''.join('<img src="%s" alt="" width="220" height="220">' % html.escape(z['img']) for z in first[:3])
    n = total
    word = 'зерно' if n % 10 == 1 and n % 100 != 11 else ('зерна' if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else 'зёрен')
    stat = '%d %s · %d уроков · с %s' % (n, word, len(days), days[-1]['date'])
    data = json.dumps(days, ensure_ascii=False).replace('</', '<\\/')
    page = (PAGE.replace('__DATA__', data).replace('__ART__', art).replace('__STAT__', html.escape(stat))
            .replace('__OGIMG__', BASE + first[0]['img'].lstrip('/')).replace('__BASE__', BASE))
    os.makedirs(os.path.join(out, 'zerna'), exist_ok=True)
    open(os.path.join(out, 'zerna', 'index.html'), 'w', encoding='utf-8').write(page)
    return total


if __name__ == '__main__':
    print('zerna:', build(sys.argv[1], sys.argv[2], sys.argv[3]))
