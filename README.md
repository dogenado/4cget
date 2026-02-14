# 4cget

Downloads images from 4chan threads.

## What it does

Takes a 4chan thread URL and saves all images/files to your computer. It creates a folder structure like this:

```
w/
└── 2185924/
    ├── 1606339585358.jpg
    ├── 1606339610137.png
    └── ...
```

## Requirements

- Python 3.x
- No extra dependencies

## Usage

```bash
./4cget.py https://boards.4chan.org/w/thread/2185924

# Save somewhere specific
./4cget.py https://boards.4chan.org/w/thread/2185924 -o ~/Downloads

# Verbose output
./4cget.py https://boards.4chan.org/w/thread/2185924 -v
```

## Options

- `url` - Thread URL (required)
- `-o, --output` - Where to save files (default: current directory)
- `-v, --verbose` - Show progress

## License

Public domain. See UNLICENSE for details.