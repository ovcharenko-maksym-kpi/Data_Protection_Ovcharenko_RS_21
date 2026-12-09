import os


def conv_msg_from_hex_to_bytes(msg: str) -> bytes:
    return bytes.fromhex(msg)

def conv_msg_from_bytes_to_ascii(msg_bytes: bytes) -> str:
    return msg_bytes.decode('ascii')

def xor_two_bytes_strings(str1: bytes, str2: bytes) -> bytes:
    if len(str1) != len(str2):
        raise ValueError("Strings are of different lengths")
    return bytes(a ^ b for a, b in zip(str1, str2))


def decrypt(msg1_hex: str, msg2_hex: str, msg3_hex: str) -> str:

    msg1_bytes = conv_msg_from_hex_to_bytes(msg1_hex)
    msg2_bytes = conv_msg_from_hex_to_bytes(msg2_hex)
    msg3_bytes = conv_msg_from_hex_to_bytes(msg3_hex)

    alice_key_bytes = xor_two_bytes_strings(msg2_bytes, msg3_bytes)

    message_bytes = xor_two_bytes_strings(alice_key_bytes, msg1_bytes)
    return conv_msg_from_bytes_to_ascii(message_bytes)


def encrypt(message: str) -> tuple[str, str, str]:

    msg_bytes = message.encode('ascii')
    alice_key = os.urandom(len(msg_bytes))
    bob_key = os.urandom(len(msg_bytes))

    msg1 = xor_two_bytes_strings(msg_bytes, alice_key)
    msg2 = xor_two_bytes_strings(msg1, bob_key)
    msg3 = xor_two_bytes_strings(msg2, alice_key)

    return msg1.hex(), msg2.hex(), msg3.hex()


def run_tests() -> None:

    msg1_hex = "391813c092a2d5ac9acb705dfe41be3df08de67d1145cbcc3f"
    msg2_hex = "03adeae2c8c2f2336c8a8d312733c2456e76e0b2d9068adc3f"
    msg3_hex = "72d0954e354045f09461dc4c911d0b58ff8963efb12c34303f"
    message = decrypt(msg1_hex, msg2_hex, msg3_hex)
    assert message == "Hello bob ! How are you ?", f"Очікував 'Hello bob ! How are you ?', отримав {message}"
    print(f"[OK] Test | {message}")

    samples = ["Hey ! I'm listening", "Not a chance !", "Who laughs last laughs longest"]
    for msg in samples:
        msg1_hex, msg2_hex, msg3_hex = encrypt(msg)
        message = decrypt(msg1_hex, msg2_hex, msg3_hex)
        assert message == msg, f"Перевірка провалилась для {msg}: отримав {message}"
        print(f"[OK] {msg1_hex[:20]}... -> {message}")

    print("Усі assert пройшли")


if __name__ == "__main__":
    run_tests()
