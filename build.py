"""
Скрипт для сборки YouTube Downloader в standalone .exe файл.
Автоматически:
  1. Скачивает FFmpeg
  2. Устанавливает зависимости
  3. Упакует всё в один .exe через PyInstaller
"""
import os
import sys
import subprocess
import urllib.request
import zipfile
import shutil
import tempfile

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DIST_DIR = os.path.join(BASE_DIR, "dist")
BUILD_DIR = os.path.join(BASE_DIR, "build")
FFMPEG_DIR = os.path.join(BASE_DIR, "ffmpeg_bin")

# URL FFmpeg static build для Windows (64-bit)
FFMPEG_URLS = [
    "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip",
    "https://github.com/GyanD/codexffmpeg/releases/download/7.1/ffmpeg-7.1-essentials_build.zip",
]


def run_cmd(cmd, description):
    """Выполнить команду и вывести результат."""
    print(f"\n{'='*60}")
    print(f"  {description}")
    print(f"{'='*60}")
    result = subprocess.run(cmd, shell=True, capture_output=False)
    if result.returncode != 0:
        print(f"⚠ Команда завершилась с кодом {result.returncode}")
    return result.returncode == 0


def download_ffmpeg():
    """Скачать FFmpeg и извлечь ffmpeg.exe."""
    print("\n[1/4] Скачивание FFmpeg...")

    if os.path.isfile(os.path.join(FFMPEG_DIR, "ffmpeg.exe")):
        print("  ✓ FFmpeg уже найден")
        return True

    os.makedirs(FFMPEG_DIR, exist_ok=True)

    for url in FFMPEG_URLS:
        try:
            zip_path = os.path.join(FFMPEG_DIR, "ffmpeg.zip")
            print(f"  Загрузка с: {url}")
            urllib.request.urlretrieve(url, zip_path)
            print("  Распаковка...")

            with zipfile.ZipFile(zip_path, 'r') as zf:
                # Найти ffmpeg.exe в архиве
                for info in zf.infolist():
                    if info.filename.endswith("ffmpeg.exe"):
                        zf.extract(info, FFMPEG_DIR)
                        # Переместить из вложенной папки
                        extracted = os.path.join(FFMPEG_DIR, info.filename)
                        target = os.path.join(FFMPEG_DIR, "ffmpeg.exe")
                        if os.path.abspath(extracted) != os.path.abspath(target):
                            shutil.move(extracted, target)
                            # Удалить вложенные папки
                            inner_dir = os.path.dirname(extracted)
                            while inner_dir != FFMPEG_DIR:
                                try:
                                    os.rmdir(inner_dir)
                                    inner_dir = os.path.dirname(inner_dir)
                                except OSError:
                                    break

                        break

            # Удалить архив
            os.remove(zip_path)

            if os.path.isfile(os.path.join(FFMPEG_DIR, "ffmpeg.exe")):
                print("  ✓ FFmpeg успешно скачан")
                return True
            else:
                print("  ⚠ ffmpeg.exe не найден в архиве")

        except Exception as e:
            print(f"  ⚠ Ошибка загрузки: {e}")
            continue

    print("  ✗ Не удалось скачать FFmpeg. Скачайте вручную с https://www.gyan.dev/ffmpeg/builds/")
    print("  Положите ffmpeg.exe в папку ffmpeg_bin/")
    return False


def install_deps():
    """Установить Python-зависимости."""
    print("\n[2/4] Установка зависимостей...")

    deps = [
        "customtkinter",
        "yt-dlp",
        "pyinstaller",
    ]
    cmd = f"{sys.executable} -m pip install --upgrade {' '.join(deps)}"
    return run_cmd(cmd, "Установка pip зависимостей")


def build_exe():
    """Собрать .exe через PyInstaller."""
    print("\n[3/4] Сборка .exe файла...")

    # Очистить предыдущие сборки
    for d in [DIST_DIR, BUILD_DIR]:
        if os.path.isdir(d):
            shutil.rmtree(d)

    spec_file = os.path.join(BASE_DIR, "youtube_downloader.spec")

    # Генерируем spec-файл
    ffmpeg_path = os.path.join(FFMPEG_DIR, "ffmpeg.exe")
    has_ffmpeg = os.path.isfile(ffmpeg_path)

    binaries_list = [(ffmpeg_path, '.')] if has_ffmpeg else []
    icon_path = os.path.join(BASE_DIR, "horse_icon.ico")
    icon_in_spec = icon_path if os.path.isfile(icon_path) else None
    icon_spec_str = repr(icon_in_spec) if icon_in_spec else "None"

    # Строки для вставки в spec-файл
    datas_items = "[('requirements.txt', '.')]"
    if icon_in_spec:
        escaped = icon_in_spec.replace("\\", "\\\\")
        datas_items = f"[('requirements.txt', '.'), ('{escaped}', '.')]"
    
    spec_content = f'''# -*- mode: python ; coding: utf-8 -*-
import sys

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries={binaries_list!r},
    datas={datas_items},
    hiddenimports=[
        'customtkinter',
        'tkinter',
        'tkinter.filedialog',
        'tkinter.messagebox',
        'yt_dlp',
        'yt_dlp.compat',
        'yt_dlp.compat._legacy',
        'yt_dlp.compat._deprecated',
        'yt_dlp.utils',
        'yt_dlp.utils._legacy',
        'yt_dlp.utils._deprecated',
        'yt_dlp.extractor',
        'yt_dlp.extractor.common',
        'yt_dlp.extractor.youtube',
        'yt_dlp.extractor._extractors',
        'yt_dlp.postprocessor',
        'yt_dlp.postprocessor.common',
        'yt_dlp.postprocessor.ffmpeg',
        'yt_dlp.downloader',
        'yt_dlp.downloader.common',
        'yt_dlp.downloader.http',
        'yt_dlp.downloader.frag',
        'yt_dlp.downloader.dash',
        'yt_dlp.downloader.hls',
        'yt_dlp.downloader.external',
        'yt_dlp.aes',
        'yt_dlp.cache',
        'yt_dlp.cookies',
        'yt_dlp.networking',
        'yt_dlp.networking.common',
        'yt_dlp.networking._helper',
        'yt_dlp.networking._urllib',
        'yt_dlp.networking._requests',
        'yt_dlp.networking._curlcffi',
        'yt_dlp.networking._impersonate',
        'yt_dlp.jsinterp',
        'yt_dlp.socks',
        'yt_dlp.subtitles',
        'yt_dlp.version',
        'Cryptodome',
        'Cryptodome.Cipher',
        'Cryptodome.PublicKey',
        'mutagen',
        'mutagen.mp3',
        'brotli',
        'certifi',
        'websockets',
        'websockets.asyncio',
        'pyaudio',
        'secretstorage',
        'curl_cffi',
        'curl_cffi.requests',
    ],
    hookspath=[],
    hooksconfig={{}},
    runtime_hooks=[],
    excludes=[
        'unittest',
        'doctest',
        'test',
        'tests',
        'pytest',
    ],
    noarchive=False,
    optimize=1,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='YouTubeFastHorse',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon={icon_spec_str},
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='YouTubeFastHorse',
)
'''

    with open(spec_file, 'w', encoding='utf-8') as f:
        f.write(spec_content)

    cmd = f'{sys.executable} -m PyInstaller --clean --noconfirm "{spec_file}"'
    success = run_cmd(cmd, "Запуск PyInstaller")

    # Удалить spec файл
    if os.path.isfile(spec_file):
        os.remove(spec_file)

    return success


def main():
    """Основной процесс сборки."""
    print("\n" + "=" * 60)
    print("  🐴 YouTube Downloader — Сборка")
    print("=" * 60)

    # 1. Скачать FFmpeg
    download_ffmpeg()

    # 2. Установить зависимости
    install_deps()

    # 3. Собрать exe
    build_exe()

    # 4. Результат
    print("\n" + "=" * 60)
    exe_path = os.path.join(DIST_DIR, "YouTubeFastHorse", "YouTubeFastHorse.exe")
    if os.path.isfile(exe_path):
        print(f"  ✓ Готово! .exe файл:")
        print(f"    {exe_path}")
        print("=" * 60)
    else:
        print("  ⚠ Сборка завершена, но .exe не найден.")
        print(f"  Проверьте папку: {DIST_DIR}")
        print("=" * 60)


if __name__ == "__main__":
    main()
