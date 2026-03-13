import cv2
import numpy as np
import os
import re

BASE_DIR = r"D:\CPV\PE"
FRAME_DIR = os.path.join(BASE_DIR, "frames")
KEY_DIR = os.path.join(BASE_DIR, "colored_keys")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

if not os.path.exists(OUTPUT_DIR): os.makedirs(OUTPUT_DIR)


class MotionPropagator:
    # ... (Giữ nguyên class MotionPropagator của bạn ở đây) ...
    def __init__(self):
        self.flow_params = dict(pyr_scale=0.5, levels=5, winsize=31,
                                iterations=5, poly_n=7, poly_sigma=1.5, flags=0)

    def apply_edge_preserving_color(self, gray_frame, u_channel, v_channel):
        u_refined = cv2.bilateralFilter(u_channel, d=7, sigmaColor=50, sigmaSpace=50)
        v_refined = cv2.bilateralFilter(v_channel, d=7, sigmaColor=50, sigmaSpace=50)
        return u_refined, v_refined

    def propagate(self, src_gray, target_gray, src_yuv):
        src_gray_dn = cv2.GaussianBlur(src_gray, (5, 5), 0)
        target_gray_dn = cv2.GaussianBlur(target_gray, (5, 5), 0)
        flow = cv2.calcOpticalFlowFarneback(src_gray_dn, target_gray_dn, None, **self.flow_params)
        h, w = target_gray.shape
        flow_map_x, flow_map_y = np.meshgrid(np.arange(w), np.arange(h))
        map_x = (flow_map_x + flow[..., 0]).astype(np.float32)
        map_y = (flow_map_y + flow[..., 1]).astype(np.float32)
        return cv2.remap(src_yuv, map_x, map_y, interpolation=cv2.INTER_LINEAR)

    def process_segment(self, start_idx, end_idx):
        print(f"--- Đang xử lý đoạn: {start_idx:04d} -> {end_idx:04d} ---")
        ref_path = os.path.join(FRAME_DIR, f"frame_{start_idx:04d}.png")
        ref_frame = cv2.imread(ref_path, 0)
        if ref_frame is None: return
        h, w = ref_frame.shape[:2]

        img_start = cv2.imread(os.path.join(KEY_DIR, f"key_{start_idx:04d}.png"))
        img_end = cv2.imread(os.path.join(KEY_DIR, f"key_{end_idx:04d}.png"))
        if img_start is None or img_end is None: return

        if img_start.shape[:2] != (h, w): img_start = cv2.resize(img_start, (w, h), interpolation=cv2.INTER_LANCZOS4)
        if img_end.shape[:2] != (h, w): img_end = cv2.resize(img_end, (w, h), interpolation=cv2.INTER_LANCZOS4)

        yuv_start = cv2.cvtColor(img_start, cv2.COLOR_BGR2YUV)
        yuv_end = cv2.cvtColor(img_end, cv2.COLOR_BGR2YUV)
        f_yuv = yuv_start.copy()

        for i in range(start_idx, end_idx + 1):
            curr_gray = cv2.imread(os.path.join(FRAME_DIR, f"frame_{i:04d}.png"), 0)
            if curr_gray is None: continue

            # Tránh chia cho 0 nếu segment chỉ có 1 frame
            weight_end = (i - start_idx) / (end_idx - start_idx) if end_idx != start_idx else 0
            weight_start = 1.0 - weight_end

            if i > start_idx:
                prev_gray = cv2.imread(os.path.join(FRAME_DIR, f"frame_{i - 1:04d}.png"), 0)
                f_yuv = self.propagate(prev_gray, curr_gray, f_yuv)

            target_key_gray = cv2.imread(os.path.join(FRAME_DIR, f"frame_{end_idx:04d}.png"), 0)
            b_yuv = self.propagate(target_key_gray, curr_gray, yuv_end)

            u_blended = cv2.addWeighted(f_yuv[:, :, 1], weight_start, b_yuv[:, :, 1], weight_end, 0)
            v_blended = cv2.addWeighted(f_yuv[:, :, 2], weight_start, b_yuv[:, :, 2], weight_end, 0)

            u_final, v_final = self.apply_edge_preserving_color(curr_gray, u_blended, v_blended)
            result = cv2.cvtColor(cv2.merge([curr_gray, u_final, v_final]), cv2.COLOR_YUV2BGR)
            cv2.imwrite(os.path.join(OUTPUT_DIR, f"color_{i:04d}.png"), result)


if __name__ == "__main__":
    # --- TỰ ĐỘNG LẤY TẤT CẢ CÁC SEGMENTS TỪ THƯ MỤC ---
    key_files = [f for f in os.listdir(KEY_DIR) if f.startswith('key_') and f.endswith('.png')]

    # Trích xuất số frame bằng Regex
    segments = []
    for f in key_files:
        match = re.search(r'key_(\d+)', f)
        if match:
            segments.append(int(match.group(1)))

    # Sắp xếp các số frame tăng dần
    segments.sort()

    if len(segments) < 2:
        print("Cần ít nhất 2 keyframes để thực hiện propagation!")
    else:
        print(f"Tìm thấy {len(segments)} keyframes: {segments}")
        p = MotionPropagator()

        # Chạy vòng lặp qua từng cặp segment
        for j in range(len(segments) - 1):
            p.process_segment(segments[j], segments[j + 1])

        print(f"\n--- HOÀN THÀNH ---")
        print(f"Kết quả lưu tại: {OUTPUT_DIR}")