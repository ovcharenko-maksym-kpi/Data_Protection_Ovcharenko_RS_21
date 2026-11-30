import numpy as np          
from PIL import Image 
from pathlib import Path

def run_lfsr_cycle(state_curr: int, poly: tuple[int, ...], bitlength: int = 16) -> int:
    if state_curr == 0:
        raise ValueError("Поточний стан не може бути нульовим")
    
    Din = 0
    for pwr in poly:
        tap = bitlength - pwr
        Qx = (state_curr >> tap) & 1
        Din = Din ^ Qx

    state_nxt = (state_curr >> 1) | (Din << (bitlength - 1))
    return state_nxt

def gen_substitution_table(seed: int, cycles: int, poly: tuple[int, ...]) -> list:
    if seed == 0:
        raise ValueError("Seed не можу бути нульовим")
    if cycles <= 0:
        raise ValueError("cycles має бути більше 0")

    state = seed
    table = []

    for _ in range(cycles):
        state = run_lfsr_cycle(state, poly)
        table.append(state % cycles)

    return table

def open_image(filepath: str | Path) -> np.ndarray:
    try:
        with Image.open(filepath) as img:
            return np.array(img)
        
    except FileNotFoundError:
        raise ValueError(f"Картинку {filepath} не знайдено")

def save_image(img_arr: np.ndarray, filepath: str | Path) -> None:
    img_orig = Image.fromarray(img_arr)
    img_orig.save(filepath)

def prepare_image(img_arr: np.ndarray, rows: int, cols: int) -> np.ndarray:
    h, w = img_arr.shape[:2]
    w_new = w - (w % cols)
    h_new = h - (h % rows)
    w_new = max(cols, w_new)
    h_new = max(rows, h_new)

    img_orig = Image.fromarray(img_arr)
    img_resized = img_orig.resize((w_new, h_new), resample=Image.Resampling.LANCZOS)
    return np.array(img_resized)

def split_image(img_arr: np.ndarray, rows: int, cols: int) -> list:
    h, w = img_arr.shape[:2]
    bh = h // rows
    bw = w // cols

    blocks = []
    for r in range(rows):
        for c in range(cols):
            block = img_arr[r*bh : (r+1)*bh, c*bw : (c+1)*bw]
            blocks.append(block)

    return blocks

def merge_image(blocks: list, rows: int, cols: int) -> np.ndarray:
    row_strips = []
    for r in range(rows):
        row_blocks = blocks[r * cols : (r+1) * cols]
        row_strips.append(np.hstack(row_blocks))

    return np.vstack(row_strips)

def encrypt_blocks(blocks: list, table: list) -> list:
    res = blocks.copy()
    for i in range(len(table)):
        j = table[i]
        tmp = res[i]
        res[i] = res[j]
        res[j] = tmp
    return res

def decrypt_blocks(blocks: list, table: list) -> list:
    res = blocks.copy()
    for i in reversed(range(len(table))):
        j = table[i]
        tmp = res[i]
        res[i] = res[j]
        res[j] = tmp
    return res

# https://www.partow.net/programming/polynomials/index.html
# примітивний поліном над полем Галуа GF(2): x^16 + x^12 + x^3 + x^1 + 1, період LFSR: 2**16-1
poly_16 = (16, 12, 3, 1)
seed = 0xACE1
filepath_img = Path("test_images/test_img_5.png")
filepath_res = filepath_img.with_stem(f"{filepath_img.stem}_resampled")
filepath_enc = filepath_img.with_stem(f"{filepath_img.stem}_encrypted")
filepath_dec = filepath_img.with_stem(f"{filepath_img.stem}_decrypted")

#####
rows, cols = 12, 16
cycles = rows * cols
sub_table = gen_substitution_table(seed=seed, cycles=cycles, poly=poly_16)

####
raw_arr = open_image(filepath_img)
img_arr = prepare_image(raw_arr, rows=rows, cols=cols)
save_image(img_arr, filepath_res)

###
blocks = split_image(img_arr, rows=rows, cols=cols)
blocks_enc = encrypt_blocks(blocks, table=sub_table)
image_enc = merge_image(blocks_enc, rows=rows, cols=cols)
save_image(image_enc, filepath_enc)

##
enc_arr_from_disk = open_image(filepath_enc)
blocks_from_enc = split_image(enc_arr_from_disk, rows=rows, cols=cols)
blocks_dec = decrypt_blocks(blocks_from_enc, table=sub_table)
image_dec = merge_image(blocks_dec, rows=rows, cols=cols)
save_image(image_dec, filepath_dec)

#
assert np.array_equal(img_arr, image_dec), "Помилка: розшифроване зображення не збігається з оригіналом"
print("All ok: зображення розшифровано без втрат")