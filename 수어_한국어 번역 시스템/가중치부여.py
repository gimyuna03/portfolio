import os
import numpy as np
from tqdm import tqdm
from joblib import load, Parallel, delayed
import joblib

base_dir = r"D:\Sign_Language_v2\normalized_data"
save_dir = r"D:\Sign_Language_v2\weighted_data"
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

def apply_weights(arr):
    pose = arr[0:POSE].reshape(-1, 3)
    lh   = arr[POSE:POSE+LH].reshape(-1, 3)
    rh   = arr[POSE+LH:POSE+LH+RH].reshape(-1, 3)
    face = arr[POSE+LH+RH:].reshape(-1, 3)
    
    # 0~1 사이 가중치
    w_pose = 0.8   # 몸 80%
    w_lh   = 1.0   # 왼손 100%
    w_rh   = 1.0   # 오른손 100%
    w_face = 0.5   # 얼굴 50%
    
    for part, w in [(pose, w_pose), (lh, w_lh), (rh, w_rh), (face, w_face)]:
        part[:, :2] *= w

    return np.concatenate([pose.flatten(), lh.flatten(), rh.flatten(), face.flatten()])

def process_file(path, split_in, split_out):
    arr = load_npy(path)
    arr = apply_weights(arr)
    out_path = path.replace(split_in, split_out)
    save_npy(out_path, arr)

n_jobs = -1

for split in ["train", "val", "test"]:
    split_in = os.path.join(base_dir, split)
    split_out = os.path.join(save_dir, split)

    files = []
    for root, _, fs in os.walk(split_in):
        #print(f"{root}")
        for f in fs:
            #print(f"{f}")
            if f.endswith(".npy"):
                files.append(os.path.join(root, f))

    print(f"🔹 {split} 데이터 {len(files)}개 처리 중...")

    Parallel(n_jobs=n_jobs)(
        delayed(process_file)(f, split_in, split_out)
        for f in tqdm(files, desc=split, ncols=100)
    )

print("🎉 모든 Split 가중치 적용 완료")
print("📁 저장 위치:", save_dir)