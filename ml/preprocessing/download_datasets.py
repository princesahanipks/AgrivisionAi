"""
Dataset acquisition script for AgriVision AI.
Downloads:
1. Crop Recommendation dataset (Crop_recommendation.csv) from public GitHub mirrors.
2. PlantVillage Dataset from Hugging Face, saving color images into
   ml/datasets/PlantVillage-Dataset/raw/color/<class_name>/.
3. PlantDoc Dataset (pratikkayal/PlantDoc-Dataset) via GitHub zip for real-world field evaluation.
"""

import shutil
import subprocess
from pathlib import Path
import urllib.request
import zipfile

BASE_DIR = Path(__file__).resolve().parents[1]
DATASETS_DIR = BASE_DIR / "datasets"
DATASETS_DIR.mkdir(parents=True, exist_ok=True)

CROP_URLS = [
    "https://raw.githubusercontent.com/gabbygab1233/Crop-Recommender/main/Crop_recommendation.csv",
    "https://raw.githubusercontent.com/Gladiator07/Harvestify/master/Data-processed/crop_recommendation.csv",
]

PLANTDOC_ZIP_URL = "https://github.com/pratikkayal/PlantDoc-Dataset/archive/refs/heads/master.zip"
PLANTVILLAGE_ZIP_URL = "https://huggingface.co/datasets/mohanty/PlantVillage/resolve/main/data.zip"


def download_crop_dataset() -> Path:
    target = DATASETS_DIR / "Crop_recommendation.csv"
    if target.exists() and target.stat().st_size > 10_000:
        print(f"[OK] Crop dataset already exists at {target} ({target.stat().st_size} bytes)", flush=True)
        return target

    for url in CROP_URLS:
        try:
            print(f"[INFO] Downloading crop dataset from {url} ...", flush=True)
            urllib.request.urlretrieve(url, target)
            if target.exists() and target.stat().st_size > 10_000:
                print(f"[OK] Downloaded crop dataset to {target}", flush=True)
                return target
        except Exception as exc:
            print(f"[WARN] Failed from {url}: {exc}", flush=True)

    raise RuntimeError("Could not download Crop_recommendation.csv from any mirror.")


def download_plantvillage_hf() -> Path:
    color_dir = DATASETS_DIR / "PlantVillage-Dataset" / "raw" / "color"
    if color_dir.exists() and len(list(color_dir.iterdir())) >= 38:
        total_imgs = sum(
            sum(1 for path in d.iterdir() if path.suffix.lower() in {".jpg", ".jpeg", ".png"})
            for d in color_dir.iterdir()
            if d.is_dir()
        )
        if total_imgs > 50_000:
            print(f"[OK] PlantVillage raw/color already exists ({total_imgs} images)", flush=True)
            return color_dir

    archive_path = DATASETS_DIR / "PlantVillage-Dataset.zip"
    if not archive_path.exists() or archive_path.stat().st_size < 2_000_000_000:
        print(f"[INFO] Downloading PlantVillage archive from {PLANTVILLAGE_ZIP_URL} ...", flush=True)
        subprocess.run(
            ["curl.exe", "-L", "--retry", "5", "--retry-delay", "3", "-o", str(archive_path), PLANTVILLAGE_ZIP_URL],
            check=True,
        )

    color_dir.mkdir(parents=True, exist_ok=True)
    print("[INFO] Extracting PlantVillage color images ...", flush=True)
    count = 0
    with zipfile.ZipFile(archive_path, "r") as zf:
        for member in zf.infolist():
            if member.is_dir():
                continue
            parts = member.filename.replace("\\", "/").split("/")
            try:
                color_index = next(i for i in range(len(parts) - 1) if parts[i : i + 2] == ["raw", "color"])
            except StopIteration:
                continue
            relative_parts = parts[color_index + 2 :]
            if not relative_parts or ".." in relative_parts:
                continue
            if Path(relative_parts[-1]).suffix.lower() not in {".jpg", ".jpeg", ".png"}:
                continue

            out_file = color_dir.joinpath(*relative_parts)
            if not out_file.exists():
                out_file.parent.mkdir(parents=True, exist_ok=True)
                with zf.open(member) as src, open(out_file, "wb") as dst:
                    shutil.copyfileobj(src, dst)
            count += 1
            if count % 5000 == 0:
                print(f"  Extracted {count} images...", flush=True)

    if count <= 50_000:
        raise RuntimeError(f"Expected over 50,000 PlantVillage color images, found {count}.")

    archive_path.unlink(missing_ok=True)
    print(f"[OK] Extracted {count} PlantVillage color images to {color_dir}", flush=True)
    return color_dir


def download_plantdoc() -> Path:
    pd_root = DATASETS_DIR / "PlantDoc-Dataset"
    if pd_root.exists() and (pd_root / "test").exists():
        print(f"[OK] PlantDoc already exists at {pd_root}", flush=True)
        return pd_root

    zip_path = DATASETS_DIR / "PlantDoc-Dataset.zip"
    if not zip_path.exists() or zip_path.stat().st_size < 10_000_000:
        print(f"[INFO] Downloading PlantDoc from {PLANTDOC_ZIP_URL} ...", flush=True)
        subprocess.run(
            ["curl.exe", "-L", "--retry", "5", "--retry-delay", "3", "-o", str(zip_path), PLANTDOC_ZIP_URL],
            check=True,
        )

    print("[INFO] Extracting PlantDoc dataset ...", flush=True)
    with zipfile.ZipFile(zip_path, "r") as zf:
        for member in zf.namelist():
            if member.endswith("/"):
                continue
            rel = member.split("PlantDoc-Dataset-master/", 1)[-1]
            out_path = pd_root / rel
            out_path.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(member) as src, open(out_path, "wb") as dst:
                shutil.copyfileobj(src, dst)

    zip_path.unlink(missing_ok=True)
    print(f"[OK] Extracted PlantDoc to {pd_root}", flush=True)
    return pd_root


def main() -> None:
    print("=== AgriVision AI Dataset Acquisition ===", flush=True)
    download_crop_dataset()
    download_plantvillage_hf()
    download_plantdoc()
    print("=== Dataset acquisition complete ===", flush=True)


if __name__ == "__main__":
    main()
