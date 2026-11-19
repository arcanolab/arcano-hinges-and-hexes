import os
src = open("build2.py").read().split("STONE_CLOSE =")[0]
exec(src)
BREAK = {
 "wood":  [{"mix":[O+"wood_slam_01.ogg", BR+"wood_breaking_01.ogg", BR+"wood_breaking_02.ogg", BR+"wood_falling_02.ogg"],"delays":[0,0.03,0.12,0.3]},
           {"mix":[O+"wood_slam_03.ogg", BR+"wood_breaking_03.ogg", BR+"wood_falling_01.ogg", O+"wood_falling_03.ogg"],"delays":[0,0.02,0.2,0.45]}],
 "metal": [{"mix":[O+"metal_slam_01.ogg", BR+"metal_hit_02.ogg", BR+"metal_falling_02.ogg"],"delays":[0,0.02,0.22]},
           {"mix":[V+"clang_metal.wav", BR+"metal_hit_05.ogg", BR+"metal_falling_04.ogg"],"delays":[0,0.03,0.25]}],
 "stone": [{"mix":[B+"rock_break.ogg", BR+"rock_breaking_01.ogg", BR+"rock_falling_03.ogg"],"delays":[0,0.05,0.3]},
           {"mix":[BR+"rock_breaking_02.ogg", BR+"rock_breaking_03.ogg", BR+"rock_falling_05.ogg"],"delays":[0,0.1,0.35]}],
 "glass": [{"mix":[O+"wood_slam_02.ogg", BR+"glass_breaking_01.ogg", BR+"glass_falling_01.ogg"],"delays":[0,0.02,0.3]},
           {"mix":[BR+"glass_breaking_03.ogg", BR+"glass_breaking_05.ogg", BR+"glass_falling_03.ogg"],"delays":[0,0.08,0.3]}],
 "cloth": [{"mix":[K+"cloth1.ogg", {"src":K+"cloth3.ogg","pitch":0.8}, O+"wood_falling_01.ogg"],"delays":[0,0.08,0.3]},
           {"mix":[{"src":K+"cloth2.ogg","pitch":0.85}, K+"cloth4.ogg", O+"wood_falling_05.ogg"],"delays":[0,0.1,0.3]}],
}
out="out2/break"; os.makedirs(out, exist_ok=True)
for mat, specs in BREAK.items():
    for i,s in enumerate(specs,1):
        finish(item(s), f"{out}/{mat}-{i}.ogg", 2.6, -17)
        print(mat, i, qa.info(f"{out}/{mat}-{i}.ogg") if hasattr(qa,'info') else '')
