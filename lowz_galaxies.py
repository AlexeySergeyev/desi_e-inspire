# %%
import pandas as pd
import os
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
import time
import argparse
import sys
import logging

# Configure logger with both file and console handlers
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# Create formatter
formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")

# File handler
os.makedirs("logs", exist_ok=True)
file_handler = logging.FileHandler(
    f"logs/{time.strftime('%Y%m%d_%H%M%S')}_download.log", mode="a"
)
file_handler.setLevel(logging.INFO)
file_handler.setFormatter(formatter)

# Console handler
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(formatter)

# Add handlers to logger
logger.addHandler(file_handler)
logger.addHandler(console_handler)

# Avoid double logging
logger.propagate = False
# --


def get_image(idx, row, path="data/lowz_galaxies/"):
    target_id = row["TARGETID"]
    ra = row["TARGET_RA"]
    dec = row["TARGET_DEC"]
    pixel_scale = 0.131  # arcsec/pixel
    size = 128  # pixels (around 1 arcmin)
    filename = os.path.join(
        path, "fits", f"{((idx // 10_000 * 10_000)):06d}", f"{idx:06d}_{target_id}.fits"
    )
    os.makedirs(os.path.dirname(filename), exist_ok=True)

    if not os.path.exists(filename):
        url = f"https://www.legacysurvey.org/viewer/fits-cutout?ra={ra}&dec={dec}&pixscale={pixel_scale}&layer=ls-dr9&size={size}"
        res = requests.get(url)
        if res.status_code == 200:
            with open(filename, "wb") as f:
                f.write(res.content)
            logger.info(f"File {target_id} downloaded successfully.")
        else:
            logger.error(f"Failed to download file. Status code: {res.status_code}")
    else:
        logger.info(f"File {filename} already exists. Skipping download.")
    filename_psf = os.path.join(
        path,
        "psf",
        f"{((idx // 10_000 * 10_000)):06d}",
        f"{idx:06d}_{target_id}_psf.fits",
    )
    os.makedirs(os.path.dirname(filename_psf), exist_ok=True)
    if not os.path.exists(filename_psf):
        psf_url = f"https://www.legacysurvey.org/viewer/coadd-psf/?ra={ra}&dec={dec}&layer=ls-dr9"
        res = requests.get(psf_url)
        if res.status_code == 200:
            with open(filename_psf, "wb") as f:
                f.write(res.content)
            logger.info(f"PSF file {target_id} downloaded successfully.")
        else:
            logger.error(f"Failed to download PSF file. Status code: {res.status_code}")
    else:
        logger.info(f"PSF file {filename_psf} already exists. Skipping download.")


# %%
if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Download galaxy images and PSF files from Legacy Survey",
        epilog="Example: python lowz_galaxies.py --start 0 --n 5000",
    )
    parser.add_argument(
        "--start", type=int, required=True, help="Starting index in the dataset"
    )
    parser.add_argument(
        "--n",
        type=int,
        required=True,
        help="Number of images to download",
    )

    # Show help if no arguments provided
    if len(sys.argv) == 1:
        parser.print_help()
        sys.exit(0)

    args = parser.parse_args()

    start = args.start
    number_of_images = args.n

    logger.info("Loading data...")
    df_clean = pd.read_parquet("data/dr1_lowZ_reduced.parquet")

    # Limit to first 10 rows for testing (remove this line to process all)
    end = start + number_of_images
    df_subset = df_clean.iloc[start:end]

    # Use ThreadPoolExecutor for parallel downloads
    max_workers = 2  # Adjust based on your system and network capacity

    logger.info(f"Starting multithreaded download with {max_workers} workers...")
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        # Submit all tasks
        futures = [
            executor.submit(get_image, int(idx), row)  # type: ignore
            for idx, row in df_subset.iterrows()
        ]

        # Process completed tasks with progress tracking
        completed = 0
        total = len(futures)
        for future in as_completed(futures):
            try:
                future.result()  # This will raise any exceptions that occurred
                completed += 1
                logger.info(
                    f"Progress: {time.strftime('%Y-%m-%d %H:%M:%S')} {completed+start} {completed + start} completed"
                )
            except Exception as e:
                logger.error(f"Error processing image: {e}")
                completed += 1

    logger.info(f"All downloads completed! Processed {completed} images.")
# %%
