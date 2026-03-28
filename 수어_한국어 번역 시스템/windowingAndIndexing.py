import os
import numpy as np
from tqdm import tqdm
from joblib import Parallel, delayed
import pandas as pd

# 경로
base_dir = r"D:\Sign_Language_v2\weighted_data"
label_file = r"C:\Users\gimyu\OneDrive\바탕 화면\1005_words_list.xlsx"
save_dir = r"D:\Sign_Language_v2\DataSet"
os.makedirs(save_dir, exist_ok=True)

# 라벨 매핑
df = pd.read_excel(label_file)
file_to_index = dict(zip(df["file_number"].astype(str).str.zfill(4), df["index"]))

# ---------------------------
# 윈도우 나누기 함수
# ---------------------------
def make_windows(frames, window_size=30, stride=15, padding='edge'):
    windows = []
    n_frames = len(frames)
    remain = n_frames % stride

    if remain > 0:
        remain = stride - remain
        left = remain // 2
        right = remain - left

        if padding == "zero":
            pad_left = np.zeros((left, frames.shape[1]))
            pad_right = np.zeros((right, frames.shape[1]))
        elif padding == "edge":
            pad_left = np.tile(frames[0], (left, 1))
            pad_right = np.tile(frames[-1], (right, 1))
        else:
            raise ValueError("padding must be 'zero' or 'edge'")

        frames = np.vstack([pad_left, frames, pad_right])
        n_frames = len(frames)

    for start in range(0, n_frames - window_size + 1, stride):
        end = start + window_size
        windows.append(frames[start:end])

    return np.array(windows, dtype=np.float32)


# ---------------------------
# Word 폴더 하나 처리 함수
# ---------------------------
def process_word_folder(root, file_to_index):
    """WordXXXX 폴더 단위로 X, y 생성"""
    if not os.path.basename(root).startswith("Word"):
        return None, None

    word_num = root.split("Word")[-1].strip().zfill(4)
    index = file_to_index.get(word_num)
    if index is None:
        return None, None

    files = sorted([f for f in os.listdir(root) if f.endswith(".npy")])
    if not files:
        return None, None

    # npy 파일 로드
    frames = [np.load(os.path.join(root, f)) for f in files]
    frames = np.stack(frames)

    # 윈도우 분할
    X_part = make_windows(frames)
    y_part = np.full(len(X_part), index, dtype=np.int32)

    return X_part, y_part


# ---------------------------
# 메인 실행부
# ---------------------------
if __name__ == "__main__":
    n_jobs = -1  # 모든 CPU 사용

    for split in ["train", "val", "test"]:
        split_in = os.path.join(base_dir, split)
        X, y = [], []

        # Word 폴더 탐색
        word_dirs = []
        for root, dirs, _ in os.walk(split_in):
            for d in dirs:
                if d.startswith("Word"):
                    word_dirs.append(os.path.join(root, d))

        print(f"\n🔹 {split}: Word 폴더 {len(word_dirs)}개 발견")

        # 병렬 실행
        results = Parallel(n_jobs=n_jobs, backend="loky")(
            delayed(process_word_folder)(root, file_to_index)
            for root in tqdm(word_dirs, desc=f"{split} 처리중", ncols=100)
        )

        # 결과 합치기
        for X_part, y_part in results:
            if X_part is not None:
                X.extend(X_part)
                y.extend(y_part)

        X = np.array(X, dtype=np.float32)
        y = np.array(y, dtype=np.int32)

        np.save(os.path.join(save_dir, f"{split}_X.npy"), X)
        np.save(os.path.join(save_dir, f"{split}_y.npy"), y)

        print(f"✅ {split} 저장 완료 | X: {X.shape}, y: {y.shape}")