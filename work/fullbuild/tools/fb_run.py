"""자식 명령의 시간과 최대 메모리를 잰다: python3 tools/fb_run.py <기록이름> <명령...> -> build/fb_runs.jsonl"""
import json,os,resource,subprocess,sys,time
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));t=time.time();rc=subprocess.call(sys.argv[2:])
u=resource.getrusage(resource.RUSAGE_CHILDREN);d=dict(name=sys.argv[1],rc=rc,sec=round(time.time()-t,1),cpu=round(u.ru_utime+u.ru_stime,1),peak_mb=u.ru_maxrss//1024)
open(R+"/build/fb_runs.jsonl","a").write(json.dumps(d)+"\n");print(d);sys.exit(rc)
