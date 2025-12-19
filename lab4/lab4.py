# Lab 4: K-Means clustering WITHOUT using sklearn (no KMeans library)
# Saves result plot + outputs.
# :contentReference[oaicite:0]{index=0}

import numpy as np
import matplotlib.pyplot as plt

# ----------------------------
# 1) Data (no sklearn): make 2 clusters in 2D
# ----------------------------
def make_two_clusters(n=1000, seed=4):
    rng = np.random.default_rng(seed)
    n1 = n // 2
    n2 = n - n1

    c1 = np.array([-2.0, -2.0])
    c2 = np.array([ 2.5,  2.0])

    x1 = rng.normal(loc=c1, scale=1.0, size=(n1, 2))
    x2 = rng.normal(loc=c2, scale=1.0, size=(n2, 2))
    X = np.vstack([x1, x2])
    return X

# ----------------------------
# 2) K-Means (from scratch)
# ----------------------------
def init_centroids(X, k, seed=4):
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(X), size=k, replace=False)
    return X[idx].copy()

def assign_clusters(X, centroids):
    # distances: (n, k)
    d = np.sqrt(((X[:, None, :] - centroids[None, :, :]) ** 2).sum(axis=2))
    return np.argmin(d, axis=1)

def update_centroids(X, labels, k, old_centroids):
    centroids = old_centroids.copy()
    for i in range(k):
        pts = X[labels == i]
        if len(pts) > 0:
            centroids[i] = pts.mean(axis=0)
    return centroids

def kmeans(X, k=2, max_iter=100, tol=1e-4, seed=4):
    centroids = init_centroids(X, k, seed=seed)
    for _ in range(max_iter):
        labels = assign_clusters(X, centroids)
        new_centroids = update_centroids(X, labels, k, centroids)

        shift = np.sqrt(((new_centroids - centroids) ** 2).sum(axis=1)).max()
        centroids = new_centroids
        if shift < tol:
            break
    return labels, centroids

# ----------------------------
# 3) Run + Save results
# ----------------------------
X = make_two_clusters(n=1000, seed=4)
labels, centroids = kmeans(X, k=2, max_iter=100, tol=1e-4, seed=4)

# Save assignments + centroids
np.savetxt("lab4_labels.csv", labels, fmt="%d", delimiter=",")
np.savetxt("lab4_centroids.csv", centroids, fmt="%.6f", delimiter=",")

# Plot and save figure
plt.figure(figsize=(7, 5))
for c in np.unique(labels):
    pts = X[labels == c]
    plt.scatter(pts[:, 0], pts[:, 1], s=12)

plt.scatter(centroids[:, 0], centroids[:, 1], s=200, marker="X")
plt.title("K-Means (from scratch) - 2 clusters")
plt.xlabel("x")
plt.ylabel("y")
plt.tight_layout()
plt.savefig("lab4_kmeans_result.png", dpi=200)
plt.show()

print("Saved:")
print(" - lab4_kmeans_result.png")
print(" - lab4_labels.csv")
print(" - lab4_centroids.csv")
