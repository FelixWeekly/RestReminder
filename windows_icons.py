# SPDX-License-Identifier: GPL-3.0-only
"""Keep the Windows executable icon independent of the running window icon."""

from ctypes import wintypes
from pathlib import Path


DESKTOP_ICON = "app.ico"
TASKBAR_ICON = "taskbar.ico"
TASKBAR_PATH = str(Path(__file__).with_name(TASKBAR_ICON))
SIZES = (16, 20, 24, 30, 32, 36, 40, 48, 60, 64, 72, 80, 96, 128, 256)


def write_icons(directory, portrait, draw_taskbar):
    """Write two ICO files from a Pillow portrait and a per-size drawing function."""
    # Explorer and the taskbar can request the same size at different DPIs.
    sizes = [(size, size) for size in SIZES]
    frames = [draw_taskbar(size) for size in SIZES]
    if portrait.width != portrait.height or portrait.width < max(SIZES):
        raise ValueError("Supply a square portrait of at least 256x256 pixels")
    if [frame.size for frame in frames] != sizes:
        raise ValueError("Draw each taskbar image at the requested size")
    directory = Path(directory)
    portrait.save(directory / DESKTOP_ICON, sizes=sizes)
    frames[-1].save(directory / TASKBAR_ICON, sizes=sizes, append_images=frames[:-1])


def set_window_icon(root):
    """Use the bundled taskbar artwork for Tk's main window and its defaults."""
    root.iconbitmap(default=TASKBAR_PATH)
    root.iconbitmap(TASKBAR_PATH)


class TaskbarIcons:
    """Own the native icons returned by one window's WM_GETICON handler."""

    def __init__(self, user32):
        self.user32 = user32
        self.user32.LoadImageW.restype = wintypes.HICON
        self.handles = {}

    def get(self, kind, dpi):
        """Return a borrowed HICON, or None to let Windows use its default."""
        logical = 16 if kind == 0 else 24
        size = max(1, min(max(SIZES), (logical * dpi + 48) // 96))
        if size not in self.handles:
            # IMAGE_ICON and LR_LOADFROMFILE. Each handle belongs to this window.
            icon = self.user32.LoadImageW(None, TASKBAR_PATH, 1, size, size, 0x10)
            if not icon:
                return None
            self.handles[size] = icon
        return self.handles[size]

    def close(self):
        """Release the cached handles when the window receives WM_NCDESTROY."""
        for icon in self.handles.values():
            self.user32.DestroyIcon(wintypes.HICON(icon))
        self.handles.clear()
