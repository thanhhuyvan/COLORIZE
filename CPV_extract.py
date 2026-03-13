import subprocess
import os

# --- CONFIG ---
FFMPEG_PATH = r"D:\CPV\PE\bin\ffmpeg.exe"
INPUT_VIDEO = r"D:\CPV\PE\org.mp4" # Đường dẫn video đầu vào
EXTRACT_DIR = r"D:\CPV\PE\frames"             # Thư mục lưu ảnh

def extract_frames():
    # Tạo thư mục nếu chưa tồn tại
    if not os.path.exists(EXTRACT_DIR):
        os.makedirs(EXTRACT_DIR)
        print(f"Created directory: {EXTRACT_DIR}")

    # -i: File đầu vào
    # -q:v 2: Chất lượng ảnh (1-31, thấp hơn là tốt hơn. 2 là rất cao)
    # %04d.png: Tên file theo thứ tự 0001.png, 0002.png...
    cmd = [
        FFMPEG_PATH,
        '-i', INPUT_VIDEO,
        '-q:v', '2',
        os.path.join(EXTRACT_DIR, 'frame_%04d.png')
    ]

    try:
        print("Đang bắt đầu trích xuất frame... Vui lòng đợi.")
        subprocess.run(cmd, check=True)
        print(f"Thành công! Toàn bộ frame đã được lưu tại: {EXTRACT_DIR}")
    except Exception as e:
        print(f"Lỗi khi trích xuất frame: {e}")

if __name__ == "__main__":
    extract_frames()