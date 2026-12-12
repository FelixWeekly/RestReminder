# SPDX-License-Identifier: GPL-3.0-only
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, call

import windows_icons as icons

try:
    from PIL import Image
except ImportError:
    Image = None


class WindowsIconTests(unittest.TestCase):
    @unittest.skipIf(Image is None, "Pillow is needed to encode ICO files")
    def test_same_size_keeps_different_desktop_and_taskbar_art(self):
        portrait = Image.new("RGBA", (256, 256), "blue")

        def draw(size):
            return Image.new("RGBA", (size, size), (size - 1, 10, 20, 255))

        with tempfile.TemporaryDirectory() as folder:
            icons.write_icons(folder, portrait, draw)
            with Image.open(Path(folder) / icons.DESKTOP_ICON) as desktop, \
                    Image.open(Path(folder) / icons.TASKBAR_ICON) as taskbar:
                sizes = {(n, n) for n in icons.SIZES}
                self.assertEqual(desktop.ico.sizes(), sizes)
                self.assertEqual(taskbar.ico.sizes(), sizes)
                for size in sizes:
                    with self.subTest(size=size):
                        self.assertEqual(desktop.ico.getimage(size).getpixel((0, 0)),
                                         (0, 0, 255, 255))
                        self.assertEqual(taskbar.ico.getimage(size).tobytes(),
                                         draw(size[0]).tobytes())

    def test_tk_and_native_window_use_the_bundled_taskbar_icon(self):
        root = Mock()
        icons.set_window_icon(root)
        path = str(Path(icons.__file__).with_name("taskbar.ico"))
        self.assertEqual(root.iconbitmap.call_args_list, [call(default=path), call(path)])
        user = Mock()
        user.LoadImageW.side_effect = [10, 11]
        cache = icons.TaskbarIcons(user)
        self.assertEqual(cache.get(0, 120), 10)
        self.assertEqual(cache.get(1, 120), 11)
        self.assertEqual(cache.get(2, 120), 11)
        self.assertEqual(user.LoadImageW.call_args_list, [
            call(None, path, 1, 20, 20, 0x10),
            call(None, path, 1, 30, 30, 0x10),
        ])
        cache.close()
        cache.close()
        self.assertEqual([args[0].value for args, _ in user.DestroyIcon.call_args_list], [10, 11])

    def test_failed_load_leaves_the_default_available_and_can_retry(self):
        user = Mock()
        user.LoadImageW.side_effect = [None, 42]
        cache = icons.TaskbarIcons(user)
        self.assertIsNone(cache.get(1, 192))
        self.assertEqual(cache.get(1, 192), 42)
        cache.close()
        user.DestroyIcon.assert_called_once()
