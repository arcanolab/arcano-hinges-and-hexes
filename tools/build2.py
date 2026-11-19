import subprocess, os, json, shutil, numpy as np, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import qa
K="kenney/OGG/"; V="various/"; O="oga100/"; Q="qubodup/qubodup-DoorSet/ogg/qubodup-"; S="swishes/swishes/"
B="b2/"; R=B+"rpg80/"; X=B+"sfx100v2/sfx100v2_"; BR=B+"breaking/bfh1_"; MI=B+"metal_int/metal_interactions/"
ST=B+"steam/steam hisses - Marker #"; ICE=B+"ice/IceShatters/"; SW=B+"sword/sword - StarNinjas/sword."

def run(*a): subprocess.run(list(a), check=True)
def to_wav(src, dst, ss=None, t=None, pitch=None, extra=None):
    af = ["silenceremove=start_periods=1:start_threshold=-36dB:start_silence=0.005"]
    if pitch: af.insert(0, f"asetrate=44100*{pitch},aresample=44100")
    if extra: af.append(extra)
    cmd = ["ffmpeg","-v","error","-y"] + (["-ss",str(ss)] if ss is not None else []) + ["-i",src] + (["-t",str(t)] if t else []) + ["-ac","1","-ar","44100","-af",",".join(af), dst]
    run(*cmd)
def mix(srcs, dst, delays):
    ins=[]; fc=[]
    for i,(s,d) in enumerate(zip(srcs,delays)):
        ins += ["-i", s]; fc.append(f"[{i}:a]aresample=44100,aformat=channel_layouts=mono,adelay={int(d*1000)}[a{i}]")
    fc.append("".join(f"[a{i}]" for i in range(len(srcs))) + f"amix=inputs={len(srcs)}:normalize=0[o]")
    run("ffmpeg","-v","error","-y",*ins,"-filter_complex",";".join(fc),"-map","[o]",dst)
def loud(f):
    l = qa.lufs(f)
    if l is None or l < -60:
        x = qa.load(f); env=np.array([np.sqrt((x[i:i+1100]**2).mean()) for i in range(0,max(1,len(x)-1100),1100)])
        l = 20*np.log10(np.percentile(env,95)+1e-9) - 3
    return l
def finish(tmp, dst, maxlen, target):
    # corta no tamanho máximo com fade, iguala volume percebido, limita pico em -1 dBFS
    run("ffmpeg","-v","error","-y","-i",tmp,"-t",str(maxlen),"-af",f"afade=t=out:st={max(0,maxlen-0.2)}:d=0.2","/tmp/_c.wav")
    g = target - loud("/tmp/_c.wav")
    pk = 20*np.log10(np.abs(qa.load("/tmp/_c.wav")).max()+1e-9)
    g = min(g, -1.0 - pk + 7.0)   # até ~7 dB de redução de pico pelo limitador
    run("ffmpeg","-v","error","-y","-i","/tmp/_c.wav","-af",f"volume={g:.2f}dB,alimiter=limit=0.82:attack=1:release=60:level=disabled","-c:a","libvorbis","-q:a","5",dst)

def item(spec):
    """spec: caminho | dict(src, ss, t, pitch) | dict(mix=[...], delays=[...])"""
    if isinstance(spec, str): spec = {"src": spec}
    if "mix" in spec:
        parts=[]
        for i,s in enumerate(spec["mix"]):
            p=f"/tmp/_m{i}.wav"; item_to(s, p); parts.append(p)
        mix(parts, "/tmp/_mix.wav", spec["delays"]); return "/tmp/_mix.wav"
    to_wav(spec["src"], "/tmp/_i.wav", spec.get("ss"), spec.get("t"), spec.get("pitch"), spec.get("af")); return "/tmp/_i.wav"
def item_to(spec, dst):
    shutil.copy(item(spec), dst)

STONE_CLOSE = {"mix":[{"src":V+"grind_stone.wav","t":1.0}, R+"item_stone_02.ogg"], "delays":[0,0.85]}
SETS = {
 "wood":        {"open":[K+"doorOpen_1.ogg",K+"doorOpen_2.ogg",V+"door_open.wav"], "close":[K+"doorClose_1.ogg",K+"doorClose_2.ogg",K+"doorClose_3.ogg",V+"door_close.wav"], "lock":[K+"metalLatch.ogg"], "unlock":[O+"lock_open_01.ogg"], "test":[V+"cant_open.wav"]},
 "wood-creaky": {"open":[V+"door_creak_open.wav",O+"wood_squeak_01.ogg",O+"wood_squeak_02.ogg"], "close":[V+"door_creak_close.wav",O+"wood_close_01.ogg"], "lock":[K+"metalLatch.ogg"], "unlock":[O+"lock_open_01.ogg"], "test":[V+"cant_open.wav"]},
 "wood-heavy":  {"open":[Q+"DoorOpen05.ogg",Q+"DoorOpen07.ogg"], "close":[Q+"DoorClose04.ogg",Q+"DoorClose07.ogg",Q+"DoorClose08.ogg",O+"wood_slam_01.ogg"], "lock":[V+"lock.wav"], "unlock":[O+"lock_open_01.ogg"], "test":[V+"cant_open.wav"]},
 "metal":       {"open":[O+"metal_open_01.ogg",Q+"DoorOpen03.ogg",Q+"DoorOpen04.ogg"], "close":[O+"metal_close_01.ogg",O+"metal_slam_01.ogg",Q+"DoorClose05.ogg"], "lock":[K+"metalClick.ogg"], "unlock":[O+"lock_open_01.ogg"], "test":[MI+"metal_interaction1.wav"]},
 "bars":        {"open":[V+"grind_metal.wav",O+"metal_spring_01.ogg"], "close":[O+"metal_slam_01.ogg",V+"clang_metal.wav"], "lock":[O+"keys_01.ogg",V+"lock.wav"], "unlock":[O+"keys_02.ogg",O+"lock_open_01.ogg"], "test":[V+"clang_metal.wav",R+"chain_01.ogg"]},
 "stone":       {"open":[V+"grind_stone.wav",{"src":V+"grind_stone.wav","pitch":0.85},{"src":V+"grind_stone.wav","pitch":1.12}], "close":[STONE_CLOSE,{"mix":[{"src":V+"grind_stone.wav","t":0.9,"pitch":0.9}, R+"item_stone_03.ogg"],"delays":[0,0.8]}], "lock":[K+"metalClick.ogg"], "unlock":[K+"metalClick.ogg"], "test":[R+"item_stone_01.ogg"]},
 "cloth":       {"open":[K+"cloth1.ogg",K+"cloth2.ogg"], "close":[K+"cloth3.ogg",K+"cloth4.ogg"], "lock":[K+"beltHandle1.ogg"], "unlock":[K+"beltHandle2.ogg"], "test":[K+"clothBelt.ogg"]},
 "slide":       {"open":[V+"drawer_open.wav"], "close":[V+"drawer_close.wav"], "lock":[K+"metalLatch.ogg"], "unlock":[O+"lock_open_01.ogg"], "test":[V+"cant_open.wav"]},
 "window":      {"open":[K+"creak1.ogg",K+"creak2.ogg"], "close":[O+"wood_close_02.ogg",K+"doorClose_4.ogg"], "lock":[K+"metalLatch.ogg"], "unlock":[O+"lock_open_01.ogg"], "test":[V+"cant_open.wav"]},
 "hatch":       {"open":[V+"manhole_open.wav",O+"metal_open_01.ogg"], "close":[O+"metal_slam_01.ogg",O+"metal_close_01.ogg"], "lock":[K+"metalClick.ogg"], "unlock":[O+"lock_open_01.ogg"], "test":[MI+"metal_interaction1.wav"]},
 # cofre: porta pesada girando (metal_swing, grave) + trava
 "vault":       {"open":[{"mix":[R+"lock_01.ogg", MI+"metal_swing1.wav"],"delays":[0,0.3]}, {"mix":[R+"lock_03.ogg", {"src":MI+"metal_swing1.wav","pitch":0.85}],"delays":[0,0.3]}],
                 "close":[{"mix":[{"src":MI+"metal_swing1.wav","pitch":0.9}, MI+"metal_interaction2.wav"],"delays":[0,0.55]}, MI+"metal_interaction2.wav"],
                 "lock":[R+"lock_02.ogg"], "unlock":[R+"lock_01.ogg",R+"lock_03.ogg"], "test":[MI+"metal_interaction1.wav"]},
}
THUNDER = {"src": X+"thunder_01.ogg"}
TRAPS = {
 "explosion": [{"src":"explosion_chunky.mp3"}, {"src":"explosion_chunky.mp3","pitch":0.8}, {"mix":["explosion_chunky.mp3", BR+"rock_breaking_01.ogg"],"delays":[0,0.05]}],
 "lightning": [{"mix":["spark.wav", THUNDER],"delays":[0,0.05]}, {"mix":["buzz.ogg", {"src":X+"thunder_01.ogg","pitch":1.15}],"delays":[0,0.1]}, {"mix":["spark_cont.wav","spark.wav", {"src":X+"thunder_01.ogg","pitch":0.9}],"delays":[0,0.15,0.1]}],
 "dart": [{"mix":[S+"swish-1.wav", O+"wood_hit_01.ogg"],"delays":[0,0.12]}, {"mix":[S+"swish-2.wav", O+"wood_hit_03.ogg"],"delays":[0,0.12]}, {"mix":[S+"swish-5.wav", O+"wood_hit_05.ogg"],"delays":[0,0.12]}],
 "poison": [ST+"1.wav", ST+"3.wav", {"mix":[X+"air_01.ogg", R+"creature_slime_01.ogg"],"delays":[0,0.1]}],
 "frost": [{"mix":["b2/freeze.wav", ICE+"LedasLuzta4.ogg"],"delays":[0,0.7]}, {"mix":[ICE+"LedasLuzta5.ogg","b2/freeze.wav"],"delays":[0,0.05]}],
 "thunder": [{"mix":[THUNDER, BR+"hit_01.ogg"],"delays":[0,0]}, {"src":X+"thunder_01.ogg","pitch":0.85}],
 "rocks": [{"src":"b2/cave_in.ogg"}, {"mix":["b2/cave_in.ogg", BR+"rock_breaking_01.ogg"],"delays":[0,0.1]}, {"mix":[{"src":"b2/cave_in.ogg","pitch":0.85}, "b2/rock_break.ogg"],"delays":[0,0]}],
 "blade": [{"mix":[R+"blade_01.ogg", SW+"3.ogg"],"delays":[0,0.05]}, R+"blade_02.ogg", R+"blade_03.ogg"],
 "net": [{"mix":[S+"swish-8.wav", K+"cloth2.ogg", R+"chain_02.ogg"],"delays":[0,0.15,0.2]}, {"mix":[S+"swish-9.wav", K+"cloth4.ogg"],"delays":[0,0.15]}],
 "sleep": [{"mix":[ST+"2.wav", R+"spell_01.ogg"],"delays":[0,0]}, {"mix":[X+"air_02.ogg", R+"spell_02.ogg"],"delays":[0,0.1]}],
 "alarm": [{"src":"b2/alarm.ogg"}, {"mix":[V+"bell.wav","b2/alarm.ogg"],"delays":[0,0.3]}],
}
OUT="out2"; shutil.rmtree(OUT, ignore_errors=True)
counts={}
for name, acts in SETS.items():
    os.makedirs(f"{OUT}/doors/{name}", exist_ok=True); counts[name]={}
    for act, specs in acts.items():
        for i, sp in enumerate(specs, 1):
            finish(item(sp), f"{OUT}/doors/{name}/{act}-{i}.ogg", 2.2 if act in ("open","close") else 1.2, -20)
        counts[name][act]=len(specs)
os.makedirs(f"{OUT}/traps", exist_ok=True); tc={}
for name, specs in TRAPS.items():
    for i, sp in enumerate(specs, 1):
        finish(item(sp), f"{OUT}/traps/{name}-{i}.ogg", {"explosion":3.5,"lightning":3.0,"thunder":3.5,"rocks":3.0,"alarm":3.0,"poison":2.2,"sleep":2.2,"frost":2.5}.get(name,1.5), -16)
    tc[name]=len(specs)
json.dump({"doors":counts,"traps":tc}, open(f"{OUT}/counts.json","w"), indent=1)
print(json.dumps(tc)); print({k:sum(v.values()) for k,v in counts.items()})
