# Lab 7: Handwritten OCR + Accuracy Evaluation
# - Uses Tesseract OCR
# - Tries preprocessing methods and keeps the best result
# - Reads images/texts from the SAME folder as this script (fixes empty CSV issue)
# - Saves OCR outputs + CSV report

import cv2
import pytesseract
import pandas as pd
import difflib
from pathlib import Path
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# ---------------- CONFIG ----------------
IMAGE_EXT = ".jpg"
LANG = "eng"
OUT_DIR_NAME = "lab7_output"
# --------------------------------------


def accuracy(pred: str, true: str) -> float:
    return difflib.SequenceMatcher(None, pred.strip(), true.strip()).ratio() * 100


def preprocess(img, mode: str):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    if mode == "none":
        return gray

    if mode == "threshold":
        _, th = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY_INV)
        return th

    if mode == "blur":
        blur = cv2.GaussianBlur(gray, (5, 5), 0)
        _, th = cv2.threshold(blur, 150, 255, cv2.THRESH_BINARY)
        return th

    if mode == "morph":
        _, th = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
        return cv2.morphologyEx(th, cv2.MORPH_CLOSE, kernel)

    return gray


def ocr_image(img):
    return pytesseract.image_to_string(img, lang=LANG)


def main():
    base_dir = Path(__file__).parent
    out_dir = base_dir / OUT_DIR_NAME
    out_dir.mkdir(exist_ok=True)

    rows = []
    processed = 0

    for img_path in base_dir.glob(f"*{IMAGE_EXT}"):
        txt_path = img_path.with_suffix(".txt")
        if not txt_path.exists():
            continue

        img = cv2.imread(str(img_path))
        if img is None:
            print(f"Could not read image: {img_path.name}")
            continue

        true_text = txt_path.read_text(encoding="utf-8", errors="ignore")

        best_acc = -1.0
        best_text = ""
        best_method = "none"

        for method in ["none", "threshold", "blur", "morph"]:
            proc = preprocess(img, method)
            text = ocr_image(proc)
            acc = accuracy(text, true_text)

            if acc > best_acc:
                best_acc = acc
                best_text = text
                best_method = method

            # Stop early if requirement satisfied
            if acc >= 91:
                break

        # Save OCR output text
        (out_dir / f"{img_path.stem}_ocr.txt").write_text(best_text, encoding="utf-8")

        rows.append({
            "image": img_path.name,
            "method": best_method,
            "accuracy_%": round(best_acc, 2),
        })

        processed += 1
        print(f"{img_path.name} -> {best_acc:.2f}% ({best_method})")

    # Save report
    df = pd.DataFrame(rows, columns=["image", "method", "accuracy_%"])
    df.to_csv(out_dir / "lab7_report.csv", index=False)

    print("\nProcessed:", processed)
    print("Saved:")
    print(f" - {out_dir}/<image>_ocr.txt")
    print(f" - {out_dir}/lab7_report.csv")


if __name__ == "__main__":
    main()
