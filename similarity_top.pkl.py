import pickle
import numpy as np

with open("similarity.pkl", "rb") as f:
    sim = pickle.load(f)

top_k = 15
neighbors = {}
for idx in range(len(sim)):
    row = sim[idx]
    # Top indices excluding self (or slice [1:top_k+1] after sorting)
    top_idx = np.argsort(row)[::-1][1 : top_k + 1]
    neighbors[idx] = [(int(i), float(row[i])) for i in top_idx]

with open("similarity_top.pkl", "wb") as f:
    pickle.dump(neighbors, f, protocol=pickle.HIGHEST_PROTOCOL)