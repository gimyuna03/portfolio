import os
import numpy as np
from tqdm import tqdm
from joblib import load, Parallel, delayed
import joblib

base_dir = r"D:\Sign_Language_v2\Split_data"
save_dir = r"D:\Sign_Language_v2\normalized_data"
os.makedirs(save_dir, exist_ok=True)

# keypoints 크기
POSE = 12 * 3
LH   = 21 * 3
RH   = 21 * 3
FACE = 70 * 3
DIM  = POSE + LH + RH + FACE  # 372

def load_npy(path):
    return np.load(path)

def save_npy(path, arr):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    np.save(path, arr)

def centering(arr):
    pose = arr[0:POSE].reshape(-1, 3)
    lh   = arr[POSE:POSE+LH].reshape(-1, 3)
    rh   = arr[POSE+LH:POSE+LH+RH].reshape(-1, 3)
    face = arr[POSE+LH+RH:].reshape(-1, 3)

    # 기준점: 어깨 중앙
    r_shoulder = pose[2, :2]
    l_shoulder = pose[5, :2]
    center = (r_shoulder + l_shoulder) / 2

    # 센터링
    pose[:, :2] -= center
    lh[:, :2]   -= center
    rh[:, :2]   -= center
    face[:, :2] -= center

    return np.concatenate([pose.flatten(), lh.flatten(), rh.flatten(), face.flatten()])

def compute_mean_std(arr):
    mean = np.mean(arr, axis=0)
    std = np.std(arr, axis=0) + 1e-8

    # 저장
    joblib.dump({"mean": mean, "std": std}, os.path.join(save_dir, "norm_stats.pkl"))
    print("✅ Train mean/std 저장 완료")

def process_file(fpath, split_in, split_out, mean, std):
    """파일 단위 정규화"""
    print(f"fpath {fpath}")
    arr = load_npy(fpath)
    arr = centering(arr)
    arr = (arr - mean) / std  # 표준화
    out_path = fpath.replace(split_in, split_out)
    save_npy(out_path, arr)

all_train = []
for root, _, files in os.walk(os.path.join(base_dir, "train")):
    for f in files:
        if f.endswith(".npy"):
            arr = load_npy(os.path.join(root, f))
            arr = centering(arr)
            all_train.append(arr)
    print(f"z-score를 위한 {root} centering 완료")

all_train = np.stack(all_train)
compute_mean_std(all_train)

stats = load(os.path.join(save_dir, "norm_stats.pkl"))
mean, std = stats["mean"], stats["std"]
print("✅ norm_stats.pkl 불러오기 완료")

n_jobs = -1  # 모든 CPU 코어 사용

for split in ["train", "val", "test"]:
    split_in = os.path.join(base_dir, split)
    split_out = os.path.join(save_dir, split)

    files = []
    for root, _, fs in os.walk(split_in):
        for f in fs:
            if f.endswith(".npy"):
                files.append(os.path.join(root, f))
    
    print(f"🔹 {split} 정규화중... ({len(files)} files)")

    Parallel(n_jobs=n_jobs)(
        delayed(process_file)(f, split_in, split_out, mean, std)
        for f in tqdm(files, desc=split, ncols=100)
    )

print("🎉 모든 Split 정규화 완료")
print("저장 위치:", save_dir)