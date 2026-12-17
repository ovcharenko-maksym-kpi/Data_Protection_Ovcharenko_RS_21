IRREDUCIBLE_POLYN = 0x11B
AFFINE_TRANSFORM_CONST = 0x63

def add_poly(a: int, b: int) -> int:
    return a^b

def xor_reduction(a: int) -> int:
    return a ^ IRREDUCIBLE_POLYN

def mult_pol_by_x(a: int) -> int:
    a = (a << 1)

    if ((a >> 8) & 0x01):
        a = xor_reduction(a)

    return a   

def mult_poly(a: int, b: int) -> int:
    
    res = 0
    
    for _ in range(8):
        if (b & 0x01):
            res ^= a

        a = mult_pol_by_x(a)
        b = (b >> 1)

    return res

# у полі галуа 2^8 рівно 255 ненульових елементів (255 різних поліномів)
# тому повернення на один крок назад це те саме що пройти 254 кроки вперед (бо на 255 кроці гарантовано повертаємося в a^255 = 1)
def poly_inv(a: int) -> int:

    # окремий випадок за стандартом AES 
    if (a == 0):
        return 0

    # мала теорема Ферма
    return pow_poly(a, 254)

def pow_poly(a: int, exp: int) -> int:
    res = 1

    while exp > 0:
        if (exp & 0x01):
            res = mult_poly(res, a)

        a = mult_poly(a, a)
        exp = (exp >> 1)

    return res

def cycl_shift_left(b: int, shift: int) -> int:
    
    shift %= 8

    # частина, що вилізла
    cameout = ((b << shift) & 0xFF00)

    cameout = (cameout >> 8)
    # частина, що лишилась
    leftover = ((b << shift) & 0xFF)

    # склеюємо
    return (cameout | leftover)

def affine_transform(b: int) -> int:

    res = b
        
    for k in range(1, 5):
        res ^= cycl_shift_left(b, k)

    res ^= AFFINE_TRANSFORM_CONST

    return res

def build_sbox() -> list[int]:

    sbox = []
    for i in range(256):
        inv = poly_inv(i)
        trans = affine_transform(inv)
        sbox.append(trans)

    return sbox

def build_rcon(count: int) -> list[int]:
    rcon = []

    val = 0x01 # x^0
    for _ in range(count):
        rcon.append(val)
        val = mult_pol_by_x(val)

    return rcon

def bytes_to_state(blck: bytes) -> list[list[int]]:
    rows = cols = 4

    state = []
    for r in range(rows):
        row_curr = []
        for c in range(cols):
            idx = c * rows + r
            row_curr.append(blck[idx])

        state.append(row_curr)

    return state

def state_to_bytes(state: list[list[int]]) -> bytes:

    rows = cols = 4

    blck = bytearray()

    for c in range(cols):
        for r in range(rows):
            blck.append(state[r][c])

    return bytes(blck)

def left_cycl_shift_word(word: list[int]) -> list[int]:

    return word[1:] + word[:1]

def subst_word(word: list[int], sbox: list[int]) -> list[int]:

    for i in range(len(word)):
        word[i] = sbox[word[i]]

    return word

def expand_key(key: bytes, sbox: list[int], rcon: list[int]) -> list[list[int]]:

    words = []

    for j in range(0, len(key), 4):
        word = []
        for i in range(4):
            word.append(key[j+i])

        words.append(word)

    for i in range(8, 60):
        temp = words[i-1][:]

        if (i % 8 == 0):
            temp = left_cycl_shift_word(temp)
            temp = subst_word(temp, sbox)

            temp[0] ^= rcon[i // 8 - 1]

        elif (i % 8 == 4):
            temp = subst_word(temp, sbox)

        new_word = []
        for h in range(4):
            new_word.append(temp[h] ^ words[i-8][h])

        words.append(new_word)

    return words

def add_round_key(state: list[list[int]], round_key_words: list) -> list[list[int]]:

    new_state = []

    for r in range(4):
        row = []
        for c in range(4):
            res = state[r][c] ^ round_key_words[c][r]

            row.append(res)

        new_state.append(row)

    return new_state

def sub_bytes(state: list[list[int]], sbox: list[int]) -> list[list[int]]:
    
    new_state = []
    for r in range(4):
        row = []
        for c in range(4):
            res = sbox[state[r][c]]

            row.append(res)

        new_state.append(row)

    return new_state

def shift_rows(state: list[list[int]]) -> list[list[int]]:

    new_state = []
    for r in range(4):
        row = state[r]
        shifted_row = row[r:] + row[:r]

        new_state.append(shifted_row)

    return new_state

def mix_columns(state: list[list[int]]) -> list[list[int]]:


    new_state = [[0] * 4 for _ in range(4)]
    
    for c in range(4):
        s0 = state[0][c]
        s1 = state[1][c]
        s2 = state[2][c]
        s3 = state[3][c]

        s0_new = mult_poly(s0, 2) ^ mult_poly(s1, 3) ^ s2 ^ s3
        s1_new = s0 ^ mult_poly(s1, 2) ^ mult_poly(s2, 3) ^ s3
        s2_new = s0 ^ s1 ^ mult_poly(s2, 2) ^ mult_poly(s3, 3)
        s3_new = mult_poly(s0, 3) ^ s1 ^ s2 ^ mult_poly(s3, 2)
                        
        new_state[0][c] = s0_new
        new_state[1][c] = s1_new
        new_state[2][c] = s2_new
        new_state[3][c] = s3_new
                                
    return new_state

def encrypt_block(blck: bytes, rnd_keys: list[list[int]], sbox: list[int]) -> bytes:

    state = bytes_to_state(blck)

    state = add_round_key(state, rnd_keys[0:4])

    for rnd in range(1, 14):
        state = sub_bytes(state, sbox)
        state = shift_rows(state)
        state = mix_columns(state)
        state = add_round_key(state, rnd_keys[4*rnd : 4*rnd + 4])

    state = sub_bytes(state, sbox)
    state = shift_rows(state)
    state = add_round_key(state, rnd_keys[56:60])

    return state_to_bytes(state)

def xor_bytes(a: bytes, b: bytes) -> bytes:
    res = bytearray()
    for x,y in zip(a, b):
        res.append(x ^ y)

    return bytes(res)

def aes_ctr(data: bytes, key: bytes, nonce: bytes) -> bytes:
    if ((len(key) != 32) or (len(nonce) != 8)):
        raise ValueError("Ключ або нонц неправильної довжини")

    sbox = build_sbox()
    rcon = build_rcon(7)

    rkeys = expand_key(key, sbox, rcon)

    res = bytearray()

    for ctr in range(0, len(data), 16):

        blck_idx = ctr // 16
        
        ctr_blck = nonce + blck_idx.to_bytes(8, "big")

        gamma_blck = encrypt_block(ctr_blck, rkeys, sbox)

        data_blck = data[ctr : ctr + 16]

        res_blck = xor_bytes(data_blck, gamma_blck)

        res += res_blck

    return bytes(res)

def encrypt_aes_256_ctr(plaintext: bytes, key: bytes, nonce: bytes) -> bytes:
    return aes_ctr(plaintext, key, nonce)

def decrypt_aes_256_ctr(ciphertext: bytes, key: bytes, nonce: bytes) -> bytes:
    return aes_ctr(ciphertext, key, nonce)


if __name__ == "__main__":

    assert(add_poly(0x57, 0x83) == 0xD4)
    assert(mult_pol_by_x(0x57) == 0xAE)
    assert(mult_pol_by_x(0xAE) == 0x47)
    assert(mult_poly(0x57, 0x83) == 0xC1)
    assert(mult_poly(0x57, 0x13) == 0xFE)

    # за самим визначенням оберненого a * a^-1 = 1
    assert(mult_poly(0x53, poly_inv(0x53)) == 0x01)

    # щоб не робити циклічну перевірку (перевірка піднесення до степеня залежить від оберненого обернене залежить від піднесення до степеня)
    # тому використовуємо множення mult_poly та еталон із FIPS-197
    assert(poly_inv(0x53) == 0xCA)
    assert(poly_inv(0x00) == 0x00)
    assert(pow_poly(0x57, 255) == 0x01)
    assert(pow_poly(0x57, 254) == poly_inv(0x57))

    assert(cycl_shift_left(0xCA, 2) == 0x2B)
    assert(cycl_shift_left(0xCA, 1) == 0x95)
    assert(cycl_shift_left(0xCA, 9) == 0x95)
    assert(cycl_shift_left(0xCA, 0) == 0xCA)
    assert(cycl_shift_left(0xCA, 8) == 0xCA)

    # перший шар (над примітивами)

    assert(affine_transform(0x00) == 0x63)
    assert(affine_transform(0xCA) == 0xED)

    sbox = build_sbox()
    assert(len(sbox) == 256)
    assert(sbox[0x00] == 0x63)
    assert(sbox[0x53] == 0xED)
    assert(sbox[0xFF] == 0x16)

    rcon_7 = build_rcon(7)
    assert(rcon_7 == [0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40])
    rcon_10 = build_rcon(10)
    assert(rcon_10[8] == 0x1B and rcon_10[9] == 0x36)

    # другий шар
    state = bytes_to_state(bytes(range(16)))

    assert(state[0] == [0, 4, 8, 12] and state[1] == [1, 5, 9, 13])
    assert(state_to_bytes(state) == bytes(range(16)))

    # третій шар

    assert(left_cycl_shift_word([0x01, 0x02, 0x03, 0x04]) == [0x02, 0x03, 0x04, 0x01])
    assert(subst_word([0x00, 0x53, 0xFF, 0x00], sbox) == [0x63, 0xED, 0x16, 0x63])

    w = expand_key(bytes(range(32)), sbox, rcon_7)

    assert(len(w) == 60)

    assert(w[0] == [0x00, 0x01, 0x02, 0x03])
    assert(w[7] == [0x1C, 0x1D, 0x1E, 0x1F])
    assert(w[8] == [0xA5, 0x73, 0xC2, 0x9F])

    # четвертий шар (логічні операції по раундах)

    st = bytes_to_state(bytes.fromhex("00112233445566778899aabbccddeeff"))
    new_st = add_round_key(st, w[0:4])

    assert(new_st == [    [0x00, 0x40, 0x80, 0xC0],    [0x10, 0x50, 0x90, 0xD0],    [0x20, 0x60, 0xA0, 0xE0],    [0x30, 0x70, 0xB0, 0xF0],])

    st = [
        [0x00, 0x53, 0xFF, 0x00],
        [0x53, 0xFF, 0x00, 0x53],
        [0xFF, 0x00, 0x53, 0xFF],
        [0x00, 0x00, 0x00, 0x00],
    ]
    new_st = sub_bytes(st, sbox)
    assert (new_st == [
        [0x63, 0xED, 0x16, 0x63],
        [0xED, 0x16, 0x63, 0xED],
        [0x16, 0x63, 0xED, 0x16],
        [0x63, 0x63, 0x63, 0x63],
    ])

    st = bytes_to_state(bytes(range(16)))
    new_st = shift_rows(st)
    assert (new_st == [
        [0, 4, 8, 12],
        [5, 9, 13, 1],
        [10, 14, 2, 6],
        [15, 3, 7, 11],
    ])

    st = [
        [0xDB, 0x01, 0x00, 0x00],
        [0x13, 0x01, 0x00, 0x00],
        [0x53, 0x01, 0x00, 0x00],
        [0x45, 0x01, 0x00, 0x00],
    ]
    new_st = mix_columns(st)
    assert (new_st == [
        [0x8E, 0x01, 0x00, 0x00],
        [0x4D, 0x01, 0x00, 0x00],
        [0xA1, 0x01, 0x00, 0x00],
        [0xBC, 0x01, 0x00, 0x00],
    ])

    # FIPS-197 Appendix C.3 (AES-256)
    pt = bytes.fromhex("00112233445566778899aabbccddeeff")
    expected_ct = bytes.fromhex("8ea2b7ca516745bfeafc49904b496089")
    assert (encrypt_block(pt, w, sbox) == expected_ct)

    # п'ятий шар ФІНАЛЬНЙИ !!!

    assert xor_bytes(b"\x0f\xf0", b"\xff\x0f\xaa") == b"\xf0\xff"

    key = bytes(range(32))
    nonce = bytes.fromhex("0102030405060708")
    msg = "КПІ РТФ Овчаренко Максим РС-61мн AES-256 CTR працює без криптобібліотек!".encode("utf-8")

    ct = encrypt_aes_256_ctr(msg, key, nonce)
    assert (len(ct) == len(msg))
    assert (ct != msg)
    assert (decrypt_aes_256_ctr(ct, key, nonce) == msg)

    assert (decrypt_aes_256_ctr(encrypt_aes_256_ctr(b"", key, nonce), key, nonce) == b"")
    assert (decrypt_aes_256_ctr(encrypt_aes_256_ctr(b"hi", key, nonce), key, nonce) == b"hi")

    nonce2 = bytes.fromhex("0102030405060709")
    assert (encrypt_aes_256_ctr(msg, key, nonce) != encrypt_aes_256_ctr(msg, key, nonce2))

    # демо
    print("Повідомлення:", msg.decode("utf-8"))
    print("Ключ:", key.hex())
    print("Nonce:", nonce.hex())
    print("Шифротекст:", ct.hex())
    print("Розшифровано:", decrypt_aes_256_ctr(ct, key, nonce).decode("utf-8"))

    # звірка з бібліотекою (якщо встановлена)
    lib_ct = None
    try:
        from Crypto.Cipher import AES
        lib_ct = AES.new(key, AES.MODE_CTR, nonce=nonce, initial_value=0).encrypt(msg)
        lib_name = "pycryptodome"
    except ImportError:
        try:
            from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
            enc = Cipher(algorithms.AES(key), modes.CTR(nonce + bytes(8))).encryptor()
            lib_ct = enc.update(msg) + enc.finalize()
            lib_name = "cryptography"
        except ImportError:
            print("Бібліотеки pycryptodome/cryptography немає, звірку пропущено")

    if lib_ct is not None:
        assert ct == lib_ct
        print("Шифротекст збігається з", lib_name)
