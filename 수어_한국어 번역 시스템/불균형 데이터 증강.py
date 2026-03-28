# 불균형 데이터 증강
# 1. 시간 늘리기
# 2. 가우시안 노이즈 추가
# 3. 아주 약간의 이동, 회전

import numpy as np
import os
import random
import math
import pandas as pd

# 경로
train_dir = r"D:\Sign_Language_v2\Split_data\train"
classDist = r"D:\Sign_Language_v2\class_distribution_ver2.csv"
save_dir = r"D:\Sign_Language_v2\Split_data\train"
os.makedirs(save_dir, exist_ok=True)

users_list = [1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 14]

def time_stretch(frame, rate=None):
    '''
    프레임 단위로 시간 늘리기 (단순 복제 / 삭제 기반)
    rate > 1 -> 느리게(프레임 수 증가)
    rate < 1 -> 빠르게(프레임 수 감소)
    '''
    if rate is None:
        rate = np.random.uniform(0.9, 1.1)

    T = len(frame) # 원래 프레임 수
    target_len = int(T * rate) # 목표 프레임 수

    if rate > 1: # 느리게
        idxs = np.linspace(0, T - 1, target_len).astype(int)
        #print(idxs)
        frame_stretch = frame[idxs]
    else: # 빠르게
        idxs = sorted(random.sample(range(T), target_len))
        frame = np.array(frame)
        frame_stretch = frame[idxs]

    #print(frame_stretch)
    return frame_stretch

def add_noise(file_list, path, sigma=0.005):
    # 가우시안 노이즈 추가
    data_noised = []
    arr = []
    name = []

    for npy_path in file_list:
        #print(npy_path)
        # ① npy 파일 불러오기
        filePath = os.path.join(path, npy_path)
        data = np.load(filePath)
        #print(data)

        # ② 좌표가 1차원(flattened) 형태라면 3개 단위로 나누기
        if data.ndim == 1:
            data = data.reshape(-1, 3)

        # ③ 가우시안 노이즈 추가
        noise = np.random.normal(0, sigma, data.shape)
        data_noised = data + noise # 1, 124, 3
        arr.append(data_noised)
        name.append(npy_path)
    return arr, name
    
# def rotate(frame, max_angle=5):
#     frame = frame.copy().reshape(-1, 3)
#     theta = math.radians(np.random.uniform(-max_angle, max_angle))
#     rot = np.array([[math.cos(theta), -math.sin(theta)],
#                     [math.sin(theta), math.cos(theta)]])
#     frame[:, :2] = frame[:, :2] @ rot.T
#     return frame.reshape(-1)

def augment_data(frames, path):
    stretched = time_stretch(frames)
    #print(stretched)
    #arr 형태의 NIA 파일
    noised, filename = add_noise(stretched, path)
    #print(noised)
    #print(noised.shape)
    #return noised
    # for i in range(len(filename)):
    #     print(f"{noised[i]}, {filename[i]}")
    # print(len(filename))
    # print(len(stretched))
    return noised, filename

choiced_user = []

if __name__ == "__main__":
    df = pd.read_csv(classDist)
    classdistinfo = dict(zip(df["file_number"], df["count"]))
    for i, word in enumerate(classdistinfo):
        #print(f"{i:04d} {word}:{classdistinfo.get(word)}")
        #1004 Word0642:8
        count = classdistinfo.get(word)
        if count < 11:
            loop = 11 - count
            for _ in range(loop):
                while(True):
                    user = random.choice(users_list)
                    user = f"{user:02d}"
                    path = os.path.join(train_dir, user)
                    word_list = [f for f in os.listdir(path)]
                    if word not in word_list:
                        continue
                    else:
                        #print(f"{word}, {user}")
                        if user in choiced_user:
                            continue
                        choiced_user.append(user)
                        frames = [f for f in os.listdir(os.path.join(path, word))]
                        frames = np.array(frames)
                        final_frames, filenames = augment_data(frames, os.path.join(path, word))
                        for i in range(len(filenames)):
                            new_name = filenames[i].replace("REAL", "AUG")
                            save_path = os.path.join(path, word, new_name)
                            flattened = final_frames[i].reshape(-1)
                            np.save(save_path, final_frames[i])
                        print(f"{user}")
                        break
        choiced_user.clear()
        print(f"{word} 불균형 증강 완료")
    print(f"모든 증강 완료")