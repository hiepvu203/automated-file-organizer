
from __future__ import annotations

import argparse
import os
import re
import shutil
import sys

# Ánh xạ tên thư mục đích với các phần mở rộng tương ứng.
EXTENSION_CATEGORIES = {
    "Documents": [".pdf", ".docx", ".doc", ".txt"],
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp"],
    "Excel": [".xlsx", ".csv", ".xls"],
    "Archives": [
        ".zip",
        ".rar",
        ".7z",
        ".tar",
        ".gz",
        ".bz2",
        ".xz",
        ".tgz",
        ".cab",
        ".iso",
        ".img",
    ],
    "Installers": [
        ".exe",
        ".msi",
        ".msix",
        ".appx",
        ".appxbundle",
        ".msu",
        ".dmg",
        ".pkg",
        ".deb",
        ".rpm",
    ],
}

# Tra cứu ngược: phần mở rộng (chữ thường) -> tên thư mục đích
EXT_TO_FOLDER = {}
for folder, exts in EXTENSION_CATEGORIES.items():
    for ext in exts:
        EXT_TO_FOLDER[ext.lower()] = folder


def _try_fix_git_bash_mangled_windows_path(path: str) -> str | None:
    if os.name != "nt":
        return None

    cleaned = path.replace("\x0b", "\\")
    if os.path.isdir(cleaned):
        return cleaned
  
    m = re.match(
        r"^([A-Za-z]:\\Users)([^\\/]+)(Downloads|Desktop|Documents)$",
        cleaned,
        re.IGNORECASE,
    )
    if m:
        fixed = f"{m.group(1)}\\{m.group(2)}\\{m.group(3)}"
        if os.path.isdir(fixed):
            return fixed
    return None


def resolve_target_directory(raw: str) -> str:
   
    expanded = os.path.expandvars(os.path.expanduser(raw.strip()))
    expanded = os.path.normpath(expanded)
    if os.path.isdir(expanded):
        return expanded
    fixed = _try_fix_git_bash_mangled_windows_path(expanded)
    if fixed is not None:
        return fixed
    return expanded


def get_target_folder(filename: str) -> str | None:
    _, ext = os.path.splitext(filename)
    return EXT_TO_FOLDER.get(ext.lower())


def organize_directory(source_dir: str) -> None:
    source_dir = os.path.abspath(source_dir)
    script_path = os.path.abspath(__file__)

    if not os.path.isdir(source_dir):
        print(f"Error: not a directory: {source_dir}", file=sys.stderr)
        print(
            "Hint: In Git Bash, backslashes are escapes. Use quotes and forward slashes, e.g.\n"
            '  python organize_files.py "C:/Users/YourName/Downloads"\n'
            "or:  python organize_files.py C:/Users/YourName/Downloads",
            file=sys.stderr,
        )
        sys.exit(1)

    try:
        entries = os.listdir(source_dir)
    except OSError as e:
        print(f"Error reading directory: {e}", file=sys.stderr)
        sys.exit(1)

    for name in entries:
        src_path = os.path.join(source_dir, name)

        if not os.path.isfile(src_path):
            continue

        if os.path.abspath(src_path) == script_path:
            print(f"Skipped (this script): {name}")
            continue

        target_folder = get_target_folder(name)
        if target_folder is None:
            continue

        dest_dir = os.path.join(source_dir, target_folder)

        try:
            os.makedirs(dest_dir, exist_ok=True)
        except OSError as e:
            print(f"Could not create folder {dest_dir}: {e}", file=sys.stderr)
            continue

        dest_path = os.path.join(dest_dir, name)

        if os.path.exists(dest_path):
            base, ext = os.path.splitext(name)
            n = 1
            while os.path.exists(dest_path):
                dest_path = os.path.join(dest_dir, f"{base}_{n}{ext}")
                n += 1

        try:
            shutil.move(src_path, dest_path)
            final_name = os.path.basename(dest_path)
            print(f"Moved: {name} -> {target_folder}/{final_name}")
        except OSError as e:
            print(f"Could not move {name}: {e}", file=sys.stderr)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Organize files by extension "
            "(Documents, Images, Excel, Archives, Installers, …)."
        ),
    )
    parser.add_argument(
        "directory",
        nargs="?",
        default=None,
        help="Directory to scan (default: current directory).",
    )
    parser.add_argument(
        "-p",
        "--path",
        dest="path_flag",
        default=None,
        metavar="DIR",
        help="Same as position parameter; use -p C:/Users/... to avoid Bash mangling \\.",
    )
    args = parser.parse_args()
    raw = args.path_flag if args.path_flag is not None else args.directory
    if raw is None:
        raw = os.getcwd()
    target = resolve_target_directory(raw)
    print(f"Organizing files in: {os.path.abspath(target)}\n")
    organize_directory(target)
    print("\nDone.")


if __name__ == "__main__":
    main()
