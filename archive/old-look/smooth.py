"""Draws the in-between pictures that scene.py skipped, by following how everything moves from one picture to the next."""
import json,cv2,numpy as np,os
from multiprocessing import Pool
F="build/frames/%05d.jpg"
def mid(f):
    cv2.setNumThreads(1); a,b=cv2.imread(F%(f-1)),cv2.imread(F%(f+1)); h,w=a.shape[:2]
    g=[cv2.resize(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY),(w//2,h//2),interpolation=cv2.INTER_AREA) for x in (a,b)]
    d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); fl=cv2.resize(d.calc(g[0],g[1],None),(w,h))*2
    X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
    p=cv2.remap(a,X-fl[...,0]*.5,Y-fl[...,1]*.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); q=cv2.remap(b,X+fl[...,0]*.5,Y+fl[...,1]*.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    cv2.imwrite(F%f,((p+q)/2).round().astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,95])
if __name__=="__main__":
    L=json.load(open("build/skipped.json")) if os.path.exists("build/skipped.json") else []
    with Pool(os.cpu_count()) as p: p.map(mid,L,8)
    print("SMOOTHED",len(L))
