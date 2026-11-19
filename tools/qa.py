import subprocess, numpy as np, sys, json, os
def load(f, ss=None, t=None):
    cmd=["ffmpeg","-v","error"]+(["-ss",str(ss)] if ss else [])+["-i",f]+(["-t",str(t)] if t else [])+["-ac","1","-ar","22050","-f","f32le","-"]
    return np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,np.float32)
def lufs(f):
    e=subprocess.run(["ffmpeg","-i",f,"-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr
    I=[l for l in e.splitlines() if l.strip().startswith("I:")]
    return float(I[-1].split()[1]) if I else None
def info(f):
    x=load(f); sr=22050
    if len(x)==0: return None
    env=np.array([np.sqrt((x[i:i+441]**2).mean()) for i in range(0,len(x)-441,441)])  # 20ms
    db=20*np.log10(env+1e-9); pk=db.max()
    lead=np.argmax(db>pk-30)*0.02
    above=db>pk-25
    # eventos: grupos acima do limiar separados por >150ms de silêncio
    ev=0; gap=99
    for a in above:
        if a and gap>7: ev+=1
        gap = 0 if a else gap+1
    tail=(len(db)-1-np.where(above)[0].max())*0.02 if above.any() else 0
    sp=np.abs(np.fft.rfft(x)); fr=np.fft.rfftfreq(len(x),1/sr); cen=(sp*fr).sum()/sp.sum()
    return dict(dur=round(len(x)/sr,2), lead=round(lead,2), events=ev, tail=round(tail,2), cen=int(cen), peak=round(20*np.log10(np.abs(x).max()+1e-9),1))
if __name__=="__main__":
    for f in sys.argv[1:]:
        i=info(f); print(f"{f[-48:]:48s} " + (" ".join(f"{k}={float(v):g}" for k,v in i.items()) if i else "vazio"))
