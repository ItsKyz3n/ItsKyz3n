#!/usr/bin/env python3
"""Original voxel/circuit visual components for the KYZ3N profile (standard library)."""
from __future__ import annotations
import base64
from html import escape
from pathlib import Path

OUT=Path("assets/factory/v2")
BASE_CSS="""
text{font-family:ui-monospace,SFMono-Regular,Consolas,monospace}
.bg{fill:#101116}.plate{fill:#1b1d25}.edge{stroke:#4c444c}.ink{fill:#fff0db}
.muted{fill:#c8b6a7}.tiny{fill:#a7968d}.screen{fill:#10151b}
.red{fill:#ff6255}.teal{fill:#72e2ce}.amber{fill:#ffbd72}
.track{fill:none;stroke:#6e303c;stroke-width:6;stroke-linejoin:bevel}
.trace{fill:none;stroke:#ff6a55;stroke-width:3;stroke-dasharray:8 18;animation:flow 1.7s linear infinite}
.signal{animation:signal 2.5s steps(3,end) infinite}
.rise{animation:rise 3s ease-in-out infinite}
@keyframes flow{to{stroke-dashoffset:-52}}
@keyframes signal{0%,100%{opacity:.45}50%{opacity:1}}
@keyframes rise{0%{transform:translateY(0);opacity:0}25%{opacity:.45}100%{transform:translateY(-18px);opacity:0}}
@media(prefers-color-scheme:light){
.bg{fill:#f8ecdc}.plate{fill:#fff5e7}.edge{stroke:#a89181}.ink{fill:#29222a}
.muted{fill:#54454b}.tiny{fill:#69545a}.screen{fill:#e9ded1}
.red{fill:#b22239}.teal{fill:#136d64}.amber{fill:#aa521b}.track{stroke:#bda29b}.trace{stroke:#c42c40}
}
@media(prefers-reduced-motion:reduce){.trace,.signal,.rise,.pulse,.cursor,.scanner,.crate,.smoke,.water,.crane{animation:none!important}}
"""
def doc(w,h,title,desc,content,css="",frame=True):
    rivets=''.join(f'<rect x="{x}" y="7" width="4" height="4" fill="#8c6d64"/><rect x="{x}" y="{h-11}" width="4" height="4" fill="#8c6d64"/>' for x in range(14,w-15,40))
    border=f'<rect class="bg" x="1" y="1" width="{w-2}" height="{h-2}" rx="4"/><rect class="edge" x="3" y="3" width="{w-6}" height="{h-6}" rx="3" fill="none" stroke-width="2"/>{rivets}' if frame else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">
<title id="title">{escape(title)}</title><desc id="desc">{escape(desc)}</desc>
<style>{BASE_CSS}{css}</style>{border}{content}</svg>'''

def txt(x,y,s,cls="ink",size=13,extra=""):
    return f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" {extra}>{escape(str(s))}</text>'

def plate(x,y,w,h,extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" class="plate edge" stroke-width="1" {extra}/>'

def title(s,sub=None):
    r=txt(23,36,s,"ink",27,'font-weight="800" letter-spacing="1"')
    if sub:r+=txt(24,55,sub,"muted",11)
    return r+'<path d="M22 63H898" stroke="#a53040" stroke-width="2"/><path d="M24 67H896" class="edge" stroke-width="1" stroke-dasharray="4 7"/>'

def voxel(x,y,c="#fc8d53"):
    return f'<g transform="translate({x} {y})"><path d="M0 5 12 0 25 5 12 11Z" fill="{c}"/><path d="M0 5 12 11V24L0 17Z" fill="#683137"/><path d="M12 11 25 5V18L12 24Z" fill="#ad4244"/><path d="M4 7 13 3 20 6" fill="none" stroke="#ffdd8e" stroke-width="1"/></g>'

def hero():
    img=base64.b64encode((OUT/"hero-still.jpg").read_bytes()).decode("ascii")
    # Motion is drawn in a separate overlay, aligned to the original artwork; the artwork stays untouched.
    # The duplicate legacy xlink would unnecessarily double the asset; SVG2 href works in modern browsers.
    art=f'<image width="1086" height="362" href="data:image/jpeg;base64,{img}"/>'
    paths=[("M377 259V193H385V179",2.2),("M794 350H815V309H843V292",2.6),("M711 48H772V29H821",2.1)]
    effects=''.join(f'<path d="{d}" stroke="#ffbb75" stroke-width="{w}" stroke-dasharray="4 16" stroke-linecap="square" class="pulse" fill="none"/>' for d,w in paths)
    for i,(x,y) in enumerate([(424,109),(440,110),(478,124),(497,120),(519,113),(526,135),(945,140),(970,141),(984,141)]):
        effects+=f'<rect x="{x}" y="{y}" width="3" height="2" fill="#9affdf" class="signal" style="animation-delay:{-.27*i:.2f}s"/>'
    for i,(x,y) in enumerate([(470,35),(558,37),(623,40)]):
        effects+=f'<g class="smoke" style="animation-delay:{-i*.8}s" opacity=".4"><rect x="{x-4}" y="{y}" width="8" height="6" fill="#c7bdc3"/><rect x="{x+3}" y="{y-5}" width="7" height="7" fill="#d5cbd1"/><rect x="{x-2}" y="{y-8}" width="10" height="5" fill="#b4a9b0"/></g>'
    for i,(x,y) in enumerate([(420,215),(481,218),(541,215),(829,279),(864,281),(891,282)]):
        effects+=f'<rect x="{x}" y="{y}" width="14" height="4" fill="#fff6b4" class="signal" opacity=".5" style="animation-delay:{-.45*i}s"/>'
    for i in range(4):
        effects+=f'<path d="M{600+i*2} 164v12" stroke="#baf6ff" stroke-width="1.5" stroke-dasharray="4 6" class="water" opacity=".7" style="animation-delay:{i*.13}s"/>'
    # Small moving signal along the main conveyor, traveling with original ore track.
    effects+='<g class="scanner" opacity=".85"><path d="M32 319 50 313 73 313" stroke="#ffc86e" stroke-width="2" fill="none"/><rect x="46" y="315" width="4" height="4" fill="#ffde94"/></g>'
    effects+='<rect x="974" y="64" width="5" height="4" fill="#ffe2a4" class="signal"/>'
    css="""
.pulse{animation:pulse 1.4s linear infinite;filter:none}
@keyframes pulse{to{stroke-dashoffset:-40}}
.smoke{animation:steam 3s ease-out infinite}
@keyframes steam{0%{opacity:0;transform:translate(0,5px)}30%{opacity:.38}100%{opacity:0;transform:translate(9px,-28px)}}
.water{animation:water 1s linear infinite}
@keyframes water{to{stroke-dashoffset:-20}}
.scanner{animation:scanbelt 5s linear infinite}
@keyframes scanbelt{0%{opacity:0;transform:translate(0,0)}10%,80%{opacity:.8}100%{opacity:0;transform:translate(295px,-34px)}}
"""
    return doc(1086,362,"KYZ3N Engineering Works — animated mega factory","Original wide voxel factory art with animated red circuitry, furnace lights, cooling steam, waterfall, racks and conveyor beacon.",art+effects,css,False)

# Hand-drawn original pixel motifs (not borrowed logo art). Every character is one pixel.
PIXELS={
 "java":("..rr....","...rr...","..rr....","........",".wwwwww.","ww....ww",".wwwww..","..wwww.."),
 "paper":(".wwww...","wwwtw...","wwttww..","wwwwww..","wttwww..","wwwwww..","wttwww..","wwwwww.."),
 "git":("..rr....",".rrrr...","..rr.r..","...rrrr.","...rrr..","...rr...","..rrrr..","...rr..."),
 "host":(".tt..tt.","tt....tt","t......t","t.wwww.t","t.w..w.t","t.wwww.t","tt....tt",".tt..tt."),
 "python":("..ttt...","..twtt..","..tttt..","ttttt...","...aaaa.","..aaaaa.","..aawa..","..aaa..."),
 "ts":("tttttttt","t......t","t.www..t","t..w...t","t..w.wwt","t..w..wt","t...ww.t","tttttttt"),
 "linux":("..wwww..",".w....w.",".w.tt.w.","ww.aa.ww","w......w","w..ww..w",".w....w.","..aaaa.."),
 "docker":("...tt...","..tttt..",".tttttt.","........","tt.tt.tt","tttttttt",".tttttt.","..tttt.."),
 "sql":(".aaaaaa.","aa....aa","aawwww aa".replace(" ",""),"aa....aa","aawwwwaa","aa....aa",".aaaaaa.","........"),
 "redis":("..rrrr..",".rrrrrr.","rrwwwwrr",".rrrrrr.","..rrrr..","..rrrr..",".rrrrrr.","..rrrr.."),
 "ci":("..tttt..",".tt..tt.","tt....tt","t..ww..t","t..ww..t","tt....tt",".tt..tt.","..tttt.."),
 "forge":("..aa....","..aaa...","..aaaa..",".aaaraa.","aaarraaa","aaawwaaa",".aaaaaa.","..aaaa.."),
 "core":("tttttttt","t......t","t.tttt.t","t.twwt.t","t.twwt.t","t.tttt.t","t......t","tttttttt"),
 "warehouse":(".aaaaaa.","aaawwaaa","a......a","awwaawwa","awwaawwa","a......a","awwaawwa","aaaaaaaa"),
 "lab":("..tttt..","...tt...","...tt...","..tttt..",".ttwwtt.","ttwwwwtt","tttttttt",".tttttt."),
 "logistics":("..aaaa..","..a..a..","aaaaaaaa","aa....aa","aawwwwaa","aaaaaaaa",".aa..aa.","..a..a.."),
}
PAL={"r":"#eb514d","t":"#54c9be","a":"#ffc475","w":"#fff1d7"}

def icon(name,x,y,scale=5):
    return ''.join(f'<rect x="{x+j*scale}" y="{y+i*scale}" width="{scale}" height="{scale}" fill="{PAL[c]}"/>' for i,row in enumerate(PIXELS[name]) for j,c in enumerate(row) if c in PAL)

def circuit():
    labels=[("forge","FORGE","Minecraft","#f16355"),("core","COMPUTE","Backend","#6fe1cd"),("warehouse","STORAGE","Data","#ffc475"),("lab","R&D LAB","Quality","#72e2ce"),("logistics","DEPLOY","Tooling","#f16355")]
    w,h=920,132
    s='<path d="M18 82H40V40H880V82H902" class="track"/><path d="M18 82H40V40H880V82H902" class="trace"/>'
    for i,(key,a,b,c) in enumerate(labels):
        x=92+i*184
        s+=f'<path d="M{x} 40V62" class="track"/><path d="M{x} 40V62" class="trace"/><rect x="{x-38}" y="13" width="76" height="66" fill="#151820" stroke="#77616a" stroke-width="2"/><rect x="{x-32}" y="19" width="64" height="54" fill="#222630"/>'
        s+=icon(key,x-20,25,5)+f'<rect class="signal" x="{x+24}" y="19" width="5" height="5" fill="{c}" style="animation-delay:{-i*.45}s"/>'
        s+=txt(x,99,a,"ink",15,'font-weight="bold" text-anchor="middle"')+txt(x,116,b,"muted",11,'text-anchor="middle"')
    return doc(w,h,"Redstone network: connected factory districts","Animated red conduit physically links the forge, compute hall, storage, research lab and deployment hub.",s)

def toolkit():
    labels=[
       ("java","JAVA","CORE"),("paper","PAPER","CORE"),("git","GIT","CORE"),("host","GITHUB","CORE"),
       ("python","PYTHON","LAB"),("ts","TYPESCRIPT","LAB"),("linux","LINUX","LAB"),("docker","DOCKER","LAB"),
       ("sql","SQL","LAB"),("redis","REDIS","LAB"),("ci","ACTIONS","LAB"),
    ]
    s=title("TOOLCHAIN / PIXEL WORKBENCH","CORE = CURRENT DEVELOPMENT STACK     LAB = EXPLORING / EXPANDING")
    for i,(key,name,lane) in enumerate(labels):
        row,col=divmod(i,6)
        x=22+col*148;y=79+row*116
        s+=plate(x,y,137,106)
        s+=f'<rect x="{x+39}" y="{y+9}" width="59" height="57" fill="#171923" stroke="#735e66"/><path d="M{x+43} {y+13}h51v49h-51z" fill="#252b35"/><rect class="signal" x="{x+8}" y="{y+9}" width="6" height="6" fill="{"#72e2ce" if lane=="CORE" else "#ffbd72"}" style="animation-delay:{-i*.3}s"/>'
        s+=icon(key,x+49,y+18,5)+txt(x+68,y+83,name,"ink",13,'font-weight="bold" text-anchor="middle"')+txt(x+68,y+98,lane,"teal" if lane=="CORE" else "amber",10,'text-anchor="middle"')
    return doc(920,318,"Custom pixel-art toolchain","Original pixel icons. Core: Java, Paper, Git and GitHub. Expanding toolkit: Python, TypeScript, Linux, Docker, SQL, Redis, GitHub Actions.",s)

def research():
    s=title("RESEARCH & DEVELOPMENT","EXPLORATION TRACKS  /  RELIABLE SYSTEMS BEYOND THE GAME")
    items=[("core","SYSTEMS","APIs · architecture"),("lab","RELIABILITY","Testing · profiling"),("warehouse","DATA","SQL · caching"),("logistics","INFRASTRUCTURE","Linux · CI/CD")]
    for i,(key,name,desc) in enumerate(items):
        x=20+i*222;y=80
        s+=plate(x,y,215,102)+f'<rect x="{x+12}" y="{y+12}" width="53" height="52" rx="2" fill="#161922" stroke="#645763"/>'
        s+=icon(key,x+18,y+18,5)+txt(x+73,y+32,name,"ink",14,'font-weight="bold"')+txt(x+73,y+50,desc,"muted",10)
        s+=f'<path d="M{x+12} {y+77}h190" class="track"/><path d="M{x+12} {y+77}h190" class="trace" style="animation-delay:{-i*.2}s"/>'
    return doc(920,198,"R&D laboratory","The four illustrated tracks are areas of exploration, not completed projects or claimed qualifications.",s)

def showcase():
    s=title("PROJECT BAY / ENGINEERING WORKS","VERIFIED PUBLIC PROJECT  /  CLICK THE SOURCE & DEMO LINKS BELOW")
    items=[("forge","MEGA FACTORY","ORIGINAL ANIMATED ART","Hero · circuits · pixel tiles", "#ff6555"),("warehouse","CONTRIBUTION FOUNDRY","PUBLIC DATA RENDERER","365-day voxel chart · Python", "#ffc475"),("core","CONTROL ROOM","AUTOMATED TELEMETRY","Public commits · CI refresh", "#72e2ce")]
    for i,(key,name,kind,desc,c) in enumerate(items):
        x=20+i*296;y=79
        s+=plate(x,y,287,138)+f'<rect x="{x+12}" y="{y+12}" width="61" height="62" fill="#181d26" stroke="#74626a"/>'+icon(key,x+22,y+25,5)
        s+=txt(x+85,y+32,name,"ink",15,'font-weight="bold"')+txt(x+85,y+50,kind,"muted",10)
        s+=txt(x+12,y+95,desc,"ink",11)+f'<rect x="{x+12}" y="{y+113}" width="263" height="12" fill="#2b252e"/><rect x="{x+12}" y="{y+113}" width="263" height="12" fill="{c}" opacity=".6"/><path d="M{x+16} {y+119}h255" stroke="#fff0d8" stroke-width="2" stroke-dasharray="5 10" class="signal"/>'
    return doc(920,233,"Engineering Works project modules","Three real modules within the public ItsKyz3n profile repository: original animation artwork, the public contribution foundry renderer, and the automatically refreshed control-room telemetry.",s)

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    for name,content in [("mega-factory.svg",hero()),("power-network.svg",circuit()),("pixel-toolkit.svg",toolkit()),("research-lab.svg",research()),("project-bay.svg",showcase())]:
        (OUT/name).write_text(content,encoding="utf-8")
        print(f"Rendered {name}")

if __name__=="__main__":
    main()
