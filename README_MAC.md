# iykyk v1.8 — macOS Edition

This folder contains everything needed to build a **native macOS app (`iykyk.app`)** with the full GUI screen (same look and features as Windows `iykyk v1.8`, plus `10` max Tower stamina / `50m` regen timer and macOS-safe update handling).

> **Important:** You cannot compile a Mac `.app` directly on Windows. Use **Option A (Free, No Mac Needed)** with GitHub Actions, or **Option B** on any real Mac.

---

## Option A — Build Without a Mac (GitHub Actions, Recommended)

1. Create a **private** GitHub repository (for example: `iykyk-mac`).
2. Upload **everything inside this folder** (`iykyk_mac_version\`) to that repo — make sure the hidden `.github\workflows\build-mac.yml` folder is included too.
   - Tip: GitHub's web uploader sometimes skips dotfiles like `.asset_key` and `.github`. Using **GitHub Desktop** or `git push` from a terminal makes sure every file is uploaded.
3. On GitHub, open your repo and click the **Actions** tab.
4. Click **Build iykyk macOS App** on the left, then click **Run workflow**.
5. Wait ~3–5 minutes for the green checkmark.
6. Click the completed run, scroll to **Artifacts**, and download **`iykyk_mac_v1.8`** (it contains `iykyk_mac_v1.8.zip` with `iykyk.app` inside).
7. Share `iykyk_mac_v1.8.zip` with Mac users (or attach it to your GitHub Release).

---

## Option B — Build on a Real Mac (1-Click)

1. Copy this entire `iykyk_mac_version` folder onto the Mac.
2. Make sure **Python 3.12** is installed (from python.org/downloads/macos).
3. If macOS says `build_mac.command` can't be opened, run this once in Terminal inside the folder:
   ```bash
   chmod +x build_mac.command
   ```
4. Double-click **`build_mac.command`** (or run `./build_mac.command` in Terminal).
5. When it finishes, you will find:
   - `dist/iykyk.app`
   - `dist/iykyk_mac_v1.8.zip` (ready to share)

---

## What Mac Users Need to Do

1. Unzip `iykyk_mac_v1.8.zip` and drag **`iykyk.app`** into **Applications** (or anywhere on their Mac).
2. **First launch only:** macOS blocks unsigned apps by default. **Right-click** `iykyk.app` → click **Open** → click **Open** again.
   - (If macOS still blocks it: **System Settings → Privacy & Security → Open Anyway**.)
3. Open their Android emulator on Mac (e.g., **BlueStacks Air** or **MuMuPlayer Pro**):
   - Set resolution to **`720 x 1280`** (portrait).
   - Turn **ADB** ON in the emulator settings.
4. Open `iykyk.app` and enter their access key like normal.

---

## What Was Changed From Windows v1.8

- **Tower stamina/regen:** `PC_MAX_STAMINA = 10`, `PC_REGEN_SECONDS = 50 * 60`, `PC_ONLY_RETRY_SECONDS = 50 * 60`.
- **macOS user/ID fallback:** Reads `USER` when `USERNAME` isn't set (used for machine key, rhythm profile, and host label).
- **Safe updater fallback:** On macOS, instead of running a Windows `.bat` script, clicking update opens the download link in the browser.
- **No WinRT OCR crash:** Already guarded by `os.name != "nt"`.
- **Windows folders untouched:** `iykyk\iykyk 1.8\` and `iykyk King\iykyk King 1.8\` were not modified.
