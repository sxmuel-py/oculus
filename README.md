<div align="center">
  # 🛡️ NSFW Content Isolator
  
  **A privacy-first, offline Computer Vision tool that scans your PC for explicit images and videos and safely vaults them.**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

</div>

<br />

## 🚀 Why This Exists?

Need to clean up a shared computer, audit a hard drive, or protect family devices? Most "NSFW Scanners" require uploading files to a cloud server API, violating your privacy and costing money.

**NSFW Isolator** is a pure computer-vision engine running entirely _locally_ on your CPU. It uses advanced mathematical heuristics (skin-tone pixel ratios and Haar Cascade Face Detection) to locate explicit imagery and video frames, securely moving flagged files into a hidden, password-protectable Vault. No heavy neural network downloads, no cloud, no telemetry.

### ✨ Features

- 🔒 **100% Offline & Fast:** Uses pure `OpenCV` mathematics instead of downloading gigabytes of AI models. It runs instantly on any machine.
- 🎞️ **Video Support:** It doesn't just scan images—it uses OpenCV to extract intelligent keyframes from videos to catch explicit motion media.
- 🗄️ **Secure Isolation Engine:** Flagged files aren't just logged; they are physically moved to a safe `Vault` directory.
- 🛟 **SQLite Rollback Database:** Keeps a persistent record of every file's original location so false-positives can be restored easily.
- 🛡️ **Safe Dry-Run Mode:** Test the scanner safely without moving any files.

<br />

---

## 🛠️ Installation

```bash
git clone https://github.com/sxmuel-py/nsfw-isolator.git
cd nsfw-isolator

# Setup virtual environment
python3 -m venv venv
source venv/bin/activate

# Install OpenCV and CLI dependencies
pip install typer rich pillow opencv-python numpy
```

<br />

---

## 💻 Usage

### 1. Test a Directory (Dry Run)

Scan a folder to see what _would_ be quarantined without actually moving any files.

```bash
./run.sh scan /path/to/folder
```

### 2. Execute a Live Quarantine

Scan a folder and physically **move** explicit media into the Vault.

```bash
./run.sh scan /path/to/folder --execute
```

### 3. Check the Vault Database

View the history of all files that have been quarantined, including their AI confidence scores and original locations. (This will also show you the file `ID`).

```bash
./run.sh history
```

### 4. Restore a False Positive

If a safe file was accidentally quarantined, you can instantly restore it back to its exact original location using the `ID` from the history command.

```bash
./run.sh restore <file_id>
```

### 5. Locate Your Vault

Print the physical path to your quarantined files.

```bash
./run.sh vault
```

<br />

---

## 🧠 Architecture Overview

This tool demonstrates an advanced understanding of Data Pipelines and Computer Vision:

1. **The Scanner Pipeline:** Recursively traverses file trees separating image and video extensions.
2. **The Heuristic Engine:** Converts images into the `YCrCb` color space to construct a binary mask of human skin tones. It computes the total skin area ratio against `Haar Cascade` facial detection areas. High skin presence with no face implies explicit geometry.
3. **The Video Extractor:** Drops a video into `OpenCV`, calculates the FPS metadata, and extracts 1 frame every 3 seconds to optimize CV inference time without missing explicit scenes.

<br />

---

## 🤝 Support the Creator

<div align="center">
  
  ### ☕ Buy Me A Coffee (Crypto)
  **BTC:** `bc1q... (Add your BTC address here)`  
  **ETH / ERC-20:** `0x... (Add your ETH address here)`  
  **SOL:** `... (Add your Solana address here)`

  <br />

### 🇳🇬 Direct Support (Naira)

**Bank:** `(Insert Bank Name)`  
 **Account Number:** `(Insert Account Number)`  
 **Account Name:** `(Insert Your Name)`

</div>
