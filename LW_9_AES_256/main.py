IRREDUCIBLE_POLYN = 0x11B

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

