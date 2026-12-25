"""검수용 본 렌더. 윈도우, 리눅스, 맥에서 같다: python tools/render_finals.py [폭=1100] [샘플=32] [장면이름 ...]
장면이름을 안 주면 전부. 결과는 build/final/<이름>.png. GPU=1을 주면 그래픽 카드를 쓴다. PLAN=1이면 할 일만 적고 렌더하지 않는다.
설정은 render_finals.sh와 같아야 한다(sh는 메모리 15 GB 컨테이너용: 메모리가 빌 때까지 기다렸다가 돌린다)."""
import os,sys,shutil,subprocess,time
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));A=sys.argv[1:];num=[a for a in A if a.isdigit()];ONLY=[a for a in A if not a.isdigit()]
X=int(num[0]) if num else 1100;N=int(num[1]) if len(num)>1 else 32
CAM="CAM.update(cornice=(P(5.1*B,9,13.6),P(6.2*B,0,11.6),45,1.4),corr=(P(4.6*B,-4.6,1.65),P(6.4*B,-3.2,2.9),20,1.4),soffit=(P(5.2*B,3.2,29.2),P(5.55*B,.3,33.2),30,1.4))"
OLD=dict(BLEND="lt_aged",AGE="2.6");NEW=dict(BLEND="looktest",AGE="1.35",CITY="1");ST=dict(STAT="2,17")
# 이름: (카메라, 폭 비율, 설정)
SC={
"aged_ordini":("ordini",1,dict(OLD,SUN="38",ELEV="22",SUNC="(1,.81,.55)",SKY="1.6",SKYCAM="2.9",SKYTINT="(.55,1.05,1.14,1)",LIGHTTINT="(.76,1.0,1.15,1)",EXP=".22")),
"aged_cornice":("cornice",1,dict(OLD,SUN="-50",ELEV="42",SUNC="(1,.89,.74)",SKY="1.5",LIGHTTINT="(.78,1.0,1.14,1)",EXP=".15")),
"new_ordini":("ordini",1,dict(NEW,SUN="-46",ELEV="32",SUNC="(1,.86,.68)",SKYCAM="1.8",**ST)),
"new_front":("front",.75,dict(NEW,SUN="-50",ELEV="42",**ST)),
"new_cap":("cap",1,dict(NEW,SUN="-50",ELEV="42")),
"new_cap4":("cap4",1,dict(NEW,SUN="-50",ELEV="42")),
"new_cap2":("cap2",1,dict(NEW,SUN="-50",ELEV="42")),
"new_base":("base",1,dict(NEW,SUN="-74",ELEV="42")),
"new_hero":("hero",1,dict(NEW,SUN="-45",ELEV="30",SUNC="(1,.84,.64)",SKYCAM="1.7",**ST)),
"new_corridor":("corr",1,dict(NEW,SUN="-20",ELEV="30",EXP=".9")),
"new_soffit":("soffit",1,dict(NEW,SUN="-50",ELEV="42",EXP=".6")),
"new_arch2":("arch2",1,dict(NEW,SUN="-50",ELEV="42",**ST)),
"new_sand":("sand:close",1,{}),"new_sand_wide":("sand:wide",1,{})}
bad=[x for x in ONLY if x not in SC]
if bad:sys.exit(f"없는 장면 {bad}. 있는 장면: {', '.join(SC)}")
os.makedirs(R+"/build/final",exist_ok=True);fail=[]
for name,(cam,k,cfg) in SC.items():
    if ONLY and name not in ONLY:continue
    w=str(int(X*k))
    if cam.startswith("sand:"):cmd=["tools/build_arena.py",str(X),str(max(64,N)),cam[5:]];out=f"lt_sand_{cam[5:]}.png"
    else:cmd=["tools/render_looktest.py",cam,w,str(N)];out=f"lt_{cam}.png"
    if os.environ.get("PLAN")=="1":print(name,cmd,cfg);continue
    out=R+"/build/"+out
    if os.path.exists(out):os.remove(out)
    t=time.time();p=subprocess.run([sys.executable,"-W","ignore",*cmd],cwd=R,env={**os.environ,"PYTHONUTF8":"1","CAM":CAM if not cam.startswith("sand:") else "",**cfg},stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf-8",errors="replace")
    if os.path.exists(out) and os.path.getsize(out):shutil.copy(out,f"{R}/build/final/{name}.png");print(f"완료 {name} {time.time()-t:.0f}초",flush=True)
    else:fail.append(name);print(f"실패 {name} (종료 {p.returncode})\n"+"\n".join(p.stdout.splitlines()[-15:]),flush=True)
print("끝" if not fail else f"실패한 장면: {', '.join(fail)}");sys.exit(bool(fail))
