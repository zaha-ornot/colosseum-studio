"""전체 외벽 준비본의 한 구간: LOD=0|1 AGE=1.35 python3 tools/fb_seg.py <첫칸> <끝칸>  (칸 2~81이 한 바퀴)"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import fb_patch
exec(compile(fb_patch.load(),"build_looktest(패치)","exec"),{"__name__":"__main__","__file__":os.path.abspath(__file__)})
