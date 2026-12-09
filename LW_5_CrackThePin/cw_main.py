import hashlib


def crack(hash):
    for pin_atmpt in range(100000):
        pin_atmpt = f"{pin_atmpt:05d}"
        hash_atmpt = hashlib.md5(pin_atmpt.encode()).hexdigest()
        if (hash_atmpt == hash):
            return pin_atmpt
