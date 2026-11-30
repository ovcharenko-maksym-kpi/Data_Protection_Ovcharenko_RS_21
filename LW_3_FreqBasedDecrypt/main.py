EN_FREQ = {
    "A": 8.08, "B": 1.67, "C": 3.18, "D": 3.99, "E": 12.56, "F": 2.17,
    "G": 1.80, "H": 5.27, "I": 7.24, "J": 0.14, "K": 0.63,  "L": 4.04,
    "M": 2.60, "N": 7.38, "O": 7.47, "P": 1.91, "Q": 0.09,  "R": 6.42,
    "S": 6.59, "T": 9.15, "U": 2.79, "V": 1.00, "W": 1.89,  "X": 0.21,
    "Y": 1.65, "Z": 0.07,
}

ALPHABET_UPPER = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
ALPHABET_LOWER = "abcdefghijklmnopqrstuvwxyz"


def validate_inputs(message: str) -> None:

    if len(message) == 0:
        raise ValueError("Шифртекст не може бути пустим")

    has_letter = False
    for sym in message:
        if sym in ALPHABET_UPPER or sym in ALPHABET_LOWER:
            has_letter = True
            break

    if not has_letter:
        raise ValueError("Шифртекст повинен містити хоча б одну англійську літеру (A-Z, a-z)")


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
        idx = (idx_alph - shift) % len(ALPHABET_UPPER)
        sym_dec = ALPHABET_UPPER[idx]

        if lower:
            sym_dec = sym_dec.lower()

        text_dec += sym_dec

    return text_dec


def encrypt_caesar(text: str, shift: int) -> str:

    return decrypt_caesar(text=text, shift=-shift)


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


def crack_caesar(message: str) -> tuple[int, str]:

    validate_inputs(message)

    best_score = float("inf")
    best_shift = 0
    best_text = ""

    for shift in range(len(ALPHABET_UPPER)):
        text_dec = decrypt_caesar(text=message, shift=shift)
        score = calc_stats(text_dec=text_dec)

        if score < best_score:
            best_score = score
            best_shift = shift
            best_text = text_dec

    return best_shift, best_text


def run_tests() -> None:

    cg_cipher = "Iuhtxhqfb dqdobvlv euhdnv wkh Fdhvdu flskhu lq d iudfwlrq ri d vhfrqg ! Wub lw brxuvhoi dqg vhh krz zhdn lw uhdoob lv"
    cg_expected = "Frequency analysis breaks the Caesar cipher in a fraction of a second ! Try it yourself and see how weak it really is"
    shift_found, dec = crack_caesar(cg_cipher)
    assert shift_found == 3, f"Очікував зсув 3, отримав {shift_found}"
    assert dec == cg_expected, f"Очікував {cg_expected}, отримав {dec}"
    print(f"[OK] Test | знайдений зсув={shift_found:2d}")

    samples = [
        (7, "To be, or not to be, that is the question: whether 'tis nobler in the mind to suffer the slings and arrows of outrageous fortune."),
        (13, "Wake up, Mister Freeman. Your services at Black Mesa are required once again, and the choice of what happens next is entirely yours."),
        (21, "Kerckhoffs's principle states that a cryptosystem should remain secure even if everything about the system, except the key, is public knowledge."),
    ]

    for shift, msg in samples:
        cipher = encrypt_caesar(text=msg, shift=shift)
        found_shift, restored = crack_caesar(cipher)
        assert found_shift == shift, f"Невірний зсув: очікував {shift}, отримав {found_shift}"
        assert restored == msg, f"Перевірка провалилась для зсуву {shift}: отримав {restored}"
        print(f"[OK] зсув={found_shift:2d} | {cipher[:35]}... -> {restored[:35]}...")

    print("Усі assert пройшли")


if __name__ == "__main__":
    run_tests()