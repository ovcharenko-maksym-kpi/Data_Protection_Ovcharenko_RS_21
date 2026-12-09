def scanner(qrcode):
    bits = ""
    going_up = True

    for col in (20, 18, 16, 14):
        rows = range(20, 8, -1) if going_up else range(9, 21)
        for r in rows:
            for c in (col, col - 1):
                bit = qrcode[r][c]
                if (r + c) % 2 == 0:
                    bit ^= 1
                bits += str(bit)
        going_up = not going_up

    msg_len = int(bits[4:12], 2)
    res = ""
    for i in range(msg_len):
        byte = bits[12 + i * 8 : 12 + (i + 1) * 8]
        res += chr(int(byte, 2))

    return res
