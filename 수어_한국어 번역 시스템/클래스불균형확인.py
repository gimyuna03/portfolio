import os
import collections
import pandas as pd
import re

# 경로
train_dir = r"D:\Sign_Language_v2\Split_data\train"
save_csv = r"D:\class_distribution_ver2.csv"

idx_counts = collections.Counter()

users = [f for f in os.listdir(train_dir)]
#print(userID)

for user in users:
    wordPath = os.path.join(train_dir, user)
    wordlist = [f for f in os.listdir(wordPath)]
    #print(wordlist)
    for word in wordlist:
        idx_counts[word] += 1

print("클래스별 샘플 개수 계산 완료")
print(f"총 단어 수 : {len(idx_counts)}")

max_cnt = max(idx_counts.values())
min_cnt = min(idx_counts.values())
ratio = max_cnt / min_cnt if min_cnt > 0 else float("inf")
print(f"\n불균형 비율 (최대/최소): {max_cnt} / {min_cnt} = {ratio:.2f}배")

df_out = pd.DataFrame(list(idx_counts.items()), columns=["file_number", "count"])
df_out = df_out.sort_values("count", ascending=False)
df_out.to_csv(save_csv, index=False, encoding='utf-8-sig')

print(f"클래스 분포 csv 저장 완료 : {save_csv}")