"""
Utility module for Windows clipboard file operations (CF_HDROP).

Puts a file path onto the Windows clipboard so it can be pasted (Ctrl+V)
into apps like Google Docs, Claude, Slack, Discord, etc.
"""
import ctypes
from ctypes import wintypes
import io

try:
    import win32clipboard
    HAS_CLIPBOARD = True
except ImportError:
    HAS_CLIPBOARD = False


class DROPFILES(ctypes.Structure):
    _fields_ = [
        ("pFiles", wintypes.DWORD),
        ("pt", wintypes.POINT),
        ("fNC", wintypes.BOOL),
        ("fWide", wintypes.BOOL),
    ]


GMEM_MOVEABLE = 0x0002
GMEM_ZEROINIT = 0x0040


def copy_file_to_clipboard(filepath, image=None):
    """Copy a file path to the clipboard as CF_HDROP.

    Args:
        filepath: Absolute path to the file.
        image: Optional PIL Image to also set as CF_DIB bitmap data.

    Returns:
        True on success, False on failure.
    """
    if not HAS_CLIPBOARD:
        return False

    try:
        filepath_w = filepath + '\0\0'
        filepath_bytes = filepath_w.encode('utf-16le')

        dropfiles_size = ctypes.sizeof(DROPFILES)
        total_size = dropfiles_size + len(filepath_bytes)

        hGlobal = ctypes.windll.kernel32.GlobalAlloc(
            GMEM_MOVEABLE | GMEM_ZEROINIT, total_size)
        if not hGlobal:
            return False

        pGlobal = ctypes.windll.kernel32.GlobalLock(hGlobal)
        if not pGlobal:
            ctypes.windll.kernel32.GlobalFree(hGlobal)
            return False

        dropfiles = DROPFILES()
        dropfiles.pFiles = dropfiles_size
        dropfiles.fWide = True
        ctypes.memmove(pGlobal, ctypes.addressof(dropfiles), dropfiles_size)
        ctypes.memmove(pGlobal + dropfiles_size, filepath_bytes, len(filepath_bytes))
        ctypes.windll.kernel32.GlobalUnlock(hGlobal)

        win32clipboard.OpenClipboard()
        win32clipboard.EmptyClipboard()
        win32clipboard.SetClipboardData(win32clipboard.CF_HDROP, hGlobal)

        # Also set bitmap data if an image was provided
        if image is not None:
            output = io.BytesIO()
            image.convert('RGB').save(output, 'BMP')
            bmp_data = output.getvalue()[14:]
            output.close()
            win32clipboard.SetClipboardData(win32clipboard.CF_DIB, bmp_data)

        win32clipboard.CloseClipboard()
        return True
    except Exception:
        try:
            win32clipboard.CloseClipboard()
        except Exception:
            pass
        return False


def copy_image_to_clipboard(image):
    """Copy a PIL Image to the clipboard as CF_DIB bitmap.

    Args:
        image: PIL Image object.

    Returns:
        True on success, False on failure.
    """
    if not HAS_CLIPBOARD:
        return False

    try:
        output = io.BytesIO()
        image.convert('RGB').save(output, 'BMP')
        data = output.getvalue()[14:]
        output.close()

        win32clipboard.OpenClipboard()
        win32clipboard.EmptyClipboard()
        win32clipboard.SetClipboardData(win32clipboard.CF_DIB, data)
        win32clipboard.CloseClipboard()
        return True
    except Exception:
        try:
            win32clipboard.CloseClipboard()
        except Exception:
            pass
        return False
