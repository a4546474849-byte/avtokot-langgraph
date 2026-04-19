```python
#!/usr/bin/env python3

import argparse
import os
import re
import logging
from urllib.parse import urlparse
import requests
from tqdm import tqdm


def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )


def is_valid_url(url):
    parsed = urlparse(url)
    return bool(parsed.scheme in ['http', 'https'] and parsed.netloc)


def download_file(url, filename=None, directory='.'):
    if not is_valid_url(url):
        raise ValueError("Invalid URL provided")

    if not os.path.exists(directory):
        os.makedirs(directory)

    response = requests.get(url, stream=True)
    response.raise_for_status()

    total_size = int(response.headers.get('Content-Length', 0))

    if not filename:
        filename = os.path.basename(urlparse(url).path) or "downloaded_file"

    filepath = os.path.join(directory, filename)

    with open(filepath, 'wb') as f:
        if total_size == 0:
            # If no content-length header, just write without progress bar
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        else:
            with tqdm(total=total_size, unit='B', unit_scale=True, desc=filename) as pbar:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        pbar.update(len(chunk))


def main():
    parser = argparse.ArgumentParser(description="Download file from URL")
    parser.add_argument("url", help="URL to download from")
    parser.add_argument("-f", "--filename", help="Filename to save as")
    parser.add_argument("-d", "--directory", default=".", help="Directory to save file in")

    args = parser.parse_args()

    setup_logging()

    try:
        logging.info(f"Starting download from {args.url}")
        download_file(args.url, args.filename, args.directory)
        logging.info("Download completed successfully")
    except requests.exceptions.HTTPError as e:
        logging.error(f"HTTP error occurred: {e}")
    except requests.exceptions.ConnectionError:
        logging.error("Connection error occurred")
    except requests.exceptions.Timeout:
        logging.error("Request timed out")
    except requests.exceptions.RequestException as e:
        logging.error(f"An error occurred during request: {e}")
    except ValueError as e:
        logging.error(str(e))
    except KeyboardInterrupt:
        logging.info("Download interrupted by user")
    except Exception as e:
        logging.error(f"An unexpected error occurred: {e}")


if __name__ == "__main__":
    main()
```