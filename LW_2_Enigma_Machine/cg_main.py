import sys
import math

operation = input()
pseudo_random_number = int(input())
rotors = []
for i in range(3):
    rotor = input()
    rotors.append(rotor)

message = input()
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

# Write an answer using print
# To debug: print("Debug messages...", file=sys.stderr, flush=True)

def run_rotor_x(alph_dst: str, alph_src, text: str) -> str:

    res = ""
    for sym in text:
        idx_src = alph_src.index(sym)
        sym_dst = alph_dst[idx_src]
        res += sym_dst

    return res

def run_chaesar(text: str, alph: str, shift: int, dir_frwd: bool) -> str:

    res = ""
    for i, sym in enumerate(text):
        idx_src = alph.index(sym)

        if dir_frwd:
            idx_dst = (idx_src + i + shift) % len(alph)
        else:
            idx_dst = (idx_src - i - shift) % len(alph)

        sym_dst = alph[idx_dst]
        res += sym_dst

    return res

if (operation == "ENCODE"):
    o1 = run_chaesar(text=message, alph=ALPHABET, shift=pseudo_random_number, dir_frwd=True)
    o2 = run_rotor_x(alph_dst=rotors[0], alph_src=ALPHABET, text=o1)
    o3 = run_rotor_x(alph_dst=rotors[1], alph_src=ALPHABET, text=o2)
    o4 = run_rotor_x(alph_dst=rotors[2], alph_src=ALPHABET, text=o3)
    
elif (operation == "DECODE"):
    o1 = run_rotor_x(alph_dst=ALPHABET, alph_src=rotors[2], text=message)
    o2 = run_rotor_x(alph_dst=ALPHABET, alph_src=rotors[1], text=o1)
    o3 = run_rotor_x(alph_dst=ALPHABET, alph_src=rotors[0], text=o2)
    o4 = run_chaesar(text=o3, alph=ALPHABET, shift=pseudo_random_number, dir_frwd=False)
    
else:
    print("Invalid operation", file=sys.stderr, flush=True)

print(o4)

