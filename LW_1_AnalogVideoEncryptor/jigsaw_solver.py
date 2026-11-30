import sys
import numpy as np
from PIL import Image
from pathlib import Path


def open_image(filepath: str | Path) -> np.ndarray:
    try:
        with Image.open(filepath) as img:
            return np.array(img.convert("RGB"), dtype=np.float64)
    except FileNotFoundError:
        raise ValueError(f"Картинку {filepath} не знайдено")


def save_image(img_arr: np.ndarray, filepath: str | Path) -> None:
    img_out = Image.fromarray(img_arr.astype(np.uint8))
    img_out.save(filepath)


def split_image(img_arr: np.ndarray, rows: int, cols: int) -> list:
    h, w = img_arr.shape[:2]
    bh = h // rows
    bw = w // cols

    blocks = []
    for r in range(rows):
        for c in range(cols):
            block = img_arr[r * bh : (r + 1) * bh, c * bw : (c + 1) * bw]
            blocks.append(block)

    return blocks


def merge_image(blocks: list, rows: int, cols: int) -> np.ndarray:
    row_strips = []
    for r in range(rows):
        row_blocks = blocks[r * cols : (r + 1) * cols]
        row_strips.append(np.hstack(row_blocks))

    return np.vstack(row_strips)


def edge_disimilarity(edge_a: np.ndarray, pre_a: np.ndarray, edge_b: np.ndarray, pre_b: np.ndarray) -> float:
    pred_a = edge_a + (edge_a - pre_a)
    pred_b = edge_b + (edge_b - pre_b)
    return float(np.linalg.norm(pred_a - edge_b) + np.linalg.norm(pred_b - edge_a))


def compute_cost_matrices(blocks: list) -> tuple[np.ndarray, np.ndarray]:
    n = len(blocks)
    right_edges = [(b[:, -1], b[:, -2]) for b in blocks]
    left_edges = [(b[:, 0], b[:, 1]) for b in blocks]
    bottom_edges = [(b[-1], b[-2]) for b in blocks]
    top_edges = [(b[0], b[1]) for b in blocks]

    cost_lr = np.full((n, n), np.inf)
    cost_tb = np.full((n, n), np.inf)

    for i in range(n):
        for j in range(n):
            if i != j:
                cost_lr[i, j] = edge_disimilarity(*right_edges[i], *left_edges[j])
                cost_tb[i, j] = edge_disimilarity(*bottom_edges[i], *top_edges[j])

    return cost_lr, cost_tb


def normalize_matrix(matrix: np.ndarray) -> np.ndarray:
    second_row = np.sort(matrix, axis=1)[:, 1:2]
    second_col = np.sort(matrix, axis=0)[1:2, :]
    return matrix / (np.minimum(second_row, second_col) + 1e-6)


def build_greedy_grid(start_idx: int, rows: int, cols: int, norm_lr: np.ndarray, norm_tb: np.ndarray) -> np.ndarray:
    n = rows * cols
    placed = {(0, 0): start_idx}
    used = {start_idx}

    while len(used) < n:
        xs = [pos[0] for pos in placed]
        ys = [pos[1] for pos in placed]
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)

        slots = set()
        for (x, y) in placed:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                cand = (x + dx, y + dy)
                if cand in placed:
                    continue
                if max(max_x, cand[0]) - min(min_x, cand[0]) >= cols:
                    continue
                if max(max_y, cand[1]) - min(min_y, cand[1]) >= rows:
                    continue
                slots.add(cand)

        free_blocks = np.array([i for i in range(n) if i not in used])
        best_score = np.inf
        best_slot = None
        best_block = None

        for (x, y) in slots:
            scores = np.zeros(len(free_blocks))
            neighbors = 0

            if (x - 1, y) in placed:
                scores += norm_lr[placed[(x - 1, y)], free_blocks]
                neighbors += 1
            if (x + 1, y) in placed:
                scores += norm_lr[free_blocks, placed[(x + 1, y)]]
                neighbors += 1
            if (x, y - 1) in placed:
                scores += norm_tb[placed[(x, y - 1)], free_blocks]
                neighbors += 1
            if (x, y + 1) in placed:
                scores += norm_tb[free_blocks, placed[(x, y + 1)]]
                neighbors += 1

            scores = scores / neighbors - 0.05 * neighbors
            min_idx = int(np.argmin(scores))
            if scores[min_idx] < best_score:
                best_score = scores[min_idx]
                best_slot = (x, y)
                best_block = int(free_blocks[min_idx])

        placed[best_slot] = best_block
        used.add(best_block)

    xs = [pos[0] for pos in placed]
    ys = [pos[1] for pos in placed]
    min_x, min_y = min(xs), min(ys)

    grid = np.zeros((rows, cols), dtype=int)
    for (x, y), block_idx in placed.items():
        grid[y - min_y, x - min_x] = block_idx

    return grid


def calc_total_cost(grid: np.ndarray, cost_lr: np.ndarray, cost_tb: np.ndarray) -> float:
    lr_sum = cost_lr[grid[:, :-1], grid[:, 1:]].sum()
    tb_sum = cost_tb[grid[:-1], grid[1:]].sum()
    return float(lr_sum + tb_sum)


def refine_grid(grid: np.ndarray, cost_lr: np.ndarray, cost_tb: np.ndarray) -> tuple[np.ndarray, float]:
    res = grid.copy()
    rows, cols = res.shape
    cells = [(r, c) for r in range(rows) for c in range(cols)]
    curr_cost = calc_total_cost(res, cost_lr, cost_tb)

    improved = True
    while improved:
        improved = False
        for i, (r1, c1) in enumerate(cells):
            for (r2, c2) in cells[i + 1 :]:
                tmp = res[r1, c1]
                res[r1, c1] = res[r2, c2]
                res[r2, c2] = tmp

                new_cost = calc_total_cost(res, cost_lr, cost_tb)
                if new_cost < curr_cost - 1e-6:
                    curr_cost = new_cost
                    improved = True
                else:
                    tmp = res[r1, c1]
                    res[r1, c1] = res[r2, c2]
                    res[r2, c2] = tmp

    return res, curr_cost


filepath_src = Path(sys.argv[1])
filepath_dst = Path(sys.argv[2])
cols = int(sys.argv[3])
rows = int(sys.argv[4])

img_arr = open_image(filepath_src)
blocks = split_image(img_arr, rows=rows, cols=cols)

cost_lr, cost_tb = compute_cost_matrices(blocks)
norm_lr = normalize_matrix(cost_lr)
norm_tb = normalize_matrix(cost_tb)

best_grid = None
best_cost = np.inf

for start_idx in range(len(blocks)):
    grid = build_greedy_grid(start_idx, rows, cols, norm_lr, norm_tb)
    cost = calc_total_cost(grid, cost_lr, cost_tb)
    if cost < best_cost:
        best_grid = grid
        best_cost = cost

best_grid, final_cost = refine_grid(best_grid, cost_lr, cost_tb)

ordered_blocks = [blocks[idx] for idx in best_grid.flatten()]
img_recovered = merge_image(ordered_blocks, rows=rows, cols=cols)
save_image(img_recovered, filepath_dst)

print(f"total cost: {final_cost}")