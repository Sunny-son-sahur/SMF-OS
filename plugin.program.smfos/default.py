import os
import sys
import shutil
import zipfile
import xbmcgui
import xbmcaddon
import xbmcvfs
import urllib.request

ADDON = xbmcaddon.Addon()
ADDON_NAME = ADDON.getAddonInfo('name')
BUILD_URL = "https://sunny-son-sahur.github.io/SMF-OS/builds/smfos-build.zip"
KODI_HOME = xbmcvfs.translatePath('special://home/')
TEMP_DIR = os.path.join(KODI_HOME, 'temp')


def notification(title, message, icon=xbmcgui.NOTIFICATION_INFO):
    xbmcgui.Dialog().notification(title, message, icon, 5000)


def download_build():
    progress = xbmcgui.DialogProgress()
    progress.create(ADDON_NAME, "Downloading SMF-OS build...")
    zip_path = os.path.join(TEMP_DIR, 'smfos-build.zip')
    os.makedirs(TEMP_DIR, exist_ok=True)
    try:
        def reporthook(block_num, block_size, total_size):
            if progress.iscanceled():
                raise Exception("Cancelled")
            downloaded = block_num * block_size
            if total_size > 0:
                percent = min(int(downloaded * 100 / total_size), 100)
                progress.update(percent, f"Downloading... {percent}%")
        urllib.request.urlretrieve(BUILD_URL, zip_path, reporthook)
        progress.close()
        return zip_path
    except Exception as e:
        progress.close()
        notification(ADDON_NAME, f"Download failed: {str(e)}", xbmcgui.NOTIFICATION_ERROR)
        return None


def extract_build(zip_path):
    progress = xbmcgui.DialogProgress()
    progress.create(ADDON_NAME, "Installing SMF-OS build...")
    try:
        with zipfile.ZipFile(zip_path, 'r') as z:
            total = len(z.filelist)
            for i, member in enumerate(z.filelist):
                if progress.iscanceled():
                    raise Exception("Cancelled")
                percent = int((i + 1) * 100 / total)
                progress.update(percent, f"Extracting: {member.filename}")
                target_path = os.path.join(KODI_HOME, member.filename)
                if member.is_dir():
                    os.makedirs(target_path, exist_ok=True)
                else:
                    os.makedirs(os.path.dirname(target_path), exist_ok=True)
                    with z.open(member) as source, open(target_path, 'wb') as target:
                        shutil.copyfileobj(source, target)
        progress.close()
        return True
    except Exception as e:
        progress.close()
        notification(ADDON_NAME, f"Install failed: {str(e)}", xbmcgui.NOTIFICATION_ERROR)
        return False


def main():
    os.makedirs(TEMP_DIR, exist_ok=True)
    dialog = xbmcgui.Dialog()
    choice = dialog.select(ADDON_NAME, [
        'Install SMF-OS Build',
        'SMF-OS Info',
        'Close'
    ])
    if choice == 0:
        if dialog.yesno(ADDON_NAME, "Install SMF-OS build?\nCurrent Kodi setup will be replaced."):
            zip_path = download_build()
            if zip_path:
                if extract_build(zip_path):
                    try:
                        os.remove(zip_path)
                    except:
                        pass
                    notification(ADDON_NAME, "SMF-OS installed! Restarting...")
                    import time
                    time.sleep(2)
                    try:
                        os.system('am force-stop org.xbmc.kodi')
                    except:
                        pass
    elif choice == 1:
        dialog.ok("SMF-OS v1.0.0",
            "SMF-OS - Sunny's Media Framework OS\n\n"
            "Includes:\n"
            "- Arctic Horizon 2 Skin\n"
            "- The Crew\n"
            "- Scrubs V2\n"
            "- Elementum\n"
            "- TMDb Helper\n"
            "- Performance Tweaks\n\n"
            "Built for Fire TV Stick")


if __name__ == '__main__':
    main()
