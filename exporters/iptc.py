import subprocess
import shutil

def write_iptc(image_path: str, caption: str, keywords: list[str]):
    if not shutil.which("exiftool"):
        print("  WARNING: exiftool not found in PATH. Skipping IPTC write.")
        print("  Install from https://exiftool.org (Windows) or via apt/dnf (Linux)")
        return
    
    kw_args = []
    for kw in keywords:
        kw_args += [f"-IPTC:Keywords={kw}"]

    cmd = [
        "exiftool",
        "-overwrite_original",
        f"-IPTC:Caption-Abstract={caption}",
        f"-IPTC:ObjectName={caption[:64]}",  # title, max 64 chars
        *kw_args,
        image_path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"  ExifTool error: {result.stderr}")
    else:
        print(f"  IPTC written to {image_path}")
