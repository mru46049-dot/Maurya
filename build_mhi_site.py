from pathlib import Path
import re, base64, json, shutil
from PIL import Image
from io import BytesIO

source = Path('/home/ubuntu/upload/HomeInteriorDesign&CustomWoodworkinGreaterFaridabad_MauryaHomeInteriorandWoodWorks.html')
out = Path('/home/ubuntu/MauryaHomeInteriorGitHubPages')
if out.exists():
    shutil.rmtree(out)
out.mkdir(parents=True)
html = source.read_text()

# Extract the embedded JPEGs into optimized, standalone WebP files.
line = html.splitlines()[112]
encoded = dict((key, payload) for key, mime, payload in re.findall(r'(i\d+):"data:image/([^;]+);base64,([^"]+)"', line))
asset_names = {
    'i1': 'logo.webp',
    'i2': 'walnut-sideboard.webp',
    'i3': 'tufted-bed.webp',
    'i4': 'slatted-ceiling.webp',
    'i5': 'living-room-brass-partition.webp',
    'i6': 'backlit-tv-display.webp',
    'i9': 'pooja-console.webp',
    'i10': 'veneer-tv-wall.webp',
    'i11': 'modular-kitchen.webp',
}
for key, filename in asset_names.items():
    raw = base64.b64decode(encoded[key])
    im = Image.open(BytesIO(raw)).convert('RGB')
    im.save(out / filename, 'WEBP', quality=84, method=6)

# Remove the huge base64 payload from the page and switch all defaults to root-relative files.
html = re.sub(r'const IMG=\{.*?\};', 'const IMG=' + json.dumps(asset_names, ensure_ascii=False, separators=(',', ':')) + ';', html, count=1)
html = html.replace('const PHONE="919210468861",PAYMENT_ENABLED=false;', 'const PHONE="919210468861",PAYMENT_ENABLED=false;')
html = html.replace('const wa=t=>"https://wa.me/"+PHONE+"?text="+encodeURIComponent(t);', '''const wa=t=>"https://wa.me/"+PHONE+"?text="+encodeURIComponent(t);
const uploadPath=name=>"./"+encodeURIComponent(name);
const imageSource=key=>IMG[key]?uploadPath(IMG[key]):key;
const escapeHTML=value=>String(value).replace(/[&<>"']/g,ch=>({"&":"&amp;","<":"&lt;",">":"&gt;","\\\"":"&quot;","'":"&#39;"}[ch]));''')
# Replace the image initializers and all static/dynamic image consumers with one path helper.
html = html.replace('$("#logo").src=IMG.i1;$("#heroimg").src=IMG.i5;$("#aimg").src=IMG.i2;', '$("#logo").src=imageSource("i1");$("#heroimg").src=imageSource("i5");$("#aimg").src=imageSource("i2");')
html = html.replace('src="${IMG[i]}" alt="${n}" loading="lazy"', 'src="${imageSource(i)}" alt="${escapeHTML(n)}" loading="lazy" decoding="async"')
html = html.replace('let gf="All Projects",cur=[];', 'const GAL_EXTRA=[];let gf="All Projects",cur=[];')
old_gal = 'function gal(){$("#gc").innerHTML=gcats.map(c=>`<button class="chip ${c==gf?\'on\':\'\'}" onclick="gf=\'${c}\';gal()">${c}</button>`).join("");\ncur=GAL.filter(g=>gf=="All Projects"||g[2].includes(gf));$("#gg").innerHTML=cur.map((g,k)=>`<figure onclick="lbx(1,${k})"><img src="${IMG[g[0]]}" alt="${g[1]}" loading="lazy"><figcaption>${g[1]}</figcaption></figure>`).join("")||"<p>No projects in this category yet.</p>"}'
new_gal = '''function gal(){$("#gc").innerHTML=gcats.map(c=>`<button class="chip ${c==gf?'on':''}" onclick="gf='${c}';gal()">${c}</button>`).join("");
const all=GAL.concat(GAL_EXTRA);cur=all.filter(g=>gf=="All Projects"||g[2].includes(gf));$("#gg").innerHTML=cur.map((g,k)=>`<figure role="button" tabindex="0" aria-label="View ${escapeHTML(g[1])}" onclick="lbx(1,${k})" onkeydown="if(event.key==='Enter'||event.key===' '){event.preventDefault();lbx(1,${k})}"><img src="${imageSource(g[0])}" alt="${escapeHTML(g[1])}" loading="lazy" decoding="async"><figcaption>${escapeHTML(g[1])}</figcaption></figure>`).join("")||"<p>No projects in this category yet.</p>"}
function categorizeUpload(filename){const s=filename.toLowerCase();const c=[];if(/kitchen/.test(s))c.push("Kitchens");if(/bed|bedroom|ceiling/.test(s))c.push("Bedrooms");if(/living|sofa|partition|tv/.test(s))c.push("Living Rooms");if(/wardrobe|cupboard/.test(s))c.push("Wardrobes");if(/wood|wall|panel|door|pooja|carving|furniture/.test(s))c.push("Custom Wood Work");return c.length?c:["Custom Wood Work"]}
function uploadLabel(filename){return filename.replace(/\\.[^.]+$/,'').replace(/[_-]+/g,' ').replace(/\\s+/g,' ').trim().replace(/\\b\\w/g,ch=>ch.toUpperCase())||"Interior project"}
async function discoverRootImages(){try{const response=await fetch("./asset-manifest.json",{cache:"no-store"});if(!response.ok)return;const manifest=await response.json();const files=Array.isArray(manifest.images)?manifest.images:[];const used=new Set(Object.values(IMG));const hero=files.find(name=>/^hero(?:[-_.]|$)/i.test(name));const logo=files.find(name=>/^logo(?:[-_.]|$)/i.test(name));const about=files.find(name=>/^about(?:[-_.]|$)/i.test(name));if(hero)$("#heroimg").src=uploadPath(hero);if(logo)$("#logo").src=uploadPath(logo);if(about)$("#aimg").src=uploadPath(about);for(const name of files){if(used.has(name)||/^(hero|logo|about)(?:[-_.]|$)/i.test(name))continue;GAL_EXTRA.push([uploadPath(name),uploadLabel(name),categorizeUpload(name)])}if(GAL_EXTRA.length)gal()}catch(error){console.info("Optional root image manifest is unavailable; using built-in project photos.")}}
'''
if old_gal not in html:
    raise SystemExit('Could not find original gallery function')
html = html.replace(old_gal, new_gal)
html = html.replace('$("#li").src=IMG[cur[li][0]];', '$("#li").src=imageSource(cur[li][0]);')
html = html.replace('<img src="${IMG[p.i]}" alt="${p.n}">', '<img src="${imageSource(p.i)}" alt="${escapeHTML(p.n)}" loading="lazy" decoding="async">')
html = html.replace('<img src="${IMG[p.i]}" alt="">', '<img src="${imageSource(p.i)}" alt="" loading="lazy" decoding="async">')
html = html.replace('gal();shop();rc();', 'gal();shop();rc();discoverRootImages();')

# Browser, search snippet, caching and responsive refinements.
html = html.replace('<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">', '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n<meta name="theme-color" content="#3b2418">\n<meta name="color-scheme" content="light dark">')
html = html.replace('<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600;700&family=Jost:wght@400;500;600&display=swap" rel="stylesheet">', '<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600;700&family=Jost:wght@400;500;600&display=swap" rel="stylesheet">\n<meta property="og:type" content="website">\n<meta property="og:title" content="Home Interior Design &amp; Custom Woodwork in Greater Faridabad">\n<meta property="og:description" content="Made-to-measure furniture and interior woodwork in Greater Faridabad: kitchens, wardrobes, TV units, doors and complete home interiors.">')
html = html.replace('<img id="heroimg" alt="Luxury living room with wooden furniture and brass partition">', '<img id="heroimg" alt="Luxury living room with wooden furniture and brass partition" fetchpriority="high" decoding="async">')
html = html.replace('<img id="logo" alt="MHI logo">', '<img id="logo" alt="Maurya Home Interior and Wood Works logo" width="46" height="46" decoding="async">')
html = html.replace('<img id="aimg" alt="Wooden sideboard with fluted wall panelling and round mirrors" style=', '<img id="aimg" alt="Wooden sideboard with fluted wall panelling and round mirrors" loading="lazy" decoding="async" style=')
responsive = '''
/* Responsive polish and resilient image layout */
:root{scrollbar-gutter:stable}
body{overflow-x:hidden}
img{height:auto}
.hero img{height:100%;object-fit:cover}
.nav img{object-fit:contain;background:var(--cream)}
.grid{grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr))}
.gal figure:focus-visible{outline:3px solid var(--gold);outline-offset:3px}
.btn,.chip,.cartb,.menu{touch-action:manipulation}
@media(max-width:900px){.hero{min-height:76svh}.nav nav{gap:14px}}
@media(max-width:700px){sec,section{padding:64px 0}.hero{min-height:70svh;padding:72px 0}.hero p{font-size:1.08rem}.gal{columns:2 220px}.reg{grid-template-columns:1fr 1fr}.mb{grid-template-columns:1fr}.mb img{height:240px}}
@media(max-width:520px){.w{padding-left:16px;padding-right:16px}.nav{gap:10px;height:64px}.nav img{width:40px;height:40px}.brand{font-size:1rem;gap:8px}.menu{font-size:24px;padding:6px}.cartb{font-size:13px;padding:7px 9px}.nav nav{top:64px}.hero{min-height:68svh;padding:64px 0}.hero h1{font-size:clamp(2.25rem,11vw,3.2rem)!important}.hero .row{align-items:stretch}.hero .row .btn{flex:1 1 100%;text-align:center}.gal{columns:1}.reg{grid-template-columns:1fr 1fr}.fl{width:54px;height:54px;right:14px}}
@media(max-width:360px){.brand{font-size:.9rem}.nav img{width:36px;height:36px}.cartb{padding:6px 7px}.reg{grid-template-columns:1fr}}
@supports not (height:100svh){@media(max-width:900px){.hero{min-height:76vh}}}
'''
html = html.replace('</style>', responsive + '</style>')
# Keep generated HTML readable enough to maintain while preserving all existing content and behavior.
(out / 'index.html').write_text(html)

# Starter manifest; the deployment workflow regenerates this after each push.
manifest = {'images': sorted(asset_names.values(), key=str.casefold), 'files': sorted(asset_names.values(), key=str.casefold)}
(out / 'asset-manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
(out / '.nojekyll').write_text('')
print('Created', out, 'HTML bytes:', (out/'index.html').stat().st_size)
print('Images:', [(name,(out/name).stat().st_size) for name in asset_names.values()])
