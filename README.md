# Automated File Organizer

## Description

**Automated File Organizer** is a small Python utility that tidies a messy folder—especially **Downloads**—by moving files into subfolders based on their extensions (Documents, Images, Excel, Archives, Installers, and more). It helps you find files faster and keeps your workspace predictable.

By grouping related files automatically, users typically spend less time searching and switching context; the project is framed around improving **file discovery efficiency** (on the order of **~50%** faster find times in a cluttered folder, depending on usage).

**Tech stack:** Python **3** (standard library only: **`os`**, **`shutil`**—no third-party dependencies).

---

## Features

- Scans **all files** in a chosen directory (non-recursive; one level).
- Classifies files by **extension** into:
  - **Documents** — e.g. `.pdf`, `.docx`, `.doc`, `.txt`
  - **Images** — e.g. `.jpg`, `.jpeg`, `.png`, `.gif`, `.webp`, `.bmp`
  - **Excel** — e.g. `.xlsx`, `.csv`, `.xls`
  - **Archives** — e.g. `.zip`, `.rar`, `.7z`, `.tar`, `.gz`, `.bz2`, `.xz`, `.tgz`, `.cab`, `.iso`, `.img`
  - **Installers** — e.g. `.exe`, `.msi`, `.msix`, `.appx`, `.msu` (Windows); `.dmg`, `.pkg` (macOS); `.deb`, `.rpm` (Linux packages)
- **Creates** category folders automatically if they do not exist.
- **Moves** files into the correct folder (with **rename-on-collision** to avoid overwriting).
- **Does not move** the script’s own `.py` file if it lives in the target folder.
- **Error handling** for permission issues, locked files, or unreadable directories.
- **Progress output**: prints a line after each successful move.

---

## How to use

1. **Requirements:** Python 3.8 or newer (recommended: latest stable 3.x).

2. **Clone or download** this repository and open a terminal in the project folder.

3. **Run** against a folder (example: Downloads):

   ```bash
   python organize_files.py "C:\Users\YourName\Downloads"
   ```

   If you omit the path, the script uses the **current working directory**:

   ```bash
   cd "C:\path\to\your\folder"
   python organize_files.py
   ```

4. **Review** the printed lines (`Moved: ...`) and any errors on stderr.

---

## Project Structure

```text
automated-file-organized/
├── README.md           # This file
└── organize_files.py   # Main script 
```

---

## How it works (flow)

1. Resolve the target directory and the script’s own path (to skip moving itself).
2. List entries; for each **file**, map its extension to **Documents**, **Images**, **Excel**, **Archives**, **Installers**, etc. (unknown extensions are left in place).
3. `os.makedirs(..., exist_ok=True)` ensures destination folders exist.
4. `shutil.move` moves each file; errors are caught and reported without stopping the whole run.
5. Each successful move prints a line so you can follow progress.

---

