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