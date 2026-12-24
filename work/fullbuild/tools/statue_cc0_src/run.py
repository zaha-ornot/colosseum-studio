"""스크립트를 돌리며 연 파일을 모두 적는다(입력에 CC0 아닌 자료가 섞였는지 확인용). run.py <스크립트> <인자...> -> inputs.log"""
import sys,os,runpy
S=os.path.dirname(os.path.abspath(__file__));L=open('inputs.log','a');T=(os.getcwd()+'/',S+'/')
def h(e,a):
    if e=='open' and isinstance(a[0],(str,bytes)):
        p=os.path.realpath(os.fsdecode(a[0]))
        if p.lower().endswith(('.npz','.npy','.fbx','.png','.jpg','.stl','.obj','.ply','.blend','.glb','.zip')):L.write(sys.argv[0].split('/')[-1]+' '+str(a[1])+' '+p+'\n');L.flush()
sys.addaudithook(h);sys.argv=sys.argv[1:];sys.argv[0]=os.path.join(S,sys.argv[0]);sys.path.insert(0,S);runpy.run_path(sys.argv[0],run_name='__main__')
