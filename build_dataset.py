import pandas as pd
from features import extract_features

df = pd.read_csv("urls.csv")  # columns: url,label

X = df["url"].apply(extract_features)
X = pd.DataFrame(list(X))
y = df["label"]

final = pd.concat([X, y], axis=1)
final.to_csv("features.csv", index=False)
print("Dataset ready:", final.shape)
