"""Tk handles Finder/Dock OpenDocument events, including subsequent drops."""
import queue
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import filedialog, ttk

from webp_converter import VERSION, convert_files, main as cli_main, open_folder, parse_args


class ConverterApp:
    def __init__(self, root, output_folder, no_open=False):
        self.root = root
        self.output_folder = output_folder
        self.no_open = no_open
        self.pending = queue.Queue()
        self.results = queue.Queue()
        self.busy = False
        self.closing = False
        root.title(f'WebP Converter {VERSION}')
        root.geometry('560x340')
        root.minsize(460, 280)
        self.status = tk.StringVar(value='將圖片拖到 Finder 或 Dock 的程式圖示，或按下方按鈕選圖。')
        ttk.Label(root, text='WebP Converter', font=('', 22, 'bold')).pack(pady=(20, 10))
        ttk.Label(root, textvariable=self.status, wraplength=500).pack(padx=20, pady=10)
        ttk.Button(root, text='選擇圖片…', command=self.choose_files).pack(pady=5)
        ttk.Label(root, text=f'輸出位置：{output_folder}', wraplength=500).pack(padx=20, pady=10)
        self.details = tk.Text(root, height=6, wrap='word', state='disabled')
        self.details.pack(fill='both', expand=True, padx=20, pady=(0, 15))
        root.createcommand('::tk::mac::OpenDocument', self.open_documents)
        root.createcommand('::tk::mac::Quit', self.request_close)
        root.protocol('WM_DELETE_WINDOW', self.request_close)
        root.after(100, self.poll)

    def request_close(self):
        self.closing = True
        if not self.busy and self.pending.empty():
            self.root.destroy()

    def choose_files(self):
        files = filedialog.askopenfilenames(
            title='選擇要轉換的圖片',
            filetypes=[('圖片', '*.jpg *.jpeg *.png *.bmp *.tif *.tiff'), ('所有檔案', '*')])
        self.open_documents(*files)

    def open_documents(self, *paths):
        if paths and not self.closing:
            self.pending.put(paths)

    def convert_batch(self, paths):
        try:
            result = convert_files(paths, self.output_folder)
            self.results.put(result)
        except Exception as error:
            # Keep GUI responsive and make unexpected worker failures visible.
            self.results.put(error)

    def poll(self):
        try:
            result = self.results.get_nowait()
        except queue.Empty:
            pass
        else:
            self.busy = False
            if isinstance(result, Exception):
                self.status.set('轉換失敗')
                details = str(result)
            else:
                self.status.set(f'完成 {len(result.converted)} 張，略過 {len(result.skipped)} 個，失敗 {len(result.errors)} 個。')
                details = '\n'.join(result.errors) or '可繼續拖入圖片，或按「選擇圖片」。'
                if result.converted and not self.no_open:
                    try:
                        open_folder(self.output_folder)
                    except (OSError, subprocess.SubprocessError) as error:
                        details += f'\n檔案已儲存，但無法開啟資料夾：{error}'
            self.details.configure(state='normal')
            self.details.delete('1.0', 'end')
            self.details.insert('end', details)
            self.details.configure(state='disabled')
        if not self.busy:
            try:
                paths = self.pending.get_nowait()
            except queue.Empty:
                pass
            else:
                self.busy = True
                self.status.set(f'正在轉換 {len(paths)} 個檔案…')
                threading.Thread(target=self.convert_batch, args=(paths,), daemon=True).start()
        if self.closing and not self.busy and self.pending.empty():
            self.root.destroy()
            return
        self.root.after(100, self.poll)


def main():
    if '--cli' in sys.argv[1:]:
        args = sys.argv[1:]
        args.remove('--cli')
        return cli_main(args)
    args = parse_args([arg for arg in sys.argv[1:] if not arg.startswith('-psn_')])
    root = tk.Tk()
    app = ConverterApp(root, args.output_dir, args.no_open)
    app.open_documents(*args.files)
    root.mainloop()
    return 0


if __name__ == '__main__':
    sys.exit(main())
