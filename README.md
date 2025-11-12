# DESI Low-z Galaxies Image Downloader

A Python tool for downloading galaxy images and PSF (Point Spread Function) files from the Legacy Survey for galaxies with DESI (Dark Energy Spectroscopic Instrument) spectra. This project is dedicated to studying low-redshift galaxies that have been observed by DESI.

## Overview

This tool automatically downloads imaging data from the Legacy Survey DR9 for galaxies in the DESI DR1 low-redshift catalog. For each galaxy, it retrieves:
- **FITS cutout images**: 128×128 pixel cutouts (approximately 1 arcminute) centered on the galaxy
- **PSF files**: Point Spread Function data for accurate photometric analysis

The downloads are organized by target ID and run in parallel for efficiency.

## Features

- **Parallel downloads**: Multi-threaded downloading using ThreadPoolExecutor
- **Smart caching**: Automatically skips already downloaded files
- **Organized storage**: Files organized in subdirectories by batches of 10,000
- **Comprehensive logging**: Both console output and timestamped log files
- **Progress tracking**: Real-time progress updates during batch downloads
- **Configurable batches**: Download any subset of the catalog

## Installation

This project requires Python 3.12 or higher.

### Installing uv

If you don't have `uv` installed, you can install it with:

```bash
# On macOS and Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# On Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Or using pip:
```bash
pip install uv
```

For more installation options, visit [uv documentation](https://docs.astral.sh/uv/).

### Installing Project Dependencies

Add dependencies using `uv`:

```bash
uv add pandas pyarrow requests
```

This will automatically sync the dependencies and create/update a virtual environment.

## Data Requirements

The script expects a cleaned DESI catalog file:
- `data/dr1_lowZ_clean.parquet` - Contains galaxy metadata including TARGETID, TARGET_RA, TARGET_DEC

## Usage

### Basic Usage

Download a batch of galaxy images by specifying the starting index and number of images:

```bash
# Using uv (recommended)
uv run lowz_galaxies.py --start 0 --n 5000

# Or using python directly
python lowz_galaxies.py --start 0 --n 5000
```

### Arguments

- `--start`: Starting index in the dataset (required)
- `--n`: Number of images to download (required)

### Examples

Download the first 1000 galaxies:
```bash
uv run lowz_galaxies.py --start 0 --n 1000
```

Download galaxies 10000-15000:
```bash
uv run lowz_galaxies.py --start 10000 --n 5000
```

## Output Structure

Downloaded files are organized as follows:

```
data/lowz_galaxies/
├── fits/
│   ├── 000000/
│   │   ├── 000000_<targetid>.fits
│   │   ├── 000001_<targetid>.fits
│   │   └── ...
│   ├── 010000/
│   │   └── ...
│   └── ...
└── psf/
    ├── 000000/
    │   ├── 000000_<targetid>_psf.fits
    │   ├── 000001_<targetid>_psf.fits
    │   └── ...
    └── ...
```

Files are grouped in directories of 10,000 entries each for better filesystem performance.

## Image Parameters

- **Pixel scale**: 0.131 arcsec/pixel
- **Image size**: 128×128 pixels (~17 arcsec × 17 arcsec)
- **Survey layer**: Legacy Survey DR9
- **Format**: FITS (Flexible Image Transport System)

## Logging

Logs are saved to `logs/` directory with timestamps:
- Format: `logs/YYYYMMDD_HHMMSS_download.log`
- Includes both INFO and ERROR level messages
- Real-time output also displayed in console

## Performance

- Default configuration uses 2 parallel workers
- Adjust `max_workers` in the script based on your network capacity and API rate limits
- Downloads skip existing files automatically for resume capability

## Data Sources

- **Imaging data**: [Legacy Survey DR9](https://www.legacysurvey.org/)
- **Spectroscopic data**: DESI DR1 low-redshift galaxy catalog

## Project Purpose

This project supports the study of low-redshift galaxies observed by DESI by:
1. Providing imaging data to complement DESI spectroscopy
2. Enabling morphological analysis of galaxies with known redshifts
3. Supporting multi-wavelength studies combining imaging and spectroscopy
4. Facilitating PSF-matched photometry with PSF files

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

## Citation

If you use this tool or the DESI data, please cite:
- DESI Collaboration papers
- Legacy Survey papers
- E-INSPIRE 

## Contact

Alexey Sergeyev <alexey.v.sergeyev@gmail.com>