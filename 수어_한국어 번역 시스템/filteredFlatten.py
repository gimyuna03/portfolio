import json
import numpy as np
import pandas as pd
import os

fps = 30

#json 원본 파일
Json_base = r"D:\수어_원본_데이터"

#flitering file
filterFile = r"C:\Users\gimyu\OneDrive\바탕 화면\valid_word_list.csv"

morpheme_dir = r"D:\수어_원본_데이터\morpheme\morpheme"

#저장 파일
save_dir = r"D:\Sign_Language_v2\Flatten_Data_Filtered"
os.makedirs(save_dir, exist_ok=True) # 폴더가 없으면 자동 생성

#pose idx
pose_idx = [0, 1, 2, 3, 4, 5, 6, 7, 15, 16, 17, 18]

# user_id와 file_number를 쌍으로 만듦
df = pd.read_csv(filterFile)
pairs = list(zip(df["user_id"], df["file_number"]))
#print(pairs[:10])

for num, (userId, fileNumber) in enumerate(pairs):
    user = f"{userId:02d}"
    userPath = os.path.join(Json_base, user)
    file = rf"NIA_SL_WORD{fileNumber:04d}_REAL{user}_F"
    filePath = os.path.join(userPath, file)

    #print(filePath)
    #"D:\수어_원본_데이터\01\NIA_SL_WORD0001_REAL01_F"

    files = sorted([f for f in os.listdir(filePath) if f.endswith('.json')])
    #print(files[:5])
    #['NIA_SL_WORD0001_REAL01_F_000000000000_keypoints.json', 'NIA_SL_WORD0001_REAL01_F_000000000001_keypoints.json', 'NIA_SL_WORD0001_REAL01_F_000000000002_keypoints.json', 'NIA_SL_WORD0001_REAL01_F_000000000003_keypoints.json', 'NIA_SL_WORD0001_REAL01_F_000000000004_keypoints.json']

    morphemeFile = rf"NIA_SL_WORD{fileNumber:04d}_REAL{user}_F_morpheme.json"
    morpheme_path = os.path.join(morpheme_dir, user, morphemeFile)

    if not os.path.exists(morpheme_path):
        continue

    try:
        with open(morpheme_path, 'r', encoding='utf-8') as f:
            mor = json.load(f)
        data = mor.get("data", [])
    except Exception:
        continue

    if not data or "start" not in data[0] or "end" not in data[0]:
        continue

    start, end = data[0]["start"], data[0]["end"]
    if end <= start:
        continue

    total_frames = len(files)
    if total_frames == 0:
        continue

    start_idx = int(start * fps)
    end_idx = int(end * fps)

    if start_idx >= total_frames:
        continue
    if end_idx >= total_frames:
        end_idx = total_frames - 1
    
    cut_files = files[start_idx:end_idx+1]
    if not cut_files:
        continue

    for file in cut_files:
        wordPath = os.path.join(filePath, file)
        with open(wordPath, 'r', encoding='utf-8') as f:
            data = json.load(f)

        pose = np.array(data["people"]["pose_keypoints_2d"]).reshape(-1, 3)
        pose = pose[pose_idx].flatten()

        lh = np.array(data["people"]["hand_left_keypoints_2d"])
        rh = np.array(data["people"]["hand_right_keypoints_2d"])
        face = np.array(data["people"]["face_keypoints_2d"])

        flattend = np.concatenate([pose, lh, rh, face])

        save_name = os.path.basename(wordPath).replace(".json", ".npy")
        wordNum = rf"Word{fileNumber:04d}"
        save_folder = os.path.join(save_dir, user, wordNum)
        os.makedirs(save_folder, exist_ok=True)

        save_path = os.path.join(save_folder, save_name)

        np.save(save_path, flattend)

        print(f"Saved: {save_path}")