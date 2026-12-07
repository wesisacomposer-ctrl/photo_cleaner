import os

import sys

import argparse

import hashlib

import csv

from datetime import datetime

from PIL import Image

from PIL.ExifTags import TAGS

import shutil

def get_files(directory, extensions):

    files = []

    for root, _, filenames in os.walk(directory):

        for filename in filenames:

            if filename.lower().endswith(tuple(extensions)):

                files.append(os.path.join(root, filename))

    return files

def compute_hash(file_path):

    hash_sha256 = hashlib.sha256()

    with open(file_path, 'rb') as f:

        for chunk in iter(lambda: f.read(4096), b""):

            hash_sha256.update(chunk)

    return hash_sha256.hexdigest()

def get_capture_date(file_path):
    # For video files and HEIC, PIL cannot open them, use mtime
    ext = os.path.splitext(file_path)[1].lower()
    if ext in ('.mp4', '.mov', '.heic', '.heif'):
        return datetime.fromtimestamp(os.path.getmtime(file_path))

    try:
        with Image.open(file_path) as img:
            exif_data = img._getexif()
            if exif_data:
                for tag_id, value in exif_data.items():
                    tag = TAGS.get(tag_id, tag_id)
                    if tag == "DateTimeOriginal":
                        return datetime.strptime(value, "%Y:%m:%d %H:%M:%S")
            return datetime.fromtimestamp(os.path.getmtime(file_path))
    except Exception as e:
        return datetime.fromtimestamp(os.path.getmtime(file_path))

def main():

    parser = argparse.ArgumentParser(description='Photo cleaner CLI tool')

    parser.add_argument('directory', type=str, help='Directory to scan')

    parser.add_argument('--apply', action='store_true', help='Apply changes (move duplicates to _duplicates)')

    parser.add_argument('--sample', type=int, help='Process only the first N files for testing')

    args = parser.parse_args()

    extensions = ['jpg', 'jpeg', 'png', 'heic', 'mp4', 'mov']

    files = get_files(args.directory, extensions)

    if args.sample:

        files = files[:args.sample]

    # Group files by hash

    files_with_hash = []

    for f in files:

        try:

            h = compute_hash(f)

            files_with_hash.append((f, h))

        except Exception as e:

            print(f"Error computing hash for {f}: {e}", file=sys.stderr)

            continue

    hash_groups = {}

    for f, h in files_with_hash:

        if h not in hash_groups:

            hash_groups[h] = []

        hash_groups[h].append(f)

    # Prepare CSV data

    csv_data = []

    for h, group in hash_groups.items():

        if len(group) > 1:

            # Find keep file (shortest path)

            keep_file = min(group, key=lambda x: len(x))

            for f in group:

                is_duplicate = f != keep_file

                keep_path = keep_file

                # Get capture date

                capture_date = get_capture_date(f)

                date_str = capture_date.strftime("%Y/%m")

                size = os.path.getsize(f)

                csv_data.append([f, h, date_str, size, str(is_duplicate).lower(), keep_path])

        else:

            f = group[0]

            is_duplicate = False

            keep_path = f

            capture_date = get_capture_date(f)

            date_str = capture_date.strftime("%Y/%m")

            size = os.path.getsize(f)

            csv_data.append([f, h, date_str, size, str(is_duplicate).lower(), keep_path])

    # Write CSV to target directory

    report_path = os.path.join(args.directory, 'report.csv')

    with open(report_path, 'w', newline='') as csvfile:

        writer = csv.writer(csvfile)

        writer.writerow(['path', 'hash', 'capture_date', 'size', 'is_duplicate', 'keep_path'])

        writer.writerows(csv_data)

    print(f"Generated {report_path} with {len(csv_data)} entries")

    if args.apply:

        _duplicates_dir = os.path.join(args.directory, '_duplicates')

        os.makedirs(_duplicates_dir, exist_ok=True)

        # Recompute hash_groups for current files list

        files_with_hash = [(f, compute_hash(f)) for f in files]

        hash_groups_apply = {}

        for f, h in files_with_hash:

            if h not in hash_groups_apply:

                hash_groups_apply[h] = []

            hash_groups_apply[h].append(f)

        moved_count = 0

        for f in files:

            h = compute_hash(f)

            group = hash_groups_apply.get(h, [])

            if len(group) > 1:

                keep_file = min(group, key=lambda x: len(x))

                if f != keep_file:

                    target = os.path.join(_duplicates_dir, os.path.basename(f))

                    try:

                        shutil.move(f, target)

                        moved_count += 1

                    except Exception as e:

                        print(f"Error moving {f}: {e}", file=sys.stderr)

        print(f"Moved {moved_count} duplicate files to {_duplicates_dir}")

if __name__ == '__main__':

    main()