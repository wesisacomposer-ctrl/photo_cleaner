# Photo Cleaner

A CLI tool to deduplicate and organize photos.

## Installation

```bash
pip install -e .
```

## Usage

### Dry Run (default)

```bash
photo_cleaner /path/to/photos
```

This scans the directory and generates a `report.csv` without modifying any files.

### Apply Mode

```bash
photo_cleaner /path/to/photos --apply
```

This scans the directory and moves duplicate files to `_duplicates` subdirectory.

### Sample Mode

```bash
photo_cleaner /path/to/photos --sample 10
```

Process only the first 10 files for testing.

### Example Output (report.csv)

| Column | Description |
|--------|-------------|
| path | Full path to the file |
| hash | SHA-256 hash of file contents |
| capture_date | EXIF capture date or file modification date, formatted as YYYY/MM |
| size | File size in bytes |
| is_duplicate | `true` or `false` |
| keep_path | Path of the file marked as "keep" (shortest path in duplicate group) |

## Features

- Recursively scans directories for image files (jpg, jpeg, png, heic, mp4, mov)
- Groups files by SHA-256 hash to find exact duplicates
- Reads EXIF DateTimeOriginal tag for capture date
- Falls back to file modification date if no EXIF data
- Proposes year/month directory structure (`YYYY/MM`)
- Dry run mode by default (no file modifications)
- `--apply` flag moves duplicates to `_duplicates` directory
- `--sample N` flag for testing with first N files

## License

MIT
