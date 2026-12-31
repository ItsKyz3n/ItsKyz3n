#!/usr/bin/env python3
"""Build KYZ3N's charts, public project listing and terminal from PUBLIC GitHub data.

Uses the unauthenticated public REST API and publicly visible contribution calendar.
No secrets, private repo names, commit author emails or private content are published.
All motion is illustrative; numerical records and commit details are source-derived.
"""
from __future__ import annotations
import argparse
from datetime import date, datetime, timezone
import json
from pathlib import Path
import re
from urllib.parse import quote
from urllib.request import Request, urlopen
from html import escape
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from render_foundry import fetch_calendar, parse_calendar, render, render_metrics, streaks
from render_factory_art import OUT, doc, txt, plate, title, icon

OWNER="ItsKyz3n"
SAFE_NAME=re.compile(r"^[A-Za-z0-9_.-]{1,100}$")
SHA=re.compile(r"^[0-9a-f]{7,64}$",re.I)
START="<!-- PUBLIC-PROJECTS:START -->"
END="<!-- PUBLIC-PROJECTS:END -->"
AUTOMATED=("refresh public contribution foundry","refresh factory telemetry")
def api(path):
    # Call only the fixed public GitHub REST origin, without private tokens.
    if not path.startswith("/") or path.startswith("//"):
        raise ValueError("Invalid API path")
    req=Request("https://api.github.com"+path,headers={
        "Accept":"application/vnd.github+json",
        "X-GitHub-Api-Version":"2022-11-28",
        "User-Agent":"KYZ3N-engineering-works-public-dashboard/2.0",
    })
    with urlopen(req,timeout=25) as response:
        return json.loads(response.read(8_000_000))

def clean(s,limit=120):
    s=" ".join(str(s or "").split())
    s="".join(c for c in s if c.isprintable())
    return s if len(s)<=limit else s[:limit-1]+"…"

def public_repo(row,username):
    name=row.get("name","")
    owner=(row.get("owner") or {}).get("login",username if row.get("full_name","").lower().startswith(username.lower()+"/") else "")
    full=row.get("full_name") or row.get("repository_full_name")
    if not isinstance(name,str) or not SAFE_NAME.fullmatch(name) or name in (".",".."):
        return None
    if owner.lower()!=username.lower() or not isinstance(full,str) or full.lower()!=f"{username}/{name}".lower():
        return None
    # Require explicit public visibility, not merely lack of a private flag.
    if row.get("private") is True or row.get("visibility") not in (None,"public"):
        return None
    if row.get("private") is not False and row.get("visibility")!="public":
        return None
    return {"name":name,"full_name":f"{username}/{name}","visibility":"public",
            "language":clean(row.get("language"),25),"description":clean(row.get("description"),120),
            "stars":row.get("stargazers_count",row.get("stars")) if isinstance(row.get("stargazers_count",row.get("stars")),int) else None,
            "pushed_at":clean(row.get("pushed_at"),32),"fork":bool(row.get("fork")),"archived":bool(row.get("archived"))}

def normalize_commit(row,repo):
    sha=row.get("sha","")
    commit=row.get("commit") or {}
    msg=clean(commit.get("message") or row.get("message"),180)
    author=(row.get("author") or {})
    login=author.get("login","") if isinstance(author,dict) else ""
    if login.endswith("[bot]") or any(msg.lower().startswith(a) for a in AUTOMATED):
        return None
    when=(commit.get("committer") or {}).get("date") or (commit.get("author") or {}).get("date") or row.get("date")
    if not isinstance(sha,str) or not SHA.fullmatch(sha) or not when:
        return None
    try:
        dt=datetime.fromisoformat(when.replace("Z","+00:00"))
        when=dt.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z")
    except (ValueError,AttributeError):
        return None
    return {"repo":repo["full_name"],"sha":sha,"date":when,"message":msg or "(no message)"}

def fetch_snapshot(username):
    repos=[]
    for page in range(1,4):
        batch=api(f"/users/{quote(username)}/repos?type=owner&sort=pushed&direction=desc&per_page=100&page={page}")
        if not isinstance(batch,list):raise ValueError("Public repository data is not a list")
        repos.extend(r for row in batch if (r:=public_repo(row,username)))
        if len(batch)<100:break
    if not any(r["name"].lower()==username.lower() for r in repos):
        row=api(f"/repos/{quote(username)}/{quote(username)}")
        item=public_repo(row,username)
        if item:repos.append(item)
    repos=list({r["full_name"].lower():r for r in repos}.values())
    sample=[r for r in repos if not r["fork"] and not r["archived"]][:5]
    def fetch_commits(repo):
        # Empty repos return 409; they belong in the listing but have no commit data.
        from urllib.error import HTTPError
        try:rows=api(f"/repos/{quote(username)}/{quote(repo['name'])}/commits?per_page=12")
        except HTTPError as e:
            if e.code in (404,409):return []
            raise
        return [c for row in rows if (c:=normalize_commit(row,repo))]
    with ThreadPoolExecutor(max_workers=3) as pool:
        commits=[c for group in pool.map(fetch_commits,sample) for c in group]
    commits=sorted({(c["repo"],c["sha"]):c for c in commits}.values(),key=lambda c:c["date"],reverse=True)
    return {"as_of":datetime.now(timezone.utc).date().isoformat(),"repos":repos,"commits":commits[:7]}

def validate_snapshot(snapshot,username):
    # Apply the same allowlist when rendering a fixture.
    date.fromisoformat(snapshot["as_of"])
    repos=[r for v in snapshot["repos"] if (r:=public_repo(v,username))]
    public={r["full_name"].lower():r for r in repos}
    commits=[]
    for row in snapshot["commits"]:
        match=public.get(str(row.get("repo","")).lower())
        if match and (c:=normalize_commit(row,match)):
            commits.append(c)
    return {"as_of":snapshot["as_of"],"repos":repos,"commits":sorted(commits,key=lambda c:c["date"],reverse=True)[:7]}

def dashboard(days,snapshot):
    total=sum(d.count for d in days)
    active=sum(d.count>0 for d in days)
    peak=max(d.count for d in days)
    current,best=streaks(days)
    values=[(total,"365-DAY CONTRIBUTIONS","red","forge"),
            (active,"ACTIVE DAYS","teal","core"),
            (peak,"BEST DAY","amber","warehouse"),
            (current,"CURRENT STREAK","teal","logistics"),
            (best,"LONGEST STREAK","amber","lab"),
            (len(snapshot["repos"]),"PUBLIC REPOS FOUND","red","host")]
    s=title("FACTORY CONTROL ROOM","DAILY PUBLIC SNAPSHOT  /  CALENDAR THROUGH "+days[-1].day.isoformat()+"  /  REPO SYNC "+snapshot["as_of"])
    for i,(v,name,color,key) in enumerate(values):
        row,col=divmod(i,3);x=21+col*296;y=80+row*86
        s+=plate(x,y,286,77)+f'<rect x="{x+9}" y="{y+9}" width="48" height="52" fill="#161b25" stroke="#77616a"/>'+icon(key,x+13,y+15,5)
        s+=txt(x+70,y+34,f"{v:,}",color,25,'font-weight="800"')+txt(x+70,y+54,name,"muted",10,'font-weight="bold"')
        s+=f'<rect x="{x+263}" y="{y+10}" width="7" height="7" class="signal {color}" style="animation-delay:{-i*.25}s"/>'
    # Real recent contributions, one bar per day. Linear scaling; 0 stays on baseline.
    sample=days[-35:]
    maxv=max(1,max(d.count for d in sample))
    s+=plate(21,254,878,110)+txt(32,274,"35-DAY PRODUCTION TRACE","ink",12,'font-weight="bold"')+txt(885,274,"ACTUAL CONTRIBUTIONS / DAY","muted",10,'text-anchor="end"')
    s+='<path d="M34 337H886 M34 306H886" class="edge" stroke-width="1" fill="none" stroke-dasharray="3 6"/>'
    for i,d in enumerate(sample):
        x=36+i*24.25;h=round(53*d.count/maxv)
        s+=f'<g><title>{d.day.isoformat()}: {d.count} publicly visible contributions</title><rect x="{x:.2f}" y="{337-max(h,1)}" width="17" height="{max(h,1)}" fill="{("#f16455" if d.count else "#6c6269")}"/><rect x="{x:.2f}" y="{337-max(h,1)}" width="17" height="{min(2,max(h,1))}" fill="#ffc885"/></g>'
    s+=txt(34,354,sample[0].day.isoformat(),"tiny",9)+txt(886,354,sample[-1].day.isoformat(),"tiny",9,'text-anchor="end"')
    s+=txt(21,383,"PUBLIC CALENDAR • REPOSITORY COUNT = PUBLIC OWNED REPOS DISCOVERED (UP TO 300)","muted",10)
    return doc(920,397,"KYZ3N factory control room",f"Public calendar: {total} contributions, {active} active days, busiest day {peak}, current streak {current}, longest streak {best}. Public owned repositories discovered: {len(snapshot['repos'])}. Bars are the actual last 35 days.",s)

def terminal(snapshot):
    rows=snapshot["commits"][:5]
    h=158+49*max(1,len(rows))
    s=title("KYZ3N / COMMIT TERMINAL","PUBLIC REPOSITORY HISTORY  /  REGENERATED DAILY  /  "+snapshot["as_of"]+" UTC")
    s+=f'<rect x="20" y="78" class="screen edge" width="880" height="{h-95}" rx="3" stroke-width="1"/>'
    s+=txt(31,98,"kyz3n@factory:~$ git log --oneline --date=short","teal",14,'font-weight="bold"')
    for i,c in enumerate(rows):
        y=120+i*49
        s+=f'<rect x="32" y="{y-12}" width="6" height="6" class="signal red" style="animation-delay:{-i*.35}s"/>'
        s+=txt(46,y,c["sha"][:8],"amber",14,'font-weight="bold"')
        s+=txt(128,y,clean(c["repo"],43),"teal",13)
        s+=txt(883,y,c["date"][:16].replace("T"," ")+"Z","tiny",11,'text-anchor="end"')
        s+=txt(46,y+19,clean(c["message"],90),"ink",13)
        s+=f'<path d="M33 {y+29}H884" class="edge" stroke-width="1" stroke-dasharray="3 7"/>'
    if not rows:s+=txt(34,131,"No recent public commits returned by the source.","muted",13)
    s+=txt(33,h-22,"$","teal",14,'font-weight="bold"')+f'<rect x="49" y="{h-33}" width="9" height="13" class="teal cursor"/>'
    return doc(920,h,"Actual recent public repository commits","Actual public recent commits: timestamps UTC, short commit SHAs, public repository names and public commit message summaries. The blinking indicators are illustrative; automatic refresh commits are omitted.",s,
               ".cursor{animation:blink 1.2s steps(2,end) infinite}@keyframes blink{50%{opacity:0}}")

def project_links(snapshot,username):
    projects=[r for r in snapshot["repos"] if r["name"].lower()!=username.lower() and not r["fork"] and not r["archived"]][:6]
    if not projects:return ""
    # Deliberately output only verified public repo links and safe language labels.
    def safe_text(text):
        return escape(text).replace("[","&#91;").replace("]","&#93;")
    lines=["**More public projects**",""]
    for r in projects:
        language=f" · {safe_text(r['language'])}" if r["language"] else ""
        stars=f" · {r['stars']} stars" if r["stars"] is not None else ""
        lines.append(f"- [{safe_text(r['name'])}](https://github.com/{username}/{quote(r['name'])}){language}{stars}")
    return "\n".join(lines)+"\n"

def replace_block(readme,snapshot,username):
    text=readme.read_text(encoding="utf-8")
    if text.count(START)!=1 or text.count(END)!=1:raise ValueError("Missing or duplicate public project markers")
    a,b=text.split(START);old,c=b.split(END)
    text=a+START+"\n"+project_links(snapshot,username)+END+c
    readme.write_text(text,encoding="utf-8")

def adapt_foundry(svg):
    # The original artwork and colored voxel bars remain, with warm readable light-theme plates.
    rules="""
@media(prefers-color-scheme:light){
[fill="#101013"]{fill:#f9eddd}
[fill="#17151a"],[fill="#1a191d"],[fill="#1b1a20"]{fill:#fff5e7}
text[fill="#fff0d8"],text[fill="#fff0db"]{fill:#28212a}
text[fill="#e7ac8e"],text[fill="#e4cabb"],text[fill="#e2cbb9"],text[fill="#c6b8aa"],text[fill="#bfb0a1"],text[fill="#b5a599"]{fill:#55414a}
text[fill="#ffb877"]{fill:#a02b36}
[stroke="#544549"],[stroke="#57484c"],[stroke="#51434a"]{stroke:#a99189}
}"""
    return svg.replace("</svg>",f"<style>{rules}</style></svg>")

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--username",default=OWNER)
    parser.add_argument("--input-html",type=Path)
    parser.add_argument("--snapshot",type=Path)
    parser.add_argument("--readme",type=Path,default=Path("README.md"))
    args=parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9-]{1,39}",args.username):raise ValueError("Invalid username")
    html=args.input_html.read_text(encoding="utf-8") if args.input_html else fetch_calendar(args.username)
    days=parse_calendar(html)
    raw=json.loads(args.snapshot.read_text()) if args.snapshot else fetch_snapshot(args.username)
    snapshot=validate_snapshot(raw,args.username)
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"control-room.svg").write_text(dashboard(days,snapshot),encoding="utf-8")
    (OUT/"commit-terminal.svg").write_text(terminal(snapshot),encoding="utf-8")
    (OUT/"contribution-foundry.svg").write_text(adapt_foundry(render(days,args.username)),encoding="utf-8")
    (OUT/"foundry-metrics.svg").write_text(adapt_foundry(render_metrics(days)),encoding="utf-8")
    replace_block(args.readme,snapshot,args.username)
    print(f"Refreshed public calendar ({len(days)} days), {len(snapshot['repos'])} public repositories, {len(snapshot['commits'])} non-refresh commits.")
if __name__=="__main__":main()
