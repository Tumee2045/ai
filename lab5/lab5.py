# Lab 5: Object detection on an IMAGE using YOLO (Ultralytics)
# - Detect objects, print boxes, count selected class
# - Saves: annotated image + detections CSV
# :contentReference[oaicite:1]{index=1}

from ultralytics import YOLO
import csv
import os

# ---------------- CONFIG ----------------
IMAGE_PATH = "newyork.jpg"          # your image file
MODEL_WEIGHTS = "yolov8n.pt"        # small + fast
COUNT_CLASS = "person"              # change to "car" if you want
OUT_ANNOTATED = "lab5_annotated.jpg"
OUT_CSV = "lab5_detections.csv"
CONF_THRES = 0.25
# ---------------------------------------

def main():
    if not os.path.exists(IMAGE_PATH):
        raise FileNotFoundError(f"Image not found: {IMAGE_PATH}")

    model = YOLO(MODEL_WEIGHTS)

    results = model.predict(source=IMAGE_PATH, conf=CONF_THRES, save=False)
    result = results[0]

    # Save annotated image
    annotated = result.plot()  # numpy array (BGR)
    # Ultralytics returns BGR; cv2 is optional; use PIL instead to avoid extra deps
    from PIL import Image
    Image.fromarray(annotated[..., ::-1]).save(OUT_ANNOTATED)  # convert BGR->RGB

    # Extract detections
    rows = []
    count = 0

    for box in result.boxes:
        cls_id = int(box.cls[0].item())
        class_name = result.names[cls_id]
        conf = float(box.conf[0].item())

        x1, y1, x2, y2 = box.xyxy[0].tolist()
        cords = [round(x1), round(y1), round(x2), round(y2)]

        if class_name == COUNT_CLASS:
            count += 1

        rows.append({
            "class": class_name,
            "confidence": round(conf, 3),
            "x1": cords[0], "y1": cords[1], "x2": cords[2], "y2": cords[3],
        })

    # Save CSV
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["class", "confidence", "x1", "y1", "x2", "y2"])
        writer.writeheader()
        writer.writerows(rows)

    print(f"Total detections: {len(rows)}")
    print(f"Count '{COUNT_CLASS}': {count}")
    print(f"Saved: {OUT_ANNOTATED}")
    print(f"Saved: {OUT_CSV}")

if __name__ == "__main__":
    main()
