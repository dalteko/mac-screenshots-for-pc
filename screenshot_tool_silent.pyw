import os
import sys
import tkinter as tk
from tkinter import Canvas
from PIL import Image, ImageGrab, ImageTk, ImageDraw
import keyboard
from datetime import datetime
import threading
import io

try:
    import pythoncom
    import win32clipboard
    from win32com.shell import shell, shellcon
    import win32con
    HAS_WIN32 = True
except ImportError:
    HAS_WIN32 = False


class SelectionOverlay:
    """Mac-style screenshot selection with thin crosshair lines and dimmed overlay."""

    def __init__(self, callback):
        self.callback = callback
        self.root = tk.Toplevel()
        self.root.attributes('-fullscreen', True)
        self.root.attributes('-topmost', True)
        self.root.config(cursor='cross')

        self.screenshot = ImageGrab.grab()

        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()

        # Show the screenshot as background with a dark tint overlay
        self.bg_image = self.screenshot.copy()
        enhancer = Image.new('RGBA', self.bg_image.size, (0, 0, 0, 100))
        self.bg_image = self.bg_image.convert('RGBA')
        self.bg_image = Image.alpha_composite(self.bg_image, enhancer)
        self.bg_photo = ImageTk.PhotoImage(self.bg_image)

        self.canvas = Canvas(self.root, width=screen_width, height=screen_height,
                             highlightthickness=0)
        self.canvas.pack()
        self.canvas.create_image(0, 0, anchor='nw', image=self.bg_photo)

        # Crosshair lines (thin, subtle like Mac)
        self.h_line = self.canvas.create_line(0, 0, screen_width, 0,
                                              fill='#FFFFFF', width=1, stipple='gray50')
        self.v_line = self.canvas.create_line(0, 0, 0, screen_height,
                                              fill='#FFFFFF', width=1, stipple='gray50')

        self.coord_label = self.canvas.create_text(0, 0, text='', fill='#FFFFFF',
                                                   font=('SF Pro Display', 11),
                                                   anchor='nw')

        self.start_x = None
        self.start_y = None
        self.rect_border = None
        self.clear_region = None
        self.dim_rects = []
        self.selecting = False

        self.canvas.bind('<Motion>', self.on_move)
        self.canvas.bind('<Button-1>', self.on_press)
        self.canvas.bind('<B1-Motion>', self.on_drag)
        self.canvas.bind('<ButtonRelease-1>', self.on_release)
        self.root.bind('<Escape>', lambda e: self.cancel())

    def on_move(self, event):
        if self.selecting:
            return
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        self.canvas.coords(self.h_line, 0, event.y, sw, event.y)
        self.canvas.coords(self.v_line, event.x, 0, event.x, sh)
        self.canvas.coords(self.coord_label, event.x + 15, event.y + 15)
        self.canvas.itemconfig(self.coord_label, text=f'{event.x}, {event.y}')

    def on_press(self, event):
        self.start_x = event.x
        self.start_y = event.y
        self.selecting = True
        self.canvas.itemconfigure(self.h_line, state='hidden')
        self.canvas.itemconfigure(self.v_line, state='hidden')
        self.canvas.itemconfigure(self.coord_label, state='hidden')

    def on_drag(self, event):
        if not self.selecting:
            return

        x1 = min(self.start_x, event.x)
        y1 = min(self.start_y, event.y)
        x2 = max(self.start_x, event.x)
        y2 = max(self.start_y, event.y)
        w = x2 - x1
        h = y2 - y1

        if self.rect_border:
            self.canvas.delete(self.rect_border)
        if self.clear_region:
            self.canvas.delete(self.clear_region)
        for r in self.dim_rects:
            self.canvas.delete(r)
        self.dim_rects = []

        region = self.screenshot.crop((x1, y1, x2, y2))
        self._region_photo = ImageTk.PhotoImage(region)
        self.clear_region = self.canvas.create_image(x1, y1, anchor='nw',
                                                     image=self._region_photo)

        self.rect_border = self.canvas.create_rectangle(
            x1, y1, x2, y2, outline='#CCCCCC', width=1
        )

        self.canvas.delete('size_label')
        self.canvas.create_text(x1 + w / 2, y1 - 12, text=f'{w} \u00d7 {h}',
                                fill='#FFFFFF', font=('SF Pro Display', 11),
                                tag='size_label', anchor='s')

    def on_release(self, event):
        if self.start_x is None:
            return

        x1 = min(self.start_x, event.x)
        y1 = min(self.start_y, event.y)
        x2 = max(self.start_x, event.x)
        y2 = max(self.start_y, event.y)

        if x2 - x1 > 5 and y2 - y1 > 5:
            cropped = self.screenshot.crop((x1, y1, x2, y2))
            self.root.destroy()
            self.callback(cropped)
        else:
            self.cancel()

    def cancel(self):
        self.root.destroy()


class ScreenshotPreview:
    """Mac-style floating thumbnail in the bottom-right corner."""

    THUMBNAIL_MAX_WIDTH = 160
    THUMBNAIL_PADDING = 16
    CORNER_RADIUS = 10
    SHADOW_SIZE = 4
    DISPLAY_SECONDS = 4
    MARGIN_RIGHT = 16
    MARGIN_BOTTOM = 72

    def __init__(self, image_path, image):
        self.root = tk.Toplevel()
        self.root.overrideredirect(True)
        self.root.attributes('-topmost', True)
        self.root.attributes('-alpha', 0.0)

        self.image_path = image_path
        self.original_image = image

        width, height = image.size
        scale = self.THUMBNAIL_MAX_WIDTH / width
        new_width = self.THUMBNAIL_MAX_WIDTH
        new_height = int(height * scale)
        if new_height > 300:
            new_height = 300
            scale = new_height / height
            new_width = int(width * scale)

        pad = self.THUMBNAIL_PADDING
        shadow = self.SHADOW_SIZE
        canvas_w = new_width + pad * 2 + shadow
        canvas_h = new_height + pad * 2 + shadow

        self.preview_image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        composite = Image.new('RGBA', (canvas_w, canvas_h), (0, 0, 0, 0))

        shadow_img = Image.new('RGBA', (new_width + shadow * 2, new_height + shadow * 2), (0, 0, 0, 0))
        shadow_draw = ImageDraw.Draw(shadow_img)
        shadow_draw.rounded_rectangle(
            [(0, 0), (new_width + shadow * 2 - 1, new_height + shadow * 2 - 1)],
            radius=self.CORNER_RADIUS + 2, fill=(0, 0, 0, 80)
        )
        composite.paste(shadow_img, (pad - shadow + shadow, pad - shadow + shadow), shadow_img)

        rounded = self._round_image(self.preview_image, self.CORNER_RADIUS)
        composite.paste(rounded, (pad, pad), rounded)

        self.photo = ImageTk.PhotoImage(composite)

        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        self.target_x = screen_w - canvas_w - self.MARGIN_RIGHT
        self.target_y = screen_h - canvas_h - self.MARGIN_BOTTOM

        start_x = screen_w + 10
        self.root.geometry(f'{canvas_w}x{canvas_h}+{start_x}+{self.target_y}')

        self.root.wm_attributes('-transparentcolor', '#010101')

        self.canvas = Canvas(self.root, width=canvas_w, height=canvas_h,
                             highlightthickness=0, bg='#010101')
        self.canvas.pack()
        self.canvas.create_image(0, 0, anchor='nw', image=self.photo)

        self.drag_start_x = 0
        self.drag_start_y = 0
        self.window_start_x = 0
        self.is_dragging = False
        self.drag_distance = 0
        self.drag_initiated = False

        self.canvas.bind('<Button-1>', self.on_click)
        self.canvas.bind('<B1-Motion>', self.on_motion)
        self.canvas.bind('<ButtonRelease-1>', self.on_release)
        self.canvas.bind('<Double-Button-1>', self.open_image)
        self.root.bind('<Escape>', lambda e: self.close())

        self._slide_in(screen_w + 10)
        self.dismiss_timer = self.root.after(self.DISPLAY_SECONDS * 1000, self._slide_out)

    def _round_image(self, image, radius):
        mask = Image.new('L', image.size, 0)
        draw = ImageDraw.Draw(mask)
        draw.rounded_rectangle([(0, 0), image.size], radius=radius, fill=255)
        output = Image.new('RGBA', image.size, (0, 0, 0, 0))
        output.paste(image.convert('RGBA'), (0, 0))
        output.putalpha(mask)
        return output

    def _slide_in(self, current_x):
        if not self.root.winfo_exists():
            return
        self.root.attributes('-alpha', 1.0)
        distance = current_x - self.target_x
        if distance <= 1:
            self.root.geometry(f'+{self.target_x}+{self.target_y}')
            return
        step = max(1, int(distance * 0.25))
        new_x = current_x - step
        self.root.geometry(f'+{new_x}+{self.target_y}')
        self.root.after(12, lambda: self._slide_in(new_x))

    def _slide_out(self):
        if not self.root.winfo_exists():
            return
        current_x = self.root.winfo_x()
        screen_w = self.root.winfo_screenwidth()
        if current_x > screen_w:
            self.close()
            return
        step = max(8, int((screen_w - current_x) * 0.15))
        new_x = current_x + step
        self.root.geometry(f'+{new_x}+{self.root.winfo_y()}')
        self.root.after(12, self._slide_out)

    def copy_to_clipboard(self):
        if not HAS_WIN32:
            return
        try:
            output = io.BytesIO()
            self.original_image.convert('RGB').save(output, 'BMP')
            data = output.getvalue()[14:]
            output.close()
            win32clipboard.OpenClipboard()
            win32clipboard.EmptyClipboard()
            win32clipboard.SetClipboardData(win32clipboard.CF_DIB, data)
            win32clipboard.CloseClipboard()
        except Exception:
            pass

    def _copy_file_to_clipboard(self):
        """Put the screenshot file on the clipboard as CF_HDROP so it can be
        pasted/dragged into apps like Google Docs, Claude, Slack, etc."""
        if not HAS_WIN32:
            return
        try:
            import ctypes
            from ctypes import wintypes

            filepath = os.path.abspath(self.image_path)
            filepath_w = filepath + '\0\0'
            filepath_bytes = filepath_w.encode('utf-16le')

            class DROPFILES(ctypes.Structure):
                _fields_ = [
                    ("pFiles", wintypes.DWORD),
                    ("pt", wintypes.POINT),
                    ("fNC", wintypes.BOOL),
                    ("fWide", wintypes.BOOL),
                ]

            dropfiles_size = ctypes.sizeof(DROPFILES)
            total_size = dropfiles_size + len(filepath_bytes)

            GMEM_MOVEABLE = 0x0002
            GMEM_ZEROINIT = 0x0040

            hGlobal = ctypes.windll.kernel32.GlobalAlloc(
                GMEM_MOVEABLE | GMEM_ZEROINIT, total_size)
            pGlobal = ctypes.windll.kernel32.GlobalLock(hGlobal)

            dropfiles = DROPFILES()
            dropfiles.pFiles = dropfiles_size
            dropfiles.fWide = True
            ctypes.memmove(pGlobal, ctypes.addressof(dropfiles), dropfiles_size)
            ctypes.memmove(pGlobal + dropfiles_size, filepath_bytes, len(filepath_bytes))
            ctypes.windll.kernel32.GlobalUnlock(hGlobal)

            win32clipboard.OpenClipboard()
            win32clipboard.EmptyClipboard()
            win32clipboard.SetClipboardData(win32clipboard.CF_HDROP, hGlobal)
            output = io.BytesIO()
            self.original_image.convert('RGB').save(output, 'BMP')
            bmp_data = output.getvalue()[14:]
            output.close()
            win32clipboard.SetClipboardData(win32clipboard.CF_DIB, bmp_data)
            win32clipboard.CloseClipboard()
        except Exception:
            self.copy_to_clipboard()

    def on_click(self, event):
        self.drag_start_x = event.x_root
        self.drag_start_y = event.y_root
        self.window_start_x = self.root.winfo_x()
        self.is_dragging = False
        self.drag_distance = 0
        self.drag_initiated = False
        if self.dismiss_timer:
            self.root.after_cancel(self.dismiss_timer)

    def on_motion(self, event):
        dx = event.x_root - self.drag_start_x
        dy = event.y_root - self.drag_start_y
        self.drag_distance = (dx ** 2 + dy ** 2) ** 0.5

        if self.drag_distance > 10:
            self.is_dragging = True

            if self.drag_distance > 40 and not self.drag_initiated:
                self.drag_initiated = True
                self._copy_file_to_clipboard()

            new_x = self.root.winfo_x() + (event.x_root - self._last_x if hasattr(self, '_last_x') else 0)
            new_y = self.root.winfo_y() + (event.y_root - self._last_y if hasattr(self, '_last_y') else 0)
            self.root.geometry(f'+{new_x}+{new_y}')

        self._last_x = event.x_root
        self._last_y = event.y_root

    def on_release(self, event):
        if not self.is_dragging:
            self.copy_to_clipboard()
            self.root.attributes('-alpha', 0.5)
            self.root.after(100, lambda: self.root.attributes('-alpha', 1.0)
                            if self.root.winfo_exists() else None)

        dx = event.x_root - self.drag_start_x
        if dx > 100:
            self._slide_out()
            return

        self.dismiss_timer = self.root.after(self.DISPLAY_SECONDS * 1000, self._slide_out)
        self.is_dragging = False

    def open_image(self, event):
        os.startfile(self.image_path)
        self.close()

    def close(self):
        if self.root.winfo_exists():
            self.root.destroy()


class ScreenshotTool:
    def __init__(self):
        pictures_folder = os.path.join(os.path.expanduser('~'), 'Pictures')
        self.screenshots_folder = os.path.join(pictures_folder, 'Screenshots')

        if not os.path.exists(self.screenshots_folder):
            os.makedirs(self.screenshots_folder)

        self.root = tk.Tk()
        self.root.withdraw()

        # Ctrl+Shift+S for screenshot (not Ctrl+S which conflicts with Save)
        keyboard.add_hotkey('ctrl+shift+s', self.take_screenshot)
        keyboard.add_hotkey('ctrl+q', self.quit_app)

    def take_screenshot(self):
        threading.Timer(0.1, self._show_selection).start()

    def _show_selection(self):
        self.root.after(0, lambda: SelectionOverlay(self._save_screenshot))

    def _save_screenshot(self, image):
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"Screenshot_{timestamp}.png"
        filepath = os.path.join(self.screenshots_folder, filename)

        image.save(filepath)

        # Auto-copy to clipboard
        if HAS_WIN32:
            try:
                output = io.BytesIO()
                image.convert('RGB').save(output, 'BMP')
                data = output.getvalue()[14:]
                output.close()
                win32clipboard.OpenClipboard()
                win32clipboard.EmptyClipboard()
                win32clipboard.SetClipboardData(win32clipboard.CF_DIB, data)
                win32clipboard.CloseClipboard()
            except Exception:
                pass

        self.root.after(0, lambda: ScreenshotPreview(filepath, image))

    def quit_app(self):
        self.root.quit()
        sys.exit(0)

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = ScreenshotTool()
    app.run()
