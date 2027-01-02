# time a few settings on the same pictures, and look for the ray tracing library
cat > /tmp/p.py <<'P'
import modal,sys,os
sys.path.insert(0,".")
from modal_app import app,probe
T={"b3":"C.max_bounces=3;C.diffuse_bounces=2;C.glossy_bounces=1","nosss":"[setattr(m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'],'default_value',0) for m in bpy.data.materials if m.use_nodes and 'Principled BSDF' in m.node_tree.nodes]","s14":"C.samples=14","noden":"C.use_denoising=False","noadapt":"C.use_adaptive_sampling=False;C.samples=14"}
with modal.enable_output(), app.run():
    g=probe.remote(open("tools/probe.json","rb").read(),2,list(range(300,312)),T)
P
CRA_APP=cra-videos-test python /tmp/p.py > /tmp/p.log 2>&1; grep -A40 "✓ Created Function finish" /tmp/p.log
