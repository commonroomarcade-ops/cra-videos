# time a few settings on the same pictures
cat > /tmp/p.py <<'P'
import modal,sys
sys.path.insert(0,".")
from modal_app import app,probe
T={"now":"","optix":"C.denoiser='OPTIX'","fastpre":"C.denoising_prefilter='FAST'","b3":"C.denoiser='OPTIX';C.max_bounces=3;C.diffuse_bounces=2;C.glossy_bounces=1","nosss":"C.denoiser='OPTIX';[setattr(m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'],'default_value',0) for m in bpy.data.materials if m.use_nodes and 'Principled BSDF' in m.node_tree.nodes]","s14":"C.denoiser='OPTIX';C.samples=14"}
with modal.enable_output(), app.run():
    g=probe.remote(open("tools/probe.json","rb").read(),2,list(range(300,312)),T)
import os; os.makedirs("/tmp/pr",exist_ok=True)
for k,v in g.items(): open(f"/tmp/pr/{k}.jpg","wb").write(v)
P
CRA_APP=cra-videos-test python /tmp/p.py > /tmp/p.log 2>&1; tail -c 5000 /tmp/p.log; ls -la /tmp/pr
gh release create probe /tmp/pr/*.jpg --title "Settings test" --notes "" --prerelease || gh release upload probe /tmp/pr/*.jpg --clobber
# again
