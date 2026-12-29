import modal,subprocess,time
app=modal.App("cra-diag")
smi=lambda: subprocess.run("nvidia-smi --query-gpu=name,driver_version --format=csv,noheader; ls /usr/lib/x86_64-linux-gnu | grep -iE 'optix|nvoptix|libcuda' ; env | grep -i nvidia",shell=True,capture_output=True,text=True).stdout
@app.function(timeout=60)
def cpu(): return "cpu ok"
@app.function(gpu="T4",timeout=60)
def t4(): return smi()
@app.function(gpu="L4",timeout=60)
def l4(): return smi()
@app.function(gpu="A10",timeout=60)
def a10(): return smi()
@app.function(gpu="L40S",timeout=60)
def l40s(): return smi()
@app.local_entrypoint()
def main():
    t=time.time(); calls={}
    for n,f in dict(cpu=cpu,t4=t4,l4=l4,a10=a10,l40s=l40s).items():
        try: calls[n]=f.spawn()
        except Exception as e: print("DIAG",n,"spawn failed",repr(e)[:600],flush=True)
    for n,c in calls.items():
        try: print("DIAG",n,round(time.time()-t),"s",c.get(timeout=100),flush=True)
        except Exception as e:
            print("DIAG",n,"FAILED",repr(e)[:600],flush=True); c.cancel()
