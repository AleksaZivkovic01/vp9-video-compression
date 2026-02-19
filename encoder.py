"""
VP9 enkoder preko FFmpeg (libvpx-vp9).
Proverava dostupnost FFmpeg-a i pokreće kompresiju, vraća metrike.
"""
import os
import subprocess
import time


def is_ffmpeg_available() -> bool:
    """Proverava da li je FFmpeg dostupan u PATH-u."""
    try:
        subprocess.run(
            ["ffmpeg", "-version"],
            capture_output=True,
            check=True,
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def run_vp9_encode(
    input_path: str,
    output_path: str,
    crf: int = 32,
    speed: int = 4,
) -> dict:
    """
    Pokreće FFmpeg sa libvpx-vp9 i vraća metrike kompresije.
    """
    if not os.path.isfile(input_path):
        raise FileNotFoundError(f"Ulazni fajl nije pronadjen: {input_path}")

    input_size = os.path.getsize(input_path)
    if input_size == 0:
        raise ValueError("Ulazni fajl ima 0 bajtova.")

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    cmd = [
        "ffmpeg",
        "-y",
        "-i", input_path,
        "-c:v", "libvpx-vp9",
        "-crf", str(crf),
        "-b:v", "0",
        "-row-mt", "1",
        "-cpu-used", str(speed),
        "-an",
        output_path,
    ]

    start_time = time.perf_counter()
    process = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
    )
    end_time = time.perf_counter()

    if process.returncode != 0:
        error_msg = process.stderr[-1000:] if process.stderr else "Nepoznata greska pri ffmpeg kompresiji."
        raise RuntimeError(error_msg)

    if not os.path.isfile(output_path):
        raise FileNotFoundError("Izlazni fajl nije pronadjen nakon kompresije.")

    output_size = os.path.getsize(output_path)

    compression_time = end_time - start_time
    input_mb = input_size / (1024 * 1024)
    output_mb = output_size / (1024 * 1024)

    percent_after = (output_size / input_size) * 100.0
    percent_saving = 100.0 - percent_after

    return {
        "input_mb": input_mb,
        "output_mb": output_mb,
        "compression_time": compression_time,
        "percent_after": percent_after,
        "percent_saving": percent_saving,
    }
