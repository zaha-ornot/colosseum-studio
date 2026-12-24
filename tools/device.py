"""렌더 장치 고르기. 기본은 CPU. GPU=1이면 OptiX, CUDA, HIP, ONEAPI, METAL 순으로 찾아 쓰고, 없으면 CPU로 돌린다.
free_memory()는 렌더 전에 쓰지 않는 메모리를 돌려준다(리눅스에서만 동작)."""
import os
def setup(scene):
    if os.environ.get("GPU","0")!="1":return "CPU"
    import bpy
    if "cycles" not in bpy.context.preferences.addons:bpy.ops.preferences.addon_enable(module="cycles")
    p=bpy.context.preferences.addons["cycles"].preferences
    for k in("OPTIX","CUDA","HIP","ONEAPI","METAL"):
        try:p.compute_device_type=k
        except TypeError:continue
        p.refresh_devices();d=[x for x in p.devices if x.type==k]
        if not d:continue
        for x in p.devices:x.use=x.type==k
        scene.cycles.device="GPU"
        try:scene.cycles.denoiser="OPTIX" if k=="OPTIX" and os.environ.get("DENOISER","OIDN")=="OPTIX" else "OPENIMAGEDENOISE"
        except TypeError:pass
        print("렌더 장치",k,[x.name for x in d]);return k
    print("GPU를 찾지 못해 CPU로 렌더한다");return "CPU"
def free_memory():
    import gc,ctypes,sys
    gc.collect()
    if sys.platform.startswith("linux"):
        try:ctypes.CDLL("libc.so.6").malloc_trim(0)
        except OSError:pass
