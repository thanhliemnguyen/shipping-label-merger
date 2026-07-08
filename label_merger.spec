# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec file for Shipping Label Merger

import sys
import os

block_cipher = None

a = Analysis(
    ['app_desktop.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('static', 'static'),
        ('image_processor.py', '.'),
        ('pdf_generator.py', '.'),
        ('app.py', '.'),
    ],
    hiddenimports=[
        'flask',
        'PIL',
        'PIL.Image',
        'reportlab',
        'reportlab.lib.pagesizes',
        'reportlab.lib.utils',
        'reportlab.pdfgen',
        'reportlab.pdfgen.canvas',
        'fitz',
        'fitz.fitz',
        'numpy',
        'numpy.core',
        'numpy.core.multiarray',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='GhepNhanVanChuyen',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
)

# macOS .app bundle (only used on macOS build)
if sys.platform == 'darwin':
    app = BUNDLE(
        exe,
        name='Ghép Nhãn Vận Chuyển.app',
        icon=None,
        bundle_identifier='com.labelmerger.app',
        info_plist={
            'CFBundleName': 'Ghép Nhãn Vận Chuyển',
            'CFBundleDisplayName': 'Ghép Nhãn Vận Chuyển',
            'CFBundleVersion': '1.0.0',
            'CFBundleShortVersionString': '1.0.0',
            'NSHighResolutionCapable': True,
        },
    )
