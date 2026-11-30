ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

DEFAULT_ROTORS = [
    "BDFHJLCPRTXVZNYEIWGAKMUSQO",
    "AJDKSIRUXBLHWTMCQGZNPYFVOE",
    "EKMFLGDQVZNTOWYHXUSPAIBRCJ",
]


def validate_inputs(operation: str, rotors: list[str], message: str) -> None:

    if operation != "ENCODE" and operation != "DECODE":
        raise ValueError(f"Невалідна операція: {operation}")

    if len(rotors) != 3:
        raise ValueError("Потрібно 3 ротори")

    for idx, rotor in enumerate(rotors):
        if len(rotor) != len(ALPHABET) or set(rotor) != set(ALPHABET):
            raise ValueError(f"Ротор {idx} повинен мати 26-символьну таблицю підстановки")

    if len(message) == 0:
        raise ValueError("Текст (шифртекст) не може бути пустим")

    for sym in message:
        if sym not in ALPHABET:
            raise ValueError(f"Символ '{sym}' не входить до алфавіту (A-Z)")


def run_rotor_x(alph_dst: str, alph_src: str, text: str) -> str:

    res = ""
    for sym in text:
        idx_src = alph_src.index(sym)
        sym_dst = alph_dst[idx_src]
        res += sym_dst

    return res


def run_caesar(text: str, alph: str, shift: int, dir_frwd: bool) -> str:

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


def run_enigma(operation: str, shift: int, rotors: list[str], message: str) -> str:

    validate_inputs(operation, rotors, message)

    if operation == "ENCODE":
        o1 = run_caesar(text=message, alph=ALPHABET, shift=shift, dir_frwd=True)
        o2 = run_rotor_x(alph_dst=rotors[0], alph_src=ALPHABET, text=o1)
        o3 = run_rotor_x(alph_dst=rotors[1], alph_src=ALPHABET, text=o2)
        o4 = run_rotor_x(alph_dst=rotors[2], alph_src=ALPHABET, text=o3)
        return o4

    o1 = run_rotor_x(alph_dst=ALPHABET, alph_src=rotors[2], text=message)
    o2 = run_rotor_x(alph_dst=ALPHABET, alph_src=rotors[1], text=o1)
    o3 = run_rotor_x(alph_dst=ALPHABET, alph_src=rotors[0], text=o2)
    o4 = run_caesar(text=o3, alph=ALPHABET, shift=shift, dir_frwd=False)
    return o4


def run_tests() -> None:

    enc = run_enigma("ENCODE", 4, DEFAULT_ROTORS, "AAA")
    assert enc == "KQF", f"Очікував KQF, отримав {enc}"

    dec = run_enigma("DECODE", 9, DEFAULT_ROTORS, "GGCQGYVWDFDVJ")
    assert dec == "IHATEANTROPIC", f"Очікував IHATEANTROPIC, отримав {dec}"

    samples = [
        (0, "HELLOENIGMA"),
        (7, "DATAPROTECTIONKPI"),
        (25, "ILIKEBIGBLACKFOXESWITHSILVERTAILS"),
    ]
    for shift, msg in samples:
        cipher = run_enigma("ENCODE", shift, DEFAULT_ROTORS, msg)
        restored = run_enigma("DECODE", shift, DEFAULT_ROTORS, cipher)
        assert restored == msg, f"Перевірка провалилась для {msg}: отримав {restored}"
        print(f"[OK] зсув={shift:2d} | {msg} -> {cipher} -> {restored}")

    print("Усі assert пройшли")


if __name__ == "__main__":
    run_tests()