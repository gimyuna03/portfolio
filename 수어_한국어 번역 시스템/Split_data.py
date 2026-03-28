import os
import shutil

base_dir = r"D:\Sign_Language_v2\Flatten_Data_Filtered"
save_dir = r"D:\Sign_Language_v2\Split_data"
os.makedirs(save_dir, exist_ok=True)

split = {
    "train": [1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 14],
    "val":   [12, 13, 15, 16],
    "test":  [17, 18]
}

for split_name, users in split.items():
    print(f"🔹 Copying {split_name} set...")

    for user in users:
        user_folder = f"{user:02d}"  # 예: '01'
        src = os.path.join(base_dir, user_folder)
        dst = os.path.join(save_dir, split_name, user_folder)

        # 폴더가 존재하지 않으면 생략
        if not os.path.exists(src):
            print(f"⚠️ Skip: {src} (not found)")
            continue

        # ✅ copytree로 전체 폴더 복사
        # dirs_exist_ok=True → 이미 존재해도 덮어쓰기 허용 (Python 3.8 이상)
        shutil.copytree(src, dst, dirs_exist_ok=True)
        print(f"✅ Copied: {src} → {dst}")

print("🎯 All done! 모든 하위 폴더 및 파일 복사 완료.")
