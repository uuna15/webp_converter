import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image


@unittest.skipUnless(os.environ.get('RUN_GUI_TESTS') == '1', 'Requires a graphical Tk session')
class MacAppTests(unittest.TestCase):
    def test_document_events_convert_multiple_batches_and_report_failure(self):
        import tkinter as tk
        from macos_app import ConverterApp
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            source = base / '測試 image.png'
            Image.new('RGBA', (4, 4), (1, 2, 3, 70)).save(source)
            bad = base / 'broken.png'
            bad.write_text('invalid')
            root = tk.Tk()
            try:
                app = ConverterApp(root, base / 'out', no_open=True)
                root.tk.call('::tk::mac::OpenDocument', str(source))
                root.tk.call('::tk::mac::OpenDocument', str(source), str(bad))
                deadline = time.monotonic() + 15
                while time.monotonic() < deadline:
                    root.update()
                    if '失敗 1' in app.status.get():
                        break
                    time.sleep(0.02)
                self.assertEqual(len(list((base / 'out').glob('*.webp'))), 2)
                self.assertIn('失敗 1', app.status.get())
                self.assertIn('broken.png', app.details.get('1.0', 'end'))
            finally:
                root.destroy()


if __name__ == '__main__':
    unittest.main()

class CloseTests(unittest.TestCase):
    def test_close_waits_for_current_and_queued_batches(self):
        import queue
        from unittest.mock import Mock
        from macos_app import ConverterApp
        app = ConverterApp.__new__(ConverterApp)
        app.root = Mock()
        app.busy = True
        app.pending = queue.Queue()
        app.pending.put(('photo.png',))
        app.closing = False
        app.request_close()
        app.root.destroy.assert_not_called()
        self.assertTrue(app.closing)
        app.busy = False
        app.request_close()
        app.root.destroy.assert_not_called()
        app.pending.get_nowait()
        app.request_close()
        app.root.destroy.assert_called_once()
