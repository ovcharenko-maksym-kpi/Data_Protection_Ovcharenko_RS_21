import sys
import math

message = input()

EN_FREQ = {
    "A": 8.08, "B": 1.67, "C": 3.18, "D": 3.99, "E": 12.56, "F": 2.17,
    "G": 1.80, "H": 5.27, "I": 7.24, "J": 0.14, "K": 0.63,  "L": 4.04,
    "M": 2.60, "N": 7.38, "O": 7.47, "P": 1.91, "Q": 0.09,  "R": 6.42,
    "S": 6.59, "T": 9.15, "U": 2.79, "V": 1.00, "W": 1.89,  "X": 0.21,
    "Y": 1.65, "Z": 0.07,
}

ALPHABET_UPPER = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
ALPHABET_LOWER = "abcdefghijklmnopqrstuvwxyz"

def decrypt_caesar(text: str, shift: int) -> str:
    
    text_dec = ""
    for sym in text:

        if sym not in ALPHABET_UPPER and sym not in ALPHABET_LOWER:
            text_dec += sym
            continue
        
        lower = False
        if sym in ALPHABET_LOWER:
            lower = True
            sym = sym.upper()

        idx_alph = ALPHABET_UPPER.index(sym)
        idx =  (idx_alph - shift) % len(ALPHABET_UPPER)
        sym_dec = ALPHABET_UPPER[idx]

        if lower:
            sym_dec = sym_dec.lower()
        
        text_dec += sym_dec

    return text_dec

def calc_stats(text_dec: str) -> float:
    text_upper = text_dec.upper()
    counts = {}
    total = 0

    for sym in ALPHABET_UPPER:
        cnt = text_upper.count(sym)
        counts[sym] = cnt
        total += cnt

    if total == 0:
        return float("inf")

    chi_sq = 0.0
    for sym in ALPHABET_UPPER:
        exp = total * (EN_FREQ[sym] / 100)
        obsrv = counts[sym]
        chi_sq += ((obsrv - exp) ** 2) / exp

    return chi_sq

best_score = float('inf')
best_text = ""

for shift in range(len(ALPHABET_UPPER)):
    text_dec = decrypt_caesar(text=message, shift=shift)
    score = calc_stats(text_dec=text_dec)

    if score < best_score:
        best_score = score
        best_text = text_dec

print(best_text)

