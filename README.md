<div align="center">

# 👁️ Oculus

### _Zero-Download, Privacy-First Content Isolator_

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.x-brightgreen.svg)](https://opencv.org/)
[![CLI: Typer](https://img.shields.io/badge/CLI-Typer-purple.svg)](https://typer.tiangolo.com/)

**Oculus** is a pure computer-vision engine running entirely _locally_ on your CPU. It scans your PC for explicit images and videos, mathematically isolating explicit geometry, and securely moves flagged files into a hidden, password-protectable Vault. No heavy neural network downloads, no cloud APIs, no telemetry.

<details>
<summary>🔍 Search Keywords (SEO)</summary>
NSFW Content Isolator, NSFW Scanner, Explicit Media Filter, Local NSFW AI, Offline Porn Blocker, Computer Vision NSFW Detect, OpenCV Skin Detection, Privacy-First Content Filter, Python NSFW Scanner, Scan Hard Drive for NSFW, Auto Quarantine NSFW Images Videos, Zero-Download NSFW Model.
</details>

</div>

<br />

---

## 🚀 Why This Exists?

Need to clean up a shared computer, audit a hard drive, or protect family devices? Most "NSFW Scanners" require uploading private files to a cloud server API, violating user privacy and costing money. Alternatively, they require downloading massive multi-gigabyte Neural Networks that crash legacy hardware.

**Oculus** solves this by abandoning traditional Machine Learning in favor of pure **Computer Vision Heuristics**. It calculates skin-tone pixel ratios and uses Haar Cascade Facial Detection to locate explicit motion media instantly, using zero external data.

<br />

## ✨ Core Features

- 🔒 **100% Offline & Instant:** Uses pure `OpenCV` mathematics instead of downloading gigabytes of AI models. It runs instantly on any machine.
- 🎞️ **Video Support:** It doesn't just scan images—it uses OpenCV to intelligently calculate FPS and mathematically extract keyframes from videos to catch explicit motion media without analyzing every frame.
- 🗄️ **Secure Isolation Engine:** Flagged files aren't just logged; they are physically moved to a safe `~/.oculus/vault` directory.
- 🛟 **SQLite Rollback Database:** Keeps a persistent record of every file's original location so false-positives can be restored automatically.
- 🛡️ **Interactive CLI:** Built with `Typer` and `Rich` for a gorgeous terminal UI complete with progress bars, summary tables, and an interactive UI.

<br />

---

## 🛠️ Installation

```bash
git clone https://github.com/sxmuel-py/oculus.git
cd oculus

# Setup virtual environment
python3 -m venv venv
source venv/bin/activate

# Install OpenCV and CLI dependencies
pip install typer rich pillow opencv-python numpy
```

<br />

---

## 💻 Usage & Commands

Oculus is designed with both an **Interactive UI** and strict **CLI arguments** for power-users.

### 1. The Welcome Menu & Guide

If you don't know where to start, simply run the script.

```bash
./run.sh
./run.sh guide
```

### 2. Interactive Scan (Dry Run)

Scan a folder interactively to see what _would_ be quarantined without actually moving any files. This will present a beautiful UI prompting you for the directory.

```bash
./run.sh scan
```

_(Power User Shortcut: `./run.sh scan /path/to/folder`)_

### 3. Execute a Live Quarantine

Scan a folder and physically **move** explicit media into the Vault.

```bash
./run.sh scan /path/to/folder --execute
```

### 4. Check the Vault Database

View the history of all files that have been quarantined, including their AI confidence scores, original locations, and their unique restore `ID`.

```bash
./run.sh history
```

### 5. Restore a False Positive

If a safe file was accidentally quarantined, you can instantly restore it back to its exact original location using the `ID` from the history command.

```bash
./run.sh restore <file_id>
```

<br />

---

## 🧠 Architecture Overview

This tool demonstrates an advanced understanding of Data Pipelines and pure Computer Vision:

1. **The Scanner Pipeline:** Recursively traverses file trees separating image and video extensions.
2. **The Heuristic Engine:** Converts images into the `YCrCb` color space to construct a binary mask of human skin tones. It computes the total skin area ratio against `Haar Cascade` facial detection bounding boxes. High skin presence with no face implies explicit geometric ratios.
3. **The Video Extractor:** Drops a video into `OpenCV`, calculates the FPS metadata, and extracts 1 frame every 3 seconds to optimize CV inference time without missing scenes.
4. **The SQLite Vault:** Wraps `shutil` operations inside SQLite transactions to guarantee atomic file movement mapping.

<br />

---

## 🤝 Support the Creator

<div align="center">
  
  ### ☕ Buy Me A Coffee (Crypto)
  If you love decentralization as much as I do:
  
  **BTC:** `16EshJ2J6kzpZafECRBmBUrfwm8D1ZWP6W`  
  **ETH / ERC-20:** `0x5f0a200b60a06f841c2165ffd59ec07ec4ac8fc9`  
  **SOL:** `8iHrRx8pcmXLCFAykm1KS3JTLroxUZ97DStjG3LjUUj8`

  <br />

### �🇸 Direct Support (USA)

**Bank:** `Wells Fargo`  
**Account Number:** `40630299512258349`  
**Routing Number:** `121000248`

  <br />

### �🇳🇬 Direct Support (Naira)

For my local supporters:

**Bank:** `OPAY`  
 **Account Number:** `9059785724`  
 **Account Name:** `SAMUEL OLATIDOYE`

</div>

<br />

### ✉️ Contact & Feedback

For inquiries, collaborations, or feedback, feel free to reach out:

**Email:** [ixsamuel19@gmail.com](mailto:ixsamuel19@gmail.com)
