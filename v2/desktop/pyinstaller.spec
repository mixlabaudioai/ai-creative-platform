# -*- mode: python ; coding: utf-8 -*-
from pathlib import Path

block_cipher = None
spec_dir = Path(SPEC).resolve().parent if 'SPEC' in globals() and SPEC else (Path.cwd() / 'desktop').resolve()
root = spec_dir.parent.resolve()

app_entry = spec_dir / 'main.py'

a = Analysis(
    [str(app_entry)],
    pathex=[str(root)],
    binaries=[],
    datas=[
        (str(spec_dir / 'Info.plist'), 'desktop'),
        (str(spec_dir / 'Jarvis'), 'desktop'),
        (str(spec_dir / 'README.md'), 'desktop'),
        (str(spec_dir / 'state.json'), 'desktop'),
    ],
    hiddenimports=[
        'ai',
        'ai.agent',
        'ai.memory',
        'ai.llm',
        'blender',
        'blender.controller',
        'blender.service',
        'providers',
        'providers.manager',
        'providers.gemini',
        'providers.openai',
        'desktop',
        'desktop.app',
        'desktop.window',
        'desktop.main',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='Jarvis',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    name='Jarvis.app',
)
app = BUNDLE(
    coll,
    name='Jarvis.app',
    icon=None,
    bundle_identifier='com.jarvis.ai',
)
