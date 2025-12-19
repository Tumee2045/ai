import cv2
import numpy as np
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans

# -----------------------------
# 1. Load image
# -----------------------------
image = cv2.imread("input.jpg")  # <-- put your image here
image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

h, w, _ = image.shape

# -----------------------------
# 2. Color reduction using K-Means
# -----------------------------
# Flatten image (H*W, 3)
pixels = image.reshape((-1, 3))

# Number of colors (clusters)
K = 8

kmeans = KMeans(n_clusters=K, random_state=0)
labels = kmeans.fit_predict(pixels)

# Replace each pixel with its cluster center
reduced_pixels = kmeans.cluster_centers_[labels]
reduced_image = reduced_pixels.reshape((h, w, 3)).astype(np.uint8)

# -----------------------------
# 3. Contrast enhancement
# -----------------------------
# Simple contrast stretching
alpha = 1.4  # contrast control (>1 increases contrast)
beta = 10    # brightness control

enhanced_image = cv2.convertScaleAbs(reduced_image, alpha=alpha, beta=beta)

# -----------------------------
# 4. Display results
# -----------------------------
plt.figure(figsize=(12, 4))

plt.subplot(1, 3, 1)
plt.title("Original")
plt.imshow(image)
plt.axis("off")

plt.subplot(1, 3, 2)
plt.title("Color Reduced (K-Means)")
plt.imshow(reduced_image)
plt.axis("off")

plt.subplot(1, 3, 3)
plt.title("Enhanced Image")
plt.imshow(enhanced_image)
plt.axis("off")

plt.show()

cv2.imwrite(
    "output_color_reduced.jpg",
    cv2.cvtColor(reduced_image, cv2.COLOR_RGB2BGR)
)

cv2.imwrite(
    "output_enhanced.jpg",
    cv2.cvtColor(enhanced_image, cv2.COLOR_RGB2BGR)
)
