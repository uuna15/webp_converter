# Build with: python -m PyInstaller --clean --noconfirm webp_converter.spec
import sys
from pathlib import Path

version = '1.1.0'
is_mac = sys.platform == 'darwin'
a = Analysis(['macos_app.py' if is_mac else 'webp_converter.py'],
             pathex=[SPECPATH], binaries=[], datas=[], hiddenimports=[],
             hookspath=[], hooksconfig={}, runtime_hooks=[], excludes=[])
pyz = PYZ(a.pure)
if is_mac:
    exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name='WebP Converter',
              debug=False, strip=False, upx=False, console=False,
              argv_emulation=False, target_arch=None, codesign_identity=None)
    bundle = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name='WebP Converter')
    app = BUNDLE(bundle, name='WebP Converter.app',
                 bundle_identifier='com.uuna15.webpconverter', version=version,
                 info_plist={
                     'CFBundleShortVersionString': version,
                     'NSHighResolutionCapable': True,
                     'LSMinimumSystemVersion': '15.0',
                     'CFBundleDocumentTypes': [{
                         'CFBundleTypeName': 'Images',
                         'CFBundleTypeRole': 'Viewer',
                         'LSHandlerRank': 'Alternate',
                         'CFBundleTypeExtensions': ['jpg', 'jpeg', 'png', 'bmp', 'tif', 'tiff'],
                         'LSItemContentTypes': ['public.jpeg', 'public.png', 'com.microsoft.bmp', 'public.tiff'],
                     }],
                 })
else:
    exe = EXE(pyz, a.scripts, a.binaries, a.datas, [], name='webp_converter',
              debug=False, strip=False, upx=False, console=True)
