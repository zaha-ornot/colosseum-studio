"""콜로세움 모델을 공용 3D 라이브러리에 넣는다. 사용: python tools/library_install.py [라이브러리 폴더=D:/assets3d] [--dry]
다른 프로젝트가 넣은 파일은 고치거나 지우지 않는다. 이 도구가 쓰는 것은 sources/colosseum-studio.json 에 적힌 파일, 미리보기, 그리고 모든 프로젝트의 목록을 다시 모은 catalog.json 과 index.html 뿐이다.
파이썬 기본 기능만 쓰므로 따로 설치할 것이 없다."""
import glob,hashlib,html,json,os,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));ME="colosseum-studio";PK=R+"/library/assets3d"
if hasattr(sys.stdout,"reconfigure"):sys.stdout.reconfigure(encoding="utf-8",errors="replace")
a=[x for x in sys.argv[1:] if x!="--dry"];DRY="--dry" in sys.argv;LIB=(a or ["D:/assets3d"])[0].replace("\\","/").rstrip("/")
rd=lambda p:open(p,"rb").read()
js=lambda p:json.loads(rd(p).decode("utf-8"))
def put(p,b):
    if os.path.exists(p) and os.path.getsize(p)==len(b) and rd(p)==b:return 0
    if not DRY:os.makedirs(os.path.dirname(p),exist_ok=True);open(p+".part","wb").write(b);os.replace(p+".part",p)
    return 1
new=js(f"{PK}/sources/{ME}.json");files=new["files"]+[f"models/{k}/preview.jpg" for k in new["models"]]
lack=[f for f in files if not os.path.exists(f"{PK}/{f}")]
if lack:raise SystemExit(f"꾸러미가 온전하지 않다. git lfs 가 아니라 일반 파일이니 저장소를 다시 받는다: {lack[:5]}")
if os.path.isdir(LIB) and os.listdir(LIB) and not os.path.isdir(LIB+"/sources"):raise SystemExit(f"{LIB} 는 비어 있지 않은데 라이브러리 형식(sources 폴더)이 아니다. 아무것도 쓰지 않았다")
own,old={},[]
for f in glob.glob(LIB+"/sources/*.json"):
    d=js(f)
    if d["project"]==ME:old=d["files"]
    else:own.update({x:d["project"] for x in list(d["files"])+[f"models/{k}/preview.jpg" for k in d["models"]]})
hit=[f"{f} ({own[f]})" for f in files if f in own]
if hit:raise SystemExit(f"다른 프로젝트의 파일과 이름이 겹친다. 아무것도 쓰지 않았다: {hit[:5]}")
strange=[f for f in files if f not in old and os.path.exists(f"{LIB}/{f}") and rd(f"{LIB}/{f}")!=rd(f"{PK}/{f}") and not (f.endswith("preview.jpg") and os.path.dirname(f)[7:] in new["models"] and old)]
if strange:raise SystemExit(f"어느 목록에도 없는 다른 파일이 그 자리에 있다. 아무것도 쓰지 않았다: {strange[:5]}")
n=sum(put(f"{LIB}/{f}",rd(f"{PK}/{f}")) for f in files);n+=put(f"{LIB}/sources/{ME}.json",rd(f"{PK}/sources/{ME}.json"))
gone=[f for f in old if f not in files and f not in own and os.path.exists(f"{LIB}/{f}")]
A={}
for f in sorted(set(glob.glob(LIB+"/sources/*.json"))|({f"{PK}/sources/{ME}.json"} if DRY else set())):D=js(f);A.update({k:{**v,"project":D["project"]} for k,v in D["models"].items()})
if not DRY:   # 아래 두 파일의 꼴은 city-studio 의 tools/asset_library.py index() 와 같다. 어느 쪽을 나중에 돌려도 같은 목록이 된다
    put(LIB+"/catalog.json",json.dumps(A,ensure_ascii=False,indent=1).encode());B=""
    for k in sorted({m["kind"] for m in A.values()}):
        B+=f"<h2>{k}</h2><div class=g>"+"".join(f'<a class=c href="models/{html.escape(at)}/info.json" data-k="{html.escape((m["name"]+k).lower())}"><img loading=lazy src="models/{html.escape(at)}/preview.jpg" alt=""><b>{html.escape(m["name"])}</b><span>{" × ".join(str(round(v,2)) for v in m["size_m"])} m · 삼각형 {next(iter(m["lods"].values()))["triangles"]:,} · 단계 {len(m["lods"])}</span></a>' for at,m in sorted(A.items()) if m["kind"]==k)+"</div>"
    put(LIB+"/index.html",('<!DOCTYPE html><html lang=ko><meta charset=utf-8><meta name=viewport content="width=device-width"><title>3D 모델 라이브러리</title><style>:root{color-scheme:light dark}body{font:15px/1.5 "Malgun Gothic",sans-serif;margin:24px auto;max-width:1300px;padding:0 16px}input{font:inherit;padding:8px 12px;width:min(100%,360px)}.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:14px}.c{color:inherit;text-decoration:none;overflow-wrap:anywhere}.c img{width:100%;aspect-ratio:1;object-fit:cover;background:#8a9096;display:block}.c b,.c span{display:block}.c span{font-size:13px;opacity:.75}</style>'+f"<h1>3D 모델 라이브러리 ({len(A)}개)</h1><p>쓰는 법은 README.md. 크기는 폭 × 깊이 × 높이.</p><input placeholder='이름이나 종류로 찾기' oninput=\"for(const c of document.querySelectorAll('.c'))c.hidden=!c.dataset.k.includes(this.value.toLowerCase())\"><style>.c[hidden]{{display:none}}</style>"+B).encode())
    bad=[f for f in files if hashlib.sha1(rd(f"{LIB}/{f}")).digest()!=hashlib.sha1(rd(f"{PK}/{f}")).digest()]
    if bad:raise SystemExit(f"복사한 내용이 다르다: {bad[:5]}")
print(("미리 보기만 함. " if DRY else "")+f"콜로세움 모델 {len(new['models'])}개, 파일 {len(files)}개, 새로 쓴 것 {n}개. 라이브러리 전체 {len(A)}개 -> {LIB}/index.html")
if gone:print("예전 판에만 있던 파일(지우지 않음):",*gone[:20])
