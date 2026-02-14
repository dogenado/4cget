#!/usr/bin/env python3
"""Download all images/files from a 4chan thread."""

import argparse
import os
import re
import urllib.request
import urllib.error
import urllib.parse
from html import unescape

THREAD_URL_PATTERN = re.compile(r'boards\.4chan\.org/(\w+)/thread/(\d+)')


def extract_thread_info(url):
    """Extract board name and thread ID from URL."""
    match = THREAD_URL_PATTERN.search(url)
    if not match:
        raise ValueError(f"Invalid 4chan thread URL: {url}")
    return match.group(1), match.group(2)


def fetch_thread_page(board, thread_id):
    """Fetch the thread page HTML."""
    url = f"https://boards.4chan.org/{board}/thread/{thread_id}"
    request = urllib.request.Request(url, headers={
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    })
    with urllib.request.urlopen(request) as response:
        return response.read().decode('utf-8', errors='ignore')


def find_file_links(html):
    """Extract all file links from thread HTML."""
    files = []
    seen = set()

    href_pattern = re.compile(r'href="([^"]*//i\.4cdn\.org/(\w+)/(\d+)\.([a-zA-Z0-9]+)[^"]*)"')
    for match in href_pattern.finditer(html):
        full_url, board, file_id, ext = match.groups()
        filename = f"{file_id}.{ext}"

        if filename not in seen:
            seen.add(filename)
            file_url = f"https://i.4cdn.org/{board}/{filename}"

            files.append({
                'file': filename,
                'url': file_url
            })

    return files


def download_file(url, dest_path, verbose=False):
    """Download a single file."""
    try:
        request = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        with urllib.request.urlopen(request) as response, open(dest_path, 'wb') as out_file:
            out_file.write(response.read())
        if verbose:
            print(f"Downloaded: {os.path.basename(dest_path)}")
        return True
    except urllib.error.HTTPError as e:
        print(f"Failed to download {url}: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description='Download all images from a 4chan thread.')
    parser.add_argument('url', help='4chan thread URL (e.g., https://boards.4chan.org/w/thread/2185924)')
    parser.add_argument('-o', '--output', default='.', help='Output directory (default: current directory)')
    parser.add_argument('-v', '--verbose', action='store_true', help='Verbose output')
    args = parser.parse_args()

    try:
        board, thread_id = extract_thread_info(args.url)
    except ValueError as e:
        print(e)
        return 1

    output_dir = os.path.join(args.output, board, thread_id)
    os.makedirs(output_dir, exist_ok=True)

    print(f"Board: {board}")
    print(f"Thread ID: {thread_id}")
    print(f"Output directory: {output_dir}")
    print("Fetching thread page...")

    try:
        html = fetch_thread_page(board, thread_id)
    except urllib.error.URLError as e:
        print(f"Failed to fetch thread: {e}")
        return 1

    files = find_file_links(html)
    print(f"Found {len(files)} files")

    if not files:
        print("No files found in thread")
        return 0

    downloaded = 0
    for file_info in files:
        dest_path = os.path.join(output_dir, file_info['file'])
        if download_file(file_info['url'], dest_path, args.verbose):
            downloaded += 1

    print(f"Downloaded {downloaded}/{len(files)} files to {output_dir}")
    return 0


if __name__ == '__main__':
    exit(main())