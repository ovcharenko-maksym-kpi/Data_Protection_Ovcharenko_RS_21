import sys
import math

msg1_hex = input()
msg2_hex = input()
msg3_hex = input()

print(f"Debug: msg1_hex: {msg1_hex}; msg2_hex: {msg2_hex}; msg3_hex: {msg3_hex}", file=sys.stderr, flush=True)

def conv_msg_from_hex_to_bytes(msg: str) -> bytes:
    return bytes.fromhex(msg)

def conv_msg_from_bytes_to_ascii(msg_bytes: bytes) -> str:
    return msg_bytes.decode('ascii')

def xor_two_bytes_strings(str1: bytes, str2: bytes) -> bytes:
    if len(str1) != len(str2):
        raise ValueError("Strings are of different lengths")
    return bytes(a ^ b for a, b in zip(str1, str2))

msg1_bytes = conv_msg_from_hex_to_bytes(msg1_hex)
msg2_bytes = conv_msg_from_hex_to_bytes(msg2_hex)
msg3_bytes = conv_msg_from_hex_to_bytes(msg3_hex)

alice_key_bytes = xor_two_bytes_strings(msg2_bytes, msg3_bytes)

message_bytes = xor_two_bytes_strings(alice_key_bytes, msg1_bytes)
message_ascii = conv_msg_from_bytes_to_ascii(message_bytes)

print(f"Debug: message: {message_ascii}", file=sys.stderr, flush=True)

print(message_ascii)


