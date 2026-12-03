import io
import tempfile
import unittest
from pathlib import Path, PurePosixPath
from unittest.mock import patch

from PIL import Image
import webp_converter as converter


class ConversionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.output = self.root / 'output'

    def picture(self, name='圖片 with spaces.png', mode='RGBA'):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.new(mode, (8, 6), (20, 40, 60, 100) if mode == 'RGBA' else 'red').save(path)
        return path

    def test_conversion_preserves_size_and_transparency(self):
        result = converter.convert_files([self.picture()], self.output)
        self.assertEqual(len(result.converted), 1)
        with Image.open(result.converted[0]) as image:
            self.assertEqual(image.format, 'WEBP')
            self.assertEqual(image.size, (8, 6))
            self.assertEqual(image.getpixel((0, 0))[3], 100)

    def test_png_color_key_transparency_is_preserved(self):
        source = self.root / 'color-key.png'
        Image.new('RGB', (4, 4), (20, 40, 60)).save(source, transparency=(20, 40, 60))
        result = converter.convert_files([source], self.output)
        with Image.open(result.converted[0]) as image:
            self.assertEqual(image.mode, 'RGBA')
            self.assertEqual(image.getpixel((0, 0))[3], 0)

    def test_bad_images_do_not_stop_batch(self):
        bad = self.root / 'broken.png'
        bad.write_text('not an image')
        result = converter.convert_files([bad, self.picture(), self.root / 'notes.txt'], self.output)
        self.assertEqual(len(result.converted), 1)
        self.assertEqual(len(result.errors), 1)
        self.assertEqual(len(result.skipped), 1)

    def test_same_names_and_repeated_batches_do_not_overwrite(self):
        first = self.picture('a/photo.png')
        second = self.picture('b/photo.png')
        result = converter.convert_files([first, second], self.output)
        again = converter.convert_files([first], self.output)
        self.assertEqual({p.name for p in result.converted + again.converted},
                         {'photo.webp', 'photo_1.webp', 'photo_2.webp'})

    def test_output_error_is_reported(self):
        self.output.write_text('not a directory')
        result = converter.convert_files([self.picture()], self.output)
        self.assertEqual(len(result.errors), 1)
        self.assertEqual(result.converted, [])

    def test_cli_opens_folder_once_for_whole_batch(self):
        inputs = [str(self.picture('one.png')), str(self.picture('two.png'))]
        with patch.object(converter, 'default_output_folder', return_value=self.output), \
             patch.object(converter, 'open_folder') as opener:
            self.assertEqual(converter.main(inputs), 0)
        opener.assert_called_once_with(self.output)

    def test_failed_folder_open_does_not_fail_conversion(self):
        with patch.object(converter, 'default_output_folder', return_value=self.output), \
             patch.object(converter, 'open_folder', side_effect=OSError('no Finder')):
            self.assertEqual(converter.main([str(self.picture())]), 0)
        self.assertEqual(len(list(self.output.glob('*.webp'))), 1)

    def test_cli_prints_chinese_with_legacy_redirected_encoding(self):
        data = io.BytesIO()
        stream = io.TextIOWrapper(data, encoding='cp1252')
        with patch.object(converter.sys, 'stdout', stream):
            self.assertEqual(converter.main([]), 0)
        stream.flush()
        self.assertIn('請將圖片', data.getvalue().decode('utf-8'))

    def test_macos_folder_open_handles_spaces_without_shell(self):
        with patch.object(converter.sys, 'platform', 'darwin'), \
             patch('subprocess.run') as run:
            converter.open_folder(PurePosixPath('/tmp/圖片 folder'))
        run.assert_called_once_with(['open', '/tmp/圖片 folder'], check=True)


if __name__ == '__main__':
    unittest.main()
