"""Local image-to-WebP conversion shared by the CLI and macOS app."""
import argparse
import os
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image

VERSION = '1.1.0'
SUPPORTED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp', '.tif', '.tiff'}


@dataclass
class ConversionResult:
    converted: list = field(default_factory=list)
    skipped: list = field(default_factory=list)
    errors: list = field(default_factory=list)


def default_output_folder():
    return Path.home() / 'Desktop' / 'WebP_Converted'


def convert_files(input_files, output_folder):
    output_folder = Path(output_folder)
    result = ConversionResult()
    for file_path in map(Path, input_files):
        if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            result.skipped.append(file_path)
            continue
        try:
            output_folder.mkdir(parents=True, exist_ok=True)
            with Image.open(file_path) as source:
                has_alpha = source.mode in ('RGBA', 'LA', 'P') or 'transparency' in source.info
                mode = 'RGBA' if has_alpha else 'RGB'
                with source.convert(mode) as image:
                    quality = 70 if file_path.stat().st_size > 1024 * 1024 else 90
                    # Exclusive creation protects existing files, even across app instances.
                    index = 0
                    while True:
                        suffix = f'_{index}' if index else ''
                        destination = output_folder / f'{file_path.stem}{suffix}.webp'
                        try:
                            stream = destination.open('xb')
                            break
                        except FileExistsError:
                            index += 1
                    try:
                        with stream:
                            image.save(stream, 'WEBP', quality=quality, method=6)
                    except Exception:
                        destination.unlink(missing_ok=True)
                        raise
            result.converted.append(destination)
        except Exception as error:
            result.errors.append(f'{file_path}: {error}')
    return result


def open_folder(folder):
    if sys.platform == 'win32':
        os.startfile(str(folder))
    else:
        command = 'open' if sys.platform == 'darwin' else 'xdg-open'
        subprocess.run([command, str(folder)], check=True)


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description='將圖片轉成 WebP，預設儲存到桌面 WebP_Converted。')
    parser.add_argument('files', nargs='*')
    parser.add_argument('--version', action='version', version=VERSION)
    parser.add_argument('--output-dir', type=Path, default=default_output_folder())
    parser.add_argument('--no-open', action='store_true', help='不自動開啟輸出資料夾')
    return parser.parse_args(argv)


def main(argv=None):
    # Redirected Windows output may default to a legacy Western code page.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8', errors='backslashreplace')
    args = parse_args(argv)
    if not args.files:
        print('請將圖片拖曳至程式圖示，或在命令列指定圖片路徑。')
        return 0
    result = convert_files(args.files, args.output_dir)
    for error in result.errors:
        print(f'轉換失敗：{error}', file=sys.stderr)
    print(f'完成 {len(result.converted)} 張，略過 {len(result.skipped)} 個，失敗 {len(result.errors)} 個。')
    if result.converted and not args.no_open:
        try:
            open_folder(args.output_dir)
        except (OSError, subprocess.SubprocessError) as error:
            print(f'檔案已儲存於 {args.output_dir}，但無法開啟資料夾：{error}', file=sys.stderr)
    return 1 if result.errors or not result.converted else 0


if __name__ == '__main__':
    sys.exit(main())
