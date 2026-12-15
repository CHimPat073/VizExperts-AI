# Problem Statement 2: Architecture for Part Location & Size Verification

```mermaid
flowchart LR
    A["1. Inputs: Real Image, CAD Mask, JSON"] --> B["2. Alignment / Pose Estimation"]
    B --> C["3. Part Detection and Segmentation"]
    C --> D["4. CAD vs. Real Comparison"]
    D --> E["5. Pixel-to-mm Calibration"]
    E --> F["6. Tolerance Check"]
    F --> G["7. Output Overlay and Report"]
```

## 1. Input
- **Real image**: A photo of the physical assembly being inspected.
- **CAD reference**: The CAD image, the CAD-derived part mask (unique pixel value per part), and the JSON mapping part names to mask values.
- **Camera info (optional)**: Camera intrinsic parameters if available for 3D pose and depth scaling.

## 2. Alignment / Pose Estimation
- Match the CAD view to the real photo so both are in the same coordinate frame.
- Use keypoint feature matching + homography for near-planar views, or PnP with a 3D CAD model if camera info is known and the camera angle varies.

## 3. Part Detection and Segmentation
- Locate and segment each physical part directly in the real image (for example using an object detector or segmentation model like SAM/YOLO) instead of assuming the part sits at its CAD pixels.
- Match each detected real part to its nearest expected CAD part.

## 4. Comparison
- Compare each detected part mask against its aligned CAD projection using four metrics:
  - **IoU**: Overlap between the real part mask and the CAD part mask.
  - **Centroid offset**: Pixel distance between the real part center and expected CAD center.
  - **Size ratio & orientation**: Width/height/area ratio and rotation angle difference between the real part and CAD part.

## 5. Calibration
- Use a known reference object in the scene (such as a calibration marker or a fixed-size main body part like the metal box) to find the `mm per pixel` scale.
- Multiply pixel centroid offsets and part dimensions by this scale to convert measurements into millimeters.

## 6. Tolerance Check
- Compare each part's millimeter position error, size error, and angle difference against allowed engineering limits (for example, position within ±2 mm and size within ±5%).
- Flag any part that falls outside the allowed tolerance.

## 7. Output
- Generate a color-coded visual overlay and a simple summary report using four labels: **correct** (right place and size), **misplaced** (present but shifted/rotated), **wrong size** (present at right spot but wrong dimensions), and **missing** (not detected).

---

## Limitations
- **Lighting & glare**: Strong reflections or shadows on metal parts can distort segmented edges and skew size or centroid measurements.
- **Occlusion**: Parts hidden behind walls or other components cannot be seen or measured from a single camera angle.
- **Camera angle / perspective**: Steep viewing angles foreshorten parts, making a single `mm per pixel` factor less accurate across slanted surfaces.

**Connection to Problem Statement 1**: This system extends the earlier pixel-difference presence checker by actively detecting where each part actually is in the real photo and measuring its millimeter position and size against the aligned CAD mask rather than only checking fixed CAD pixels.
