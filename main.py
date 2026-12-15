import glob
import json
import os
import cv2
import numpy as np


def run_folder(folder, out_base):
    json_path = glob.glob(os.path.join(folder, "*.json"))[0]
    with open(json_path, "r") as f:
        data = json.load(f)
    parts = data[next(iter(data))]
    print(f"\n[{folder}] JSON keys: {list(data.keys())} | sample: {parts[0]}")

    mask_raw = cv2.imread(os.path.join(folder, "Mask_00_00.bmp"), cv2.IMREAD_UNCHANGED)
    mask = mask_raw[:, :, 2] if mask_raw.ndim == 3 else mask_raw
    print(f"[{folder}] Mask shape: {mask_raw.shape} | np.unique: {np.unique(mask)}")

    bg = cv2.imread(os.path.join(folder, "BG_00.png"))[:, :, :3].astype(np.float32)
    if mask.shape[:2] != bg.shape[:2]:
        mask = cv2.resize(mask, (bg.shape[1], bg.shape[0]), interpolation=cv2.INTER_NEAREST)

    test_files = sorted(glob.glob(os.path.join(folder, "*TestImage*.png")))
    has_ref_bg = len(test_files) > 0
    if not has_ref_bg:
        test_files = [os.path.join(folder, "BG_00.png")]  # BG_00 is the test photo

    k5, k9 = np.ones((5, 5), np.uint8), np.ones((9, 9), np.uint8)
    for tf in test_files:
        test = cv2.imread(tf)[:, :, :3].astype(np.float32)
        gray = cv2.cvtColor(test.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)
        mag = np.hypot(cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3))
        present_img, absent_img = test.astype(np.uint8).copy(), test.astype(np.uint8).copy()
        p_labels, a_labels = [], []
        print(f"\n=== {tf} ===")

        for p in parts:
            name, val = p["Name"], p["StencilValue"]
            raw = (mask == val).astype(np.uint8)
            m = cv2.erode(raw, k5) > 0
            if m.sum() < 200:
                continue

            if has_ref_bg:
                score = float(np.abs(test[m] - bg[m]).mean())
                is_present = score < 10.0
                metric = f"diff={score:.2f}"
            else:
                bnd = (cv2.dilate(raw, k9) > 0) & (cv2.erode(raw, k9) == 0)
                score = float(mag[bnd].mean())
                is_present = score > 17.0
                metric = f"bnd_grad={score:.2f}"

            print(f"{name} -> {'PRESENT' if is_present else 'ABSENT'} ({metric})")
            target, color, labels = (
                (present_img, (0, 210, 0), p_labels) if is_present else (absent_img, (0, 0, 235), a_labels)
            )
            alpha = 0.14 if m.sum() > 500000 else 0.38
            target[m] = (target[m] * (1 - alpha) + np.array(color) * alpha).astype(np.uint8)
            cnts, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            cv2.drawContours(target, cnts, -1, color, 4)

            ys, xs = np.where(m)
            dy = -135 if "washer" in name.lower() else (-55 if "M8_nuts" in name else (35 if "nut" in name.lower() or "bolt" in name.lower() else 0))
            short = name.replace("hex nut style 1 gradeab_iso-7_BRep_", "hex_nut_")
            labels.append((short, max(10, int(xs.mean()) - 110), int(ys.mean()) + dy))

        for img, labels in [(present_img, p_labels), (absent_img, a_labels)]:
            for txt, x, y in labels:
                cv2.putText(img, txt, (x, y), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 0), 6, cv2.LINE_AA)
                cv2.putText(img, txt, (x, y), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (255, 255, 255), 2, cv2.LINE_AA)

        out_dir = os.path.join(out_base, os.path.splitext(os.path.basename(tf))[0]) if has_ref_bg else out_base
        os.makedirs(out_dir, exist_ok=True)
        cv2.imwrite(os.path.join(out_dir, "present_parts.png"), present_img)
        cv2.imwrite(os.path.join(out_dir, "absent_parts.png"), absent_img)


run_folder(".", "outputs")
if os.path.isdir("TestCase2"):
    run_folder("TestCase2", os.path.join("outputs", "TestCase2"))
