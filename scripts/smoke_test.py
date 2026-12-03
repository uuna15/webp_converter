"""Exercise the actual bundled binary, not the source interpreter."""
import argparse
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

parser = argparse.ArgumentParser()
parser.add_argument('executable', type=Path)
parser.add_argument('--mac', action='store_true')
args = parser.parse_args()
with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    source = root / '測試 image.png'
    Image.new('RGBA', (8, 6), (20, 40, 60, 100)).save(source)
    command = [str(args.executable.resolve())]
    if args.mac:
        command.append('--cli')
    subprocess.run(command + ['--no-open', '--output-dir', str(root / 'output'), str(source)],
                   check=True, timeout=60)
    with Image.open(root / 'output' / '測試 image.webp') as image:
        assert image.format == 'WEBP'
        assert image.size == (8, 6)
        assert image.getpixel((0, 0))[3] == 100
print('Bundled conversion smoke test passed.')
