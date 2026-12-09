import hashlib


def crack(hash):
    for pin_atmpt in range(100000):
        pin_atmpt = f"{pin_atmpt:05d}"
        hash_atmpt = hashlib.md5(pin_atmpt.encode()).hexdigest()
        if (hash_atmpt == hash):
            return pin_atmpt


def run_tests() -> None:

    samples = [
        ("827ccb0eea8a706c4c34a16891f84e7b", "12345"),
        ("86aa400b65433b608a9db30070ec60cd", "00078"),
    ]
    for hash, pin in samples:
        found = crack(hash)
        assert found == pin, f"Очікував {pin}, отримав {found}"
        print(f"[OK] {hash} -> {found}")

    print("Усі assert пройшли")


if __name__ == "__main__":
    run_tests()
