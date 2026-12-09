def encode(string):
    bits = ""
    for ch in string:
        ascii = ord(ch)
        bitstr = f"{ascii:08b}"
        for bit in bitstr:
            bits += (bit * 3)
    return bits


def decode(bits):
    string = ""
    corr_bits = ""
    for i in range(0, len(bits), 3):
        section = bits[i : i + 3]
        if section.count('1') >= 2:
            corr_bits += "1"
        else:
            corr_bits += "0"

    for i in range(0, len(corr_bits), 8):
        byte = corr_bits[i : i + 8]
        ascii = int(byte, 2)
        string += (chr(ascii))

    return string
