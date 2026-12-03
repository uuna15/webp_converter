"""Verify real Launch Services cold and warm document delivery to the bundle."""
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from PIL import Image

app = Path(sys.argv[1]).resolve()


def wait_for_image(path):
    deadline = time.monotonic() + 45
    while time.monotonic() < deadline:
        try:
            with Image.open(path) as image:
                image.load()
                assert image.size == (8, 6)
                assert image.getpixel((0, 0))[3] == 100
                return
        except (OSError, FileNotFoundError):
            time.sleep(0.1)
    raise AssertionError(f'Finder document event did not produce {path}')


with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    first = root / '首次 圖片.png'
    second = root / '第二次 圖片.png'
    for source in (first, second):
        Image.new('RGBA', (8, 6), (20, 40, 60, 100)).save(source)
    output = root / 'output'
    try:
        subprocess.run(['open', '-n', '-a', str(app), str(first), '--args',
                        '--no-open', '--output-dir', str(output)], check=True, timeout=20)
        wait_for_image(output / '首次 圖片.webp')
        subprocess.run(['open', '-a', str(app), str(second)], check=True, timeout=20)
        wait_for_image(output / '第二次 圖片.webp')
        print('Packaged GUI cold and warm document events passed.')
    finally:
        # Tell only this test bundle to quit; the application drains queued work.
        subprocess.run(['osascript', '-e', f'tell application "{app}" to quit'],
                       check=False, timeout=20)
