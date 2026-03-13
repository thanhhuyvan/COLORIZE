import subprocess
import os

# --- CONFIG ---
FFMPEG_PATH = r"D:\CPV\PE\bin\ffmpeg.exe"
OUTPUT_DIR = r"D:\CPV\PE\output"
FINAL_VIDEO = r"D:\CPV\PE\colorized_result.mp4"
FPS = 24  # Match this to your original clip's frame rate

def combine_frames():
    if not os.path.exists(OUTPUT_DIR):
        print("Error: Output directory not found.")
        return

    # libx264: Industry standard high-quality codec
    # -crf 18: High quality (lower is better, 18 is visually lossless)
    # -pix_fmt yuv420p: Ensures compatibility with all video players
    cmd = [
        FFMPEG_PATH,
        '-framerate', str(FPS),
        '-i', os.path.join(OUTPUT_DIR, 'color_%04d.png'),
        '-c:v', 'libx264',
        '-crf', '18',
        '-pix_fmt', 'yuv420p',
        '-y',  # Overwrite if file exists
        FINAL_VIDEO
    ]

    try:
        print("Rendering video...")
        subprocess.run(cmd, check=True)
        print(f"Success! Video saved at: {FINAL_VIDEO}")
    except Exception as e:
        print(f"Failed to combine frames: {e}")

if __name__ == "__main__":
    combine_frames()