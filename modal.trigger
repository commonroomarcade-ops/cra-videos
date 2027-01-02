# time a few settings on the same pictures, and try the ray tracing library
cat > /tmp/p.py <<'P'
import modal,sys,os
sys.path.insert(0,".")
from modal_app import app,probe
T={"rt":"print('USING',cp.compute_device_type)","rt14":"print('USING',cp.compute_device_type);C.samples=14","rtden":"print('USING',cp.compute_device_type);C.denoiser='OPTIX'"}
with modal.enable_output(), app.run():
    g=probe.remote(open("tools/probe.json","rb").read(),2,list(range(300,312)),T)
P
CRA_APP=cra-videos-test python /tmp/p.py > /tmp/p.log 2>&1 || true; grep -v "Uploaded\|Created" /tmp/p.log | tail -c 5000
# fixed image
