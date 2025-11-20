import subprocess, importlib, traceback, sys

def install_module(module_name):
    print(f"Installing {module_name}")
    p = subprocess.Popen(
       [sys.executable, "-m", "pip", "install", module_name],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    p.communicate()

modules = [
    ["Crypto", "pycryptodome"],
    ["progress", "progress"],
    ["requests", "requests"],
    ["emoji", "emoji==1.7"],
    ["ffmpeg","ffmpeg-python"],
    ["numpy", "numpy==1.26.4"],
    ["cv2", "opencv-python"],
    ["faker", "faker"],
    ["PIL", "pillow"],
    ["flet", "flet==0.24.1"],
    ["flet_contrib", "flet-contrib==2024.3.6"],
    ["Crypto", "pycryptodome"],
    ["progress", "progress"],
    ["playwright", "playwright"],
    ["tempmail", "tempmail-python"],
    ["tqdm", "tqdm"],
    ["zendriver", "zendriver"],
    ["hwid", "hwid"],
    ["cloudscraper", "cloudscraper"],
    ["curl_cffi", "curl-cffi"],
]

print("Check/Install dependencies...")
for module in modules:
    try:
        importlib.import_module(module[0])
    except ImportError:
        install_module(module[1])

import os, multiprocessing, time, random, string, json, base64, re, sys, requests, colorama, math, platform, hashlib, subprocess, tempfile, shutil, ctypes, threading, datetime, urllib.parse, urllib.request, binascii, settings, image_unique, base64, inspect
import flet as ft
from PIL import Image
from Crypto import Random
from Crypto.Cipher import AES
from pathlib import Path

from flet_contrib.color_picker.src.hue_slider import HueSlider
from flet_contrib.color_picker.src.utils import *

COLOR_MATRIX_WIDTH = 340
CIRCLE_SIZE = 20

class ColorPicker(ft.Column):
    def __init__(self, color="#000000", width=COLOR_MATRIX_WIDTH, on_change=None):
        super().__init__()
        self.tight = True
        self.width = width
        self.__color = color
        self.color_field = ft.TextField(value=self.color, on_change=self.color_text_change)
        self.hue_slider = HueSlider(
            on_change_hue=self.update_color_picker_on_hue_change,
            hue=hex2hsv(self.color)[0],
        )
        self.on_change = on_change
        self.generate_color_map()
        self.generate_selected_color_view()

    # color
    @property
    def color(self):
        return self.__color

    @color.setter
    def color(self, value):
        self.__color = value

    def before_update(self):
        super().before_update()
        # called every time on self.update()
        self.hue_slider.hue = hex2hsv(self.color)[0]
        self.update_circle_position()
        self.update_color_map()
        self.update_selected_color_view_values()

    def color_text_change(self, e):
        try:
            self.color = e.control.value
            self.update()

            if self.on_change is not None:
                self.on_change(self.color)
        except Exception as e:
            pass

    def update_circle_position(self):
        hsv_color = hex2hsv(self.color)
        self.thumb.left = hsv_color[1] * self.color_map.width  # s * width
        self.thumb.top = (1 - hsv_color[2]) * self.color_map.height  # (1-v)*height

    def find_color(self, x, y):
        h = self.hue_slider.hue
        s = x / self.color_map.width
        v = (self.color_map.height - y) / self.color_map.height
        self.color = rgb2hex(colorsys.hsv_to_rgb(h, s, v))

    def generate_selected_color_view(self):
        rgb = hex2rgb(self.color)

        def on_hex_submit(e):
            self.color = e.control.value
            self.update()

        def __on_rgb_submit():
            rgb = (
                int(self.r.value) / 255,
                int(self.g.value) / 255,
                int(self.b.value) / 255,
            )
            self.color = rgb2hex(rgb)

        def on_rgb_submit(e):
            __on_rgb_submit()
            self.update()

        self.hex = ft.TextField(
            label="Hex",
            text_size=12,
            value=self.__color,
            height=40,
            width=90,
            on_submit=on_hex_submit,
            on_blur=on_hex_submit,
        )
        self.r = ft.TextField(
            label="R",
            height=40,
            width=55,
            value=rgb[0],
            text_size=12,
            on_submit=on_rgb_submit,
            on_blur=on_rgb_submit,
        )
        self.g = ft.TextField(
            label="G",
            height=40,
            width=55,
            value=rgb[1],
            text_size=12,
            on_submit=on_rgb_submit,
            on_blur=on_rgb_submit,
        )
        self.b = ft.TextField(
            label="B",
            height=40,
            width=55,
            value=rgb[2],
            text_size=12,
            on_submit=on_rgb_submit,
            on_blur=on_rgb_submit,
        )
        self.selected_color_view = ft.Column(
            spacing=20,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_AROUND,
                    controls=[
                        ft.Container(
                            width=30, height=30, border_radius=30, bgcolor=self.__color
                        ),
                        self.hue_slider,
                    ],
                ),
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_AROUND,
                    controls=[
                        # self.hex,
                        # self.r,
                        # self.g,
                        # self.b,
                    ],
                ),
            ],
        )

        self.controls.append(ft.Column([
            self.color_field,
            self.selected_color_view,
        ]))

    def update_selected_color_view_values(self):
        rgb = hex2rgb(self.color)
        self.selected_color_view.controls[0].controls[
            0
        ].bgcolor = self.color  # Colored circle
        self.hex.value = self.__color  # Hex
        self.r.value = rgb[0]  # R
        self.g.value = rgb[1]  # G
        self.b.value = rgb[2]  # B
        self.thumb.bgcolor = self.color  # Color matrix circle

    def generate_color_map(self):
        def __move_circle(x, y):
            self.thumb.top = max(
                0,
                min(
                    y - CIRCLE_SIZE / 2,
                    self.color_map.height,
                ),
            )
            self.thumb.left = max(
                0,
                min(
                    x - CIRCLE_SIZE / 2,
                    self.color_map.width,
                ),
            )
            self.find_color(x=self.thumb.left, y=self.thumb.top)
            self.update_selected_color_view_values()

        def on_pan_update(e: ft.DragStartEvent):
            __move_circle(x=e.local_x, y=e.local_y)
            self.selected_color_view.update()
            self.thumb.update()
            
            if self.on_change is not None:
                self.color_field.value = self.color
                self.color_field.update()
                self.on_change(self.color)

        self.color_map_container = ft.GestureDetector(
            content=ft.Stack(
                width=self.width,
                height=int(self.width * 3 / 5),
            ),
            on_pan_start=on_pan_update,
            on_pan_update=on_pan_update,
        )

        saturation_container = ft.Container(
            gradient=ft.LinearGradient(
                begin=ft.alignment.center_left,
                end=ft.alignment.center_right,
                colors=[ft.colors.WHITE, ft.colors.RED],
            ),
            width=self.color_map_container.content.width - CIRCLE_SIZE,
            height=self.color_map_container.content.height - CIRCLE_SIZE,
            border_radius=5,
        )

        self.color_map = ft.ShaderMask(
            top=CIRCLE_SIZE / 2,
            left=CIRCLE_SIZE / 2,
            content=saturation_container,
            blend_mode=ft.BlendMode.MULTIPLY,
            shader=ft.LinearGradient(
                begin=ft.alignment.top_center,
                end=ft.alignment.bottom_center,
                colors=[ft.colors.WHITE, ft.colors.BLACK],
            ),
            border_radius=5,
            width=saturation_container.width,
            height=saturation_container.height,
        )

        self.thumb = ft.Container(
            width=CIRCLE_SIZE,
            height=CIRCLE_SIZE,
            border_radius=CIRCLE_SIZE,
            border=ft.border.all(width=2, color="white"),
        )

        self.color_map_container.content.controls.append(self.color_map)
        self.color_map_container.content.controls.append(self.thumb)
        self.controls.append(self.color_map_container)

    def update_color_map(self):
        h = self.hue_slider.hue
        s = hex2hsv(self.color)[1]
        v = hex2hsv(self.color)[2]
        container_gradient_colors = [
            rgb2hex(colorsys.hsv_to_rgb(h, 0, 1)),
            rgb2hex(colorsys.hsv_to_rgb(h, 1, 1)),
        ]

        self.color_map.content.gradient.colors = container_gradient_colors

        self.color = rgb2hex(colorsys.hsv_to_rgb(h, s, v))

    def update_color_picker_on_hue_change(self):
        self.update_color_map()
        self.update_selected_color_view_values()
        self.selected_color_view.update()
        self.color_map_container.update()

        if self.on_change is not None:
            self.color_field.value = self.color
            self.color_field.update()
            self.on_change(self.color)

PATH = Path("C:/BelfortUniq")
if platform.system() in ["Darwin"]:
    PATH = Path.home() / "BelfortUniq"

WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 853
CURRENT_PANEL_SIZE = 80
SELECTED_MENU = 0

os.environ["FLET_WS_MAX_MESSAGE_SIZE"] = "8000000"

def rotate_around_center(x, y, cx, cy, angle_degrees):
    angle_radians = math.radians(angle_degrees)
    x -= cx
    y -= cy
    cos_theta = math.cos(angle_radians)
    sin_theta = math.sin(angle_radians)
    rx = x * cos_theta - y * sin_theta
    ry = x * sin_theta + y * cos_theta
    return rx + cx, ry + cy

def rotate_around_center_of_object(obj, cx, cy, angle):
    ox = obj.left + obj.width / 2
    oy = obj.top + obj.height / 2
    rx, ry = rotate_around_center(ox, oy, cx, cy, angle)
    obj.left = rx - obj.width / 2
    obj.top = ry - obj.height / 2

def open_file(f):
    if platform.system() == "Windows":
        os.startfile(f)
    else:
        subprocess.call(["open", f])

def main_container(page: ft.Page):
    
    def checkbox(label, key, element = [], default=False):
        def change(e):
            # setattr(settings, key, e.control.value)
            settings.SETTINGS[key] = e.control.value
            settings.save()

            el.height = None if settings.SETTINGS.get(key, default) else 0
            el.update()

        def random_slider_change(e):
            settings.SETTINGS[key + "_random_chance"] = e.control.value
            settings.save()

        def random_toggle_change(e):
            settings.SETTINGS[key + "_random_toggle"] = not settings.SETTINGS.get(key + "_random_toggle", False)
            settings.save()
            random_toggle.icon = ft.icons.SHUFFLE_OUTLINED if not settings.SETTINGS.get(key + "_random_toggle", False) else ft.icons.SHUFFLE_ON_OUTLINED
            random_toggle.update()
            random_slider.visible = settings.SETTINGS.get(key + "_random_toggle", False)
            random_slider.update()

        el = ft.Column(element, height=None if settings.SETTINGS.get(key, default) else 0, animate_size=ft.Animation(200, ft.AnimationCurve.EASE_IN_OUT))
        random_slider = ft.Slider(value=settings.SETTINGS.get(key + "_random_chance", 100), label="Случайный шанс - {value}%", min=0, max=100, on_change=random_slider_change, divisions=100, round=0, active_color="#4B1399", visible=settings.SETTINGS.get(key + "_random_toggle", False), thumb_color="#4B1399")
        random_toggle = ft.IconButton(ft.icons.SHUFFLE_OUTLINED if not settings.SETTINGS.get(key + "_random_toggle", False) else ft.icons.SHUFFLE_ON_OUTLINED, ft.colors.WHITE, 20, on_click=random_toggle_change)
        random_slider_row = ft.Row([
            random_toggle,
            random_slider
        ])

        return ft.Column([
            ft.Row([
                ft.Checkbox(label, on_change=change, value=settings.SETTINGS.get(key, default), border_side={ft.ControlState.DEFAULT: ft.BorderSide(1, "#80FFFFFF"), ft.ControlState.SELECTED: ft.BorderSide(0, ft.colors.TRANSPARENT)}, check_color=ft.colors.WHITE, label_style=ft.TextStyle(color=ft.colors.WHITE), active_color="#4B1399", shape=ft.RoundedRectangleBorder(6)),
                random_slider_row
            ]),
            el
        ], spacing=0)
    
    def dropdown(label, key, options, elements, default):
        def change(e):
            # setattr(settings, key, e.control.value)
            settings.SETTINGS[key] = e.control.value
            settings.save()

            els.controls = elements.get(settings.SETTINGS.get(key, default), [])
            els.update()

        els = ft.Column(elements.get(settings.SETTINGS.get(key, default), []))

        return ft.Column([
            ft.Dropdown(label=label, label_style=ft.TextStyle(color=ft.colors.WHITE), value=settings.SETTINGS.get(key, default), options=[ft.dropdown.Option(v) for v in options], on_change=change, bgcolor="#17171B", border_radius=10, focused_border_color=ft.colors.TRANSPARENT, border_color=ft.colors.TRANSPARENT),
            els
        ])
    
    def slider(label: str, key, round_val = 0, default = 0, min = 0, max = 1):
        def change(e):
            # setattr(settings, key, int(e.control.value) if round_val == 0 else round(e.control.value, round_val))
            settings.SETTINGS[key] = int(e.control.value) if round_val == 0 else round(e.control.value, round_val)
            settings.save()

            t.value = label.replace("{val}", str(int(settings.SETTINGS.get(key, default)) if round_val == 0 else round(settings.SETTINGS.get(key, default), round_val)))
            t.update()

        t = ft.Text(label.replace("{val}", str(int(settings.SETTINGS.get(key, default)) if round_val == 0 else round(settings.SETTINGS.get(key, default), round_val))), color=ft.colors.WHITE)
        return ft.Column([
            t,
            ft.Slider(value=settings.SETTINGS.get(key, default), on_change=change, min=min, max=max, width=700, round=round_val, active_color="#4B1399", thumb_color="#4B1399")
        ], spacing=0)
    
    def rangeslider(label: str, key, round_val = 0, default = 0, min = 0, max = 1, start = "", end = ""):
        def change(e):
            # setattr(settings, key + start, int(e.control.start_value) if round_val == 0 else round(e.control.start_value, round_val))
            # setattr(settings, key + end, int(e.control.end_value) if round_val == 0 else round(e.control.end_value, round_val))
            settings.SETTINGS[key + start] = int(e.control.start_value) if round_val == 0 else round(e.control.start_value, round_val)
            settings.SETTINGS[key + end] = int(e.control.end_value) if round_val == 0 else round(e.control.end_value, round_val)
            settings.save()

            t.value = label.replace("{start}", str(int(settings.SETTINGS.get(key + start, default)) if round_val == 0 else round(settings.SETTINGS.get(key + start, default), round_val))).replace("{end}", str(int(settings.SETTINGS.get(key + end, default)) if round_val == 0 else round(settings.SETTINGS.get(key + end, default), round_val)))
            t.update()

        def reset(e):
            # setattr(settings, key + start, default)
            # setattr(settings, key + end, default)
            settings.SETTINGS[key + start] = default
            settings.SETTINGS[key + end] = default
            settings.save()

            slider.start_value = default
            slider.end_value = default
            slider.update()

            t.value = label.replace("{start}", str(int(settings.SETTINGS.get(key + start, default)) if round_val == 0 else round(settings.SETTINGS.get(key + start, default), round_val))).replace("{end}", str(int(settings.SETTINGS.get(key + end, default)) if round_val == 0 else round(settings.SETTINGS.get(key + end, default), round_val)))
            t.update()

        t = ft.Text(label.replace("{start}", str(int(settings.SETTINGS.get(key + start, default)) if round_val == 0 else round(settings.SETTINGS.get(key + start, default), round_val))).replace("{end}", str(int(settings.SETTINGS.get(key + end, default)) if round_val == 0 else round(settings.SETTINGS.get(key + end, default), round_val))), color=ft.colors.WHITE)
        slider = ft.RangeSlider(start_value=settings.SETTINGS.get(key + start, default), end_value=settings.SETTINGS.get(key + end, default), on_change=change, min=min, max=max, width=700, round=round_val, active_color="#4B1399")
        return ft.Column([
            ft.Row([
                t,
                ft.IconButton(ft.icons.REFRESH_OUTLINED, ft.colors.WHITE, 20, on_click=reset)
            ], vertical_alignment=ft.CrossAxisAlignment.CENTER),
            slider
        ], spacing=0)
    
    def textfield(label: str, key, default = ""):
        def change(e):
            # setattr(settings, key, e.control.value)
            settings.SETTINGS[key] = e.control.value
            settings.save()

        return ft.TextField(hint_text=label, on_change=change, bgcolor="#05FFFFFF", border_radius=10, focused_border_color=ft.colors.TRANSPARENT, value=settings.SETTINGS.get(key, default), border_color=ft.colors.TRANSPARENT, cursor_color="#4B1399")

    def file_picker(key: str = "creo_path", width: int = 100, height: int = 100, max_count: int = 5, unique = False, on_change = None, allowed_extensions = (".jpg", ".png", ".jpeg", ".bmp", ".webp", ".mp4", ".mov", ".mkv", ".wmv", ".flv")):
        def result_files(e: ft.FilePickerResultEvent):
            if unique:
                if e.path is None: return

                # setattr(settings, key, e.path)
                settings.SETTINGS[key] = e.path
            else:
                if e.files is None: return

                settings.SETTINGS["photoPath"] = [file.path for file in e.files]
            settings.save()

            files.controls = generate_files()
            files.update()

            if on_change is not None:
                on_change()

        def remove_file(e):
            if unique:
                # setattr(settings, key, "")
                settings.SETTINGS[key] = ""
            else:
                settings.SETTINGS["photoPath"] = []
            settings.save()

            files.controls = generate_files()
            files.update()

        def add_file(e):

            file_picker = ft.FilePicker(on_result=result_files)
            page.overlay.append(file_picker)
            page.update()

            if unique:
                file_picker.get_directory_path({"audio_music_path": "Выберите папку с музыкой", "grid_mask_folder": "Выберите папку с масками", "draw_text_font": "Выберите папку с шрифтами"}.get(key, "Выберите папку с фонами"))
            else:
                file_picker.pick_files("Выберите крео", allow_multiple=True)

        def generate_files():
            if unique and not os.path.exists(settings.SETTINGS.get(key, "")):
                return []

            elements = []
            i = 0
            for file in (settings.SETTINGS.get("photoPath", []) if not unique else os.listdir(settings.SETTINGS.get(key, ""))):
                if unique:
                    file = os.path.join(settings.SETTINGS.get(key, ""), file)
                    if not os.path.isfile(file): continue

                if not os.path.exists(file): continue

                if i >= max_count: break
                if not file.lower().endswith(allowed_extensions): continue
                if file.lower().endswith((".jpg", ".png", ".jpeg", ".bmp", ".webp")):
                    i += 1
                    with open(file, "rb") as f:
                        elements.append(ft.GestureDetector(
                            ft.Container(ft.Image(src_base64=base64.b64encode(f.read()).decode(), fit=ft.ImageFit.COVER, width=width, height=height), width=width, height=height, bgcolor="#05FFFFFF", border_radius=10),
                            mouse_cursor=ft.MouseCursor.CLICK,
                            on_tap=lambda e, f=file: open_file(f)
                        ))
                else:
                    i += 1
                    elements.append(ft.GestureDetector(
                        ft.Container(ft.Text(file.split(".")[-1].upper(), size=20, weight=ft.FontWeight.W_500), width=width, height=height, bgcolor="#05FFFFFF", border_radius=10, alignment=ft.alignment.center),
                        mouse_cursor=ft.MouseCursor.CLICK,
                        on_tap=lambda e, f=file: open_file(f)
                    ))

            return elements

        files = ft.Row(generate_files())

        el = ft.Row([
            files,
            ft.GestureDetector(
                ft.Container(ft.Icon(ft.icons.UPLOAD_FILE, ft.colors.WHITE, 30), width=width, height=height, bgcolor="#05FFFFFF", border_radius=10),
                on_tap=add_file,
                mouse_cursor=ft.MouseCursor.CLICK
            ),
            ft.GestureDetector(
                ft.Container(ft.Icon(ft.icons.DELETE, ft.colors.WHITE, 30), width=width, height=height, bgcolor="#05FFFFFF", border_radius=10),
                on_tap=remove_file,
                mouse_cursor=ft.MouseCursor.CLICK
            )
        ])

        return el

    def generate_uniq_content():
        is_photo = True
        if len(settings.SETTINGS.get("photoPath", [])) > 0:
            if settings.SETTINGS.get("photoPath", [])[0].lower().endswith((".mp4", ".mov", ".mkv", ".wmv", ".flv")):
                is_photo = False

        def set_chromokey_color(e):
            # setattr(settings, "chromokey_color", e)
            settings.SETTINGS["chromokey_color"] = e
            settings.save()

        return [
            checkbox("Ставить фон", "apply_background", [
                slider("Размер фона - {val}x", "background_scale", 2, 1, 0, 2),
                file_picker("bg_images_folder", 50, 50, 5, True),
                checkbox("Удалять использованные фоны", "remove_used_bg"),
                checkbox("Размытые фона", "background_blur", [
                    slider("Размытые фона - {val}", "background_blur_value", 2, 0, 0, 5)
                ]),
                checkbox("Генерировать фон (ИИ)", "ai_generation", [
                    textfield("Введите prompt", "prompt"),
                    textfield("Введите negative prompt", "negative_prompt"),
                    dropdown("Формат изображения", "shape", ["landscape", "portrait", "square"], {}, "portrait")
                ]),
                checkbox("Генерировать фон", "generate_background"),
                checkbox("Рандомное положение", "random_position"),
                checkbox("Отзеркалить по X", "mirror_x"),
                checkbox("Отзеркалить по Y", "mirror_y"),
            ]),
            checkbox("Размытые изображения", "image_blur", [
                slider("Размытые изображения - {val}", "image_blur_value", 2, 0, 0, 5)
            ]),
            checkbox("Добавить снег", "snow", [
                slider("Количество снега - {val}", "snow_count", 0, 1, 1, 500),
                rangeslider("Размер снега - [{start}, {end}]", "snow_size", 0, 1, 1, 100, "_min", "_max"),
            ]),
            checkbox("Закругление фото", "rounded_border", [
                slider("Радиус - {val}", "border_radius", 0, 1, 1, 100),
            ]),
            checkbox("Добавить шум", "noise_enabled", [
                slider("Интенсивность шума - {val}", "noise_intensity", 2, 0, 0, 1),
                checkbox("Шум для фона", "noise_all")
            ]),
            checkbox("Добавить линии", "draw_lines", [
                slider("Толщина линий - {val}", "line_thickness", 0, 1, 0, 20),
                slider("Размер линий - {val}", "line_width", 0, 1, 0, 20),
            ]),
            checkbox("Добавить эмодзи", "emoji", [
                slider("Количество эмодзи - {val}", "emoji_count", 0, 1, 1, 100),
                slider("Масштаб эмодзи - {val}", "emoji_scale_factor", 1, 1, 0, 10),
                slider("Непрозрачность эмодзи - {val}", "emoji_opacity", 2, 1, 0, 1),
            ]),
            checkbox("Пиксели", "enable_pixel", [
                slider("Размер пикселей - {val}", "pixel_size", 0, 1, 1, 100),
                rangeslider("Прозрачность пикселей - [{start}, {end}]", "pixel_opacity", 2, 0.2, 0, 1, "_min", "_max"),
            ]),
            rangeslider("Поворот изображения - [{start}, {end}]", "rotate_angle", 0, 0, -90, 90, "_min", "_max"),
            checkbox("Коррекция цвета", "color_correction"),
            checkbox("Случайный размер", "random_size"),
            slider("Непрозрачность изображения - {val}", "image_opacity", 2, 1, 0, 1),
            slider("Качество изображения - {val}%", "quality", 0, 100, 1, 100),
            slider("Итоговый размер файла - {val}%", "final_image_size", 0, 100, 1, 100),
        ] if is_photo else [
            checkbox("Ставить фон", "apply_background", [
                file_picker("bg_images_folder", 50, 50, 5, True),
                checkbox("Удалять использованные фоны", "remove_used_bg"),
                checkbox("Нарезка фона", "clip"),
                checkbox("Изменять громкость фона", "background_audio_volume", [
                    rangeslider("Громкость фона - [{start}x; {end}x]", "background_audio_volume", 2, 1, 0, 2, "_min", "_max"),
                ]),
                checkbox("Размытые фона", "background_blur", [
                    slider("Размытые фона - {val}", "background_blur_value", 2, 0, 0, 5)
                ]),
                checkbox("Генерировать фон (ИИ)", "ai_generation", [
                    textfield("Введите prompt", "prompt"),
                    textfield("Введите negative prompt", "negative_prompt"),
                    dropdown("Формат изображения", "shape", ["landscape", "portrait", "square"], {}, "portrait")
                ]),

                dropdown("Расположение видео", "video_position", ["По центру", "Сверху", "Снизу", "Слева", "Справо"], {
                    "По центру": [
                        slider("Размер фона Слева - {val}", "background_size_left", 0, 100, 0, 1000),
                        slider("Размер фона Справо - {val}", "background_size_right", 0, 100, 0, 1000),
                        slider("Размер фона Сверху - {val}", "background_size_top", 0, 100, 0, 1000),
                        slider("Размер фона Снизу - {val}", "background_size_bottom", 0, 100, 0, 1000),
                        checkbox("Рандомное положение", "random_position"),

                        checkbox("Движение по X", "move_x", [
                            slider("Скорость по X - {val}", "speed_x", 2, 1, 0.1, 4),
                            slider("Колебание по X - {val}", "oscillations_x", 0, 1, 1, 16),
                        ]),
                        checkbox("Движение по Y", "move_y", [
                            slider("Скорость по Y - {val}", "speed_y", 2, 1, 0.1, 4),
                            slider("Колебание по Y - {val}", "oscillations_y", 0, 1, 1, 16),
                        ]),
                    ]
                }, "По центру"),

                checkbox("Закругление видео", "rounded_border", [
                    slider("Радиус - {val}", "border_radius", 0, 1, 1, 100),
                ]),
                checkbox("Добавить границы", "border", [
                    slider("Размер границы - {val}", "border_size", 0, 1, 1, 200),
                ]),
                checkbox("Сделать видео 9:16", "is_9_16", []),
                checkbox("Chroma Key", "chromokey", [
                    ColorPicker(width=450, color="#000000" if "#" not in settings.SETTINGS.get("chromokey_color", "#000000") else settings.SETTINGS.get("chromokey_color", "#000000"), on_change=set_chromokey_color),
                    slider("Сходство - {val}", "chromokey_similarity", 2, 0.1, 0, 1),
                    slider("Смешивание - {val}", "chromokey_blend", 2, 0, 0, 1),
                ])
            ]),
            dropdown("Качество видео", "video_quality", ["480p", "720p", "1080p", "Не изменять"], {}, "Не изменять"),
            checkbox("Плавное появление", "smooth_appear", [
                slider("Начало - {val} сек", "smooth_appear_st", 2, 0, 0, 20),
                slider("Длительность - {val} сек", "smooth_appear_dur", 2, 0, 0, 20),
            ]),
            checkbox("Добавить шум", "noise_enabled", [
                slider("Интенсивность шума - {val}", "noise_intensity", 2, 0.5, 0, 1),
                checkbox("Динамический шум", "dynamic_noise")
            ]),
            checkbox("Добавить линии", "draw_lines", [
                slider("Толщина линий - {val}", "line_thickness", 0, 1, 0, 20),
                slider("Размер линий - {val}", "line_width", 0, 1, 0, 20),
            ]),
            checkbox("Добавить эмодзи", "emoji", [
                slider("Количество эмодзи - {val}", "emoji_count", 0, 1, 1, 100),
                slider("Масштаб эмодзи - {val}", "emoji_scale_factor", 1, 1, 0, 10),
                slider("Непрозрачность эмодзи - {val}", "emoji_opacity", 2, 1, 0, 1),
            ]),
            checkbox("Пиксели", "enable_pixel", [
                slider("Размер пикселей - {val}", "pixel_size", 0, 1, 1, 100),
                rangeslider("Прозрачность пикселей - [{start}, {end}]", "pixel_opacity", 2, 0.2, 0, 1, "_min", "_max"),
            ]),
            slider("Непрозрачность видео - {val}", "image_opacity", 2, 1, 0, 1),
            checkbox("Отзеркалить по X", "mirror_x"),
            checkbox("Отзеркалить по Y", "mirror_y"),
            checkbox("Эффект масштабирования", "zoom"),
            checkbox("Добавить сетку", "grid_mask", [
                file_picker("grid_mask_folder", 50, 50, 5, True),
                rangeslider("Скорость - [{start}, {end}]", "grid_mask_speed", 2, 1, 0.1, 1, "_min", "_max"),
                rangeslider("Масштаб - [{start}, {end}]", "grid_mask_scale", 4, 1, 0.001, 0.005, "_min", "_max"),
            ]),
            checkbox("Частицы", "particle", [
                slider("Размер частиц - {val}", "particle_size", 0, 100, 0, 300),
                slider("Количество частиц - {val}", "particle_count", 0, 1, 1, 30),
            ]),
            checkbox("Изменять яркость", "set_brightness", [
                rangeslider("Яркость [{start}; {end}]", "brightness", 3, 0, -1, 1, "_min", "_max")
            ]),
            checkbox("Эффект рассветание", "fadein", [
                slider("Продолжительность - {val} сек", "fadein_duration", 0, 1, 1, 10),
            ]),
            checkbox("Эффект затухание", "fadeout", [
                slider("Продолжительность - {val} сек", "fadeout_duration", 0, 1, 1, 10),
            ]),
            checkbox("Ускорять/Замедлять видео", "random_speed", [
                slider("Количество сегментов - {val}", "random_speed_segments", 0, 1, 1, 10),
                rangeslider("Ускорение/Замедление - [{start}; {end}]", "random_speed", 2, 1, 1, 2, "_min", "_max"),
            ]),
            checkbox("Добавить снег", "snow", [
                slider("Количество снега - {val}", "snow_count", 0, 1, 1, 500),
                rangeslider("Размер снега - [{start}, {end}]", "snow_size", 0, 1, 1, 100, "_min", "_max"),
            ]),
            checkbox("Добавить текст", "draw_text", [
                textfield("Текст", "draw_text_text"),
                rangeslider("Непрозрачность текста - [{start}, {end}]", "draw_text_alpha", 2, 1, 0, 1, "_min", "_max"),
                rangeslider("Размер текста - [{start}, {end}]", "draw_text_size", 0, 100, 1, 200, "_min", "_max"),
                rangeslider("Положение текста по X - [{start}, {end}]", "draw_text_pos_x", 2, 0.5, 0, 1, "_min", "_max"),
                rangeslider("Положение текста по Y - [{start}, {end}]", "draw_text_pos_y", 2, 0.5, 0, 1, "_min", "_max"),
                checkbox("Динамическое движение по X", "draw_text_move_x"),
                checkbox("Динамическое движение по Y", "draw_text_move_y"),
                checkbox("Динамический размер текста", "draw_text_dynamic_size"),
                textfield("Цвет текста", "draw_text_color", "0xFFFFFF"),
                file_picker("draw_text_font", 50, 50, 5, True, allowed_extensions=(".ttf", ".otf")),
            ]),
            checkbox("Уникализация аудио", "random_audio", [
                checkbox("Случайная громкость крео", "audio_random_volume", [
                    rangeslider("Громкость крео - [{start}x; {end}x]", "audio_random_volume", 2, 1, 0, 2, "_min", "_max"),
                ]),
                checkbox("Добавить шум", "audio_noise", [
                    rangeslider("Громкость шума - [{start}x; {end}x]", "audio_noise_volume", 2, 1, 0, 2, "_min", "_max")
                ]),
                checkbox("Добавить музыку", "audio_music", [
                    file_picker("audio_music_path", 50, 50, 5, True, allowed_extensions=(".mp3", ".wav", ".ogg")),
                    rangeslider("Громкость музыки - [{start}x; {end}x]", "music_volume", 2, 1, 0, 2, "_min", "_max"),
                    checkbox("Обрезать музыку", "music_clip"),
                ])
            ]),
            checkbox("Использовать ffmpeg", "use_ffmpeg", [
                dropdown("Кодек", "codec", options=[
                    "H.265 (libx265) - Лучшое сжатие",
                    "H.264 (libx264) - Быстро, ресурсозатратный",
                    "H.264 NVIDIA NVENC (h264_nvenc) - Быстро, ресурсозатратный, видеокарта Nvidia",
                    "H.264 AMD AMF (h264_amf) - Быстро, ресурсозатратный, видеокарта Amd",
                    "MPEG-4 Part 2 (libxvid) - Быстро, большой вес файлов"
                ], elements={}, default="H.264 (libx264) - Быстро, ресурсозатратный")
            ])
        ]
    
    def slide_pre_render_change(e):
        slide_pre_render_text.value = f"Количество файлов - {int(e.control.value)}"
        slide_pre_render_text.update()

    def slide_pre_render_threads_change(e):
        slide_pre_render_threads_text.value = f"Количество потоков - {int(e.control.value)}"
        slide_pre_render_threads_text.update()

    slide_pre_render_text = ft.Text("Количество файлов - 10", color=ft.colors.WHITE)
    slide_pre_render = ft.Slider(value=10, min=1, max=1000, width=700, round=0, active_color="#4B1399", thumb_color="#4B1399", on_change=slide_pre_render_change)
    slide_pre_render_threads_text = ft.Text("Количество потоков - 1", color=ft.colors.WHITE)
    slide_pre_render_threads = ft.Slider(value=1, min=1, max=10, width=700, round=0, active_color="#4B1399", thumb_color="#4B1399", on_change=slide_pre_render_threads_change)

    def dir_picker_photo_result(e: ft.FilePickerResultEvent):
        if not e.path: return

        per_thread_count = int(slide_pre_render.value) / int(slide_pre_render_threads.value)
        for thInd in range(int(slide_pre_render_threads.value)):
            unique_thread = threading.Thread(target=image_unique.PrerenderPhotos, args=(thInd, str(e.path), settings.SETTINGS.copy(), int(per_thread_count), int(slide_pre_render_threads.value)))
            unique_thread.daemon = True
            unique_thread.start()

    def dir_picker_video_result(e: ft.FilePickerResultEvent):
        if not e.path: return

        per_thread_count = int(slide_pre_render.value) / int(slide_pre_render_threads.value)
        for thInd in range(int(slide_pre_render_threads.value)):
            unique_thread = threading.Thread(target=image_unique.PreRenderVideos, args=(thInd, str(e.path), settings.SETTINGS.copy(), int(per_thread_count), int(slide_pre_render_threads.value)))
            unique_thread.daemon = True
            unique_thread.start()

    dir_picker_photo = ft.FilePicker(on_result=dir_picker_photo_result)
    dir_picker_video = ft.FilePicker(on_result=dir_picker_video_result)

    def pre_render_photo(e):
        settings.save()

        dir_picker_photo.get_directory_path("Выберите путь")
        # directory = filedialog.askdirectory(mustexist=True, title="Выберите путь")
        # if messagebox.askyesno(title="Belfort Уникализатор | Render Photo", message=f"Вы хотите уникализировать {int(slide_pre_render.value)} фото в {int(slide_pre_render_threads.value)} потока?"):


    def pre_render(e):
        settings.save()

        dir_picker_video.get_directory_path("Выберите путь")
        # directory = filedialog.askdirectory(mustexist=True, title="Выберите путь")
        # if messagebox.askyesno(title="Belfort Уникализатор | Render Videos", message=f"Вы хотите срендерить {int(slide_pre_render.value)} видео в {int(slide_pre_render_threads.value)} потока?"):
        

    def generate_render_content():
        nonlocal pre_render_photo, pre_render

        is_photo = True
        if len(settings.SETTINGS.get("photoPath", [])) > 0:
            if settings.SETTINGS.get("photoPath", [])[0].lower().endswith((".mp4", ".mov", ".mkv", ".wmv", ".flv")):
                is_photo = False

        return [
            slide_pre_render_text,
            slide_pre_render,
            slide_pre_render_threads_text,
            slide_pre_render_threads,

            ft.Container(
                ft.GestureDetector(
                    ft.Container(content=ft.Text("Render", size=15, weight=ft.FontWeight.W_500), shadow=ft.BoxShadow(0, 10, "#4B1399", offset=ft.Offset(0, 1)), width=300, height=40, alignment=ft.alignment.center, border_radius=6, gradient=ft.LinearGradient(["#4B1399", "#7D20FF", "#4B1399"])),
                    mouse_cursor=ft.MouseCursor.CLICK,
                    on_tap=pre_render_photo if is_photo else pre_render,
                ),
                alignment=ft.alignment.center,
                width=WINDOW_WIDTH,
            ),
        ]

    def update():
        file_content.controls = generate_file_content()
        file_content.update()
        uniq_content.controls = generate_uniq_content()
        uniq_content.update()
        render_content.controls = generate_render_content()
        render_content.update()

    def generate_file_content():
        return [
            file_picker(on_change=lambda: update(), max_count=4),
        ]

    def new_config_popup():

        namefield = ft.TextField(hint_text="Введите название шаблона", bgcolor="#05FFFFFF", border_radius=10, focused_border_color=ft.colors.TRANSPARENT, value="", border_color=ft.colors.TRANSPARENT, cursor_color="#4B1399")
        codefield = ft.TextField(hint_text="Введите код (опционально)", bgcolor="#05FFFFFF", border_radius=10, focused_border_color=ft.colors.TRANSPARENT, value="", min_lines=4, max_lines=4, border_color=ft.colors.TRANSPARENT, cursor_color="#4B1399")

        def save(e):
            namefield.error_text = None
            namefield.update()

            if namefield.value in [file.replace(".json", "") for file in os.listdir(PATH / "configs") if file.endswith(".json")] and not namefield.disabled:
                namefield.error_text = "Название уже используется!"
                namefield.update()
                return
            if len(namefield.value.strip()) == 0:
                namefield.error_text = "Название не может быть пустым!"
                namefield.update()
                return

            change_config(namefield.value, True, codefield.value)

            page.close(dialog)

        dialog = ft.AlertDialog(bgcolor=ft.colors.TRANSPARENT, shadow_color=ft.colors.TRANSPARENT, content=ft.GestureDetector(
            ft.Container(
                content=ft.Column([
                    ft.GestureDetector(
                        ft.Container(ft.Column([
                            ft.Text("Введите название шаблона", text_align=ft.TextAlign.CENTER, size=15, weight=ft.FontWeight.W_500),
                            namefield,
                            codefield,
                            ft.GestureDetector(
                                ft.Container(content=ft.Text("Добавить", size=15, weight=ft.FontWeight.W_500), shadow=ft.BoxShadow(0, 10, "#4B1399", offset=ft.Offset(0, 1)), width=500, height=40, alignment=ft.alignment.center, border_radius=6, gradient=ft.LinearGradient(["#4B1399", "#7D20FF", "#4B1399"])),
                                mouse_cursor=ft.MouseCursor.CLICK,
                                on_tap=save
                            )
                        ]), padding=ft.padding.symmetric(20, 20), bgcolor="#B216151B", border_radius=24, width=500, border=ft.border.all(1, "#19FFFFFF")),
                        on_tap=lambda e: ...
                    )
                ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
                blur=(5, 5),
                width=WINDOW_WIDTH,
                height=WINDOW_HEIGHT
            ),
            on_tap=lambda e: page.close(dialog)
        ), inset_padding=0, content_padding=0)
        page.open(dialog)

    def preview(e):
        generated_files = []

        for i, image in enumerate(settings.SETTINGS.get("photoPath", [])):
            if image.split(".")[-1].lower() in ["mp4", "avi", "mov", "webm"]:
                try:
                    # if settings.SETTINGS.get("new_filter_system", False):
                    #     generated_files.append(image_unique.video_unique_filters(image, image.replace(".", "_tmp."), settings.SETTINGS.get("video_filters", []), {"codec": settings.SETTINGS.get("codec", "libx264"), "threads": settings.SETTINGS.get("threads", 4)}))
                    #     continue
                    params = settings.SETTINGS.copy()
                    if settings.SETTINGS.get("use_ffmpeg", False):
                        generated_files.append(image_unique.video_unique_new(image, image.replace(".", "_tmp."), params, i))
                    else:
                        pass
                        # generated_files.append(image_unique.video_unique_av(image, image.replace(".", "_tmp."), params, i))
                except Exception as e:
                    print(traceback.format_exc())
            else:
                try:
                    generated_files.append(image_unique.custom_unique(Image.open(image), settings.SETTINGS.copy()))
                except Exception as e:
                    print(traceback.format_exc())

        if len(generated_files) > 0:
            for generated_image in generated_files:
                if isinstance(generated_image, Image.Image):
                    generated_image.show()
                if isinstance(generated_image, str):

                    open_file(generated_image)

    def copy_config():
        with open(PATH / f"configs/{settings.SELECTED_NAME}.json", "r") as f:
            page.set_clipboard(base64.b64encode(f.read().encode("utf-8")).decode("utf-8"))

    def change_config(name, empty, data = ""):
        if len(data.strip()) == 0: data = "e30="

        if empty:
            with open(PATH / f"configs/{name}.json", "w") as f:
                try:
                    f.write(base64.b64decode(data).decode("utf-8"))
                except Exception:
                    f.write("{}")

        settings.load(name)
        settings.SELECTED_NAME = name
        all_configs_dropdown.value = name
        all_configs_dropdown.options = [ft.dropdown.Option(v, alignment=ft.alignment.center) for v in [file.replace(".json", "") for file in os.listdir(PATH / "configs") if file.endswith(".json")]]
        all_configs_dropdown.update()
        
        file_content.controls = generate_file_content()
        file_content.update()
        uniq_content.controls = generate_uniq_content()
        uniq_content.update()
        render_content.controls = generate_render_content()
        render_content.update()

    file_content = ft.Row(generate_file_content(), alignment=ft.MainAxisAlignment.START, vertical_alignment=ft.CrossAxisAlignment.START, scroll=ft.ScrollMode.HIDDEN, wrap=True)
    uniq_content = ft.Row(generate_uniq_content(), alignment=ft.MainAxisAlignment.START, vertical_alignment=ft.CrossAxisAlignment.START, scroll=ft.ScrollMode.HIDDEN, wrap=True)
    render_content = ft.Row(generate_render_content(), alignment=ft.MainAxisAlignment.START, vertical_alignment=ft.CrossAxisAlignment.START, scroll=ft.ScrollMode.HIDDEN, wrap=True)

    all_configs_dropdown = ft.Dropdown(
        value=settings.SELECTED_NAME,
        options=[ft.dropdown.Option(v, alignment=ft.alignment.center) for v in [file.replace(".json", "") for file in os.listdir(PATH / "configs") if file.endswith(".json")]],
        width=120,
        icon_content=ft.Container(),
        text_style=ft.TextStyle(font_family="ibm_plex_medium"),
        alignment=ft.alignment.center,
        border_width=0,
        content_padding=0,
        padding=0,
        options_fill_horizontally=True,
        on_change=lambda e: change_config(e.control.value, False)
    )

    return ft.Column([
        ft.Container(height=20),
        ft.Text("Уникализатор", text_align=ft.TextAlign.CENTER, size=25, weight=ft.FontWeight.W_500),
        ft.Container(width=100, height=1, bgcolor=ft.colors.WHITE),
        ft.Container(height=30),
        ft.Container(ft.Column([
             ft.Row([
                ft.Row([
                    ft.Container(width=1, height=25, bgcolor="#731DEB"),
                    ft.Text("Настройте шаблон", text_align=ft.TextAlign.CENTER, size=20, weight=ft.FontWeight.W_500),
                ], vertical_alignment=ft.CrossAxisAlignment.CENTER),
                ft.Row([
                    ft.Container(
                        all_configs_dropdown,
                        width=170,
                        height=30,
                        alignment=ft.alignment.center,
                        border_radius=6,
                        gradient=ft.LinearGradient(["#4B1399", "#7D20FF", "#4B1399"])
                    ),
                    ft.GestureDetector(
                        ft.Container(content=ft.Icon(ft.icons.ADD, ft.colors.WHITE, size=17), shadow=ft.BoxShadow(0, 10, "#4B1399", offset=ft.Offset(0, 1)), width=35, height=30, alignment=ft.alignment.center, border_radius=6, gradient=ft.LinearGradient(["#4B1399", "#7D20FF", "#4B1399"])),
                        mouse_cursor=ft.MouseCursor.CLICK,
                        on_tap=lambda e: new_config_popup()
                    ),
                    ft.GestureDetector(
                        ft.Container(content=ft.Icon(ft.icons.CONTENT_COPY, ft.colors.WHITE, size=15), shadow=ft.BoxShadow(0, 10, "#4B1399", offset=ft.Offset(0, 1)), width=35, height=30, alignment=ft.alignment.center, border_radius=6, gradient=ft.LinearGradient(["#4B1399", "#7D20FF", "#4B1399"])),
                        mouse_cursor=ft.MouseCursor.CLICK,
                        on_tap=lambda e: copy_config()
                    )
                ])
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            ft.Container(height=20),
            ft.Row([
                ft.Container(width=1, height=25, bgcolor="#731DEB"),
                ft.Text("Файлы", text_align=ft.TextAlign.CENTER, size=20, weight=ft.FontWeight.W_500),
            ], vertical_alignment=ft.CrossAxisAlignment.CENTER),
            file_content,

            ft.Container(height=20),
            ft.Row([
                ft.Container(width=1, height=25, bgcolor="#731DEB"),
                ft.Text("Настройки", text_align=ft.TextAlign.CENTER, size=20, weight=ft.FontWeight.W_500),
            ], vertical_alignment=ft.CrossAxisAlignment.CENTER),
            uniq_content,
            ft.Container(
                ft.GestureDetector(
                    ft.Container(content=ft.Text("Предпросмотр", size=15, weight=ft.FontWeight.W_500), shadow=ft.BoxShadow(0, 10, "#4B1399", offset=ft.Offset(0, 1)), width=300, height=40, alignment=ft.alignment.center, border_radius=6, gradient=ft.LinearGradient(["#4B1399", "#7D20FF", "#4B1399"])),
                    mouse_cursor=ft.MouseCursor.CLICK,
                    on_tap=preview
                ),
                alignment=ft.alignment.center,
                width=WINDOW_WIDTH,
            ),
            
            ft.Container(height=20),
            ft.Row([
                ft.Container(width=1, height=25, bgcolor="#731DEB"),
                ft.Text("Рендер", text_align=ft.TextAlign.CENTER, size=20, weight=ft.FontWeight.W_500),
            ], vertical_alignment=ft.CrossAxisAlignment.CENTER),
            render_content
        ], scroll=ft.ScrollMode.HIDDEN), padding=ft.padding.symmetric(20, 20), bgcolor="#B216151B", border_radius=24, border=ft.border.all(1, "#19FFFFFF"), width=700, height=600),
        dir_picker_photo,
        dir_picker_video
    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, scroll=ft.ScrollMode.HIDDEN)

def main(page: ft.Page):

    page.window.maximized = False
    page.window.maximizable = False
    page.window.resizable = False
    page.window.width = WINDOW_WIDTH
    page.window.height = WINDOW_HEIGHT
    page.window.icon = "logo.ico"
    page.title = "Belfort | Уникализатор"
    page.padding = ft.padding.all(0)
    page.theme = ft.Theme(
        scrollbar_theme=ft.ScrollbarTheme(
            track_color="#4B1399",
            track_border_color=ft.colors.TRANSPARENT,
            thumb_color="#4B1399",
            thickness=2,
            radius=24
        ),
        slider_theme=ft.SliderTheme(
            value_indicator_text_style=ft.TextStyle(color=ft.colors.WHITE)
        )
    )
    page.theme_mode = ft.ThemeMode.DARK

    page.update()

    bubble1angle = 90
    bubble2angle = 90
    def bubble1_animation_end(e):
        nonlocal bubble1angle
        bubble1angle += 45
        rotate_around_center_of_object(bubble1, WINDOW_WIDTH/2, WINDOW_HEIGHT/2, 10)
        bubble1.update()

    def bubble2_animation_end(e):
        nonlocal bubble2angle
        bubble2angle += 45
        rotate_around_center_of_object(bubble2, WINDOW_WIDTH/2, WINDOW_HEIGHT/2, 10)
        bubble2.update()

    bubble1 = ft.Container(gradient=ft.LinearGradient(["#FF3633C1", "#FF65367F", "#FF9B555E"], stops=[0, 0.64, 1]), border_radius=ft.border_radius.all(9999), opacity=0.6, width=504, height=504, left=WINDOW_WIDTH/2-504/2, top=-400, animate_position=1000, on_animation_end=bubble1_animation_end)
    bubble2 = ft.Container(gradient=ft.LinearGradient(["#FF00698E", "#FF2AC7D9", "#FFAA32D3", "#FF840269"], stops=[0, 0.22, 0.49, 0.84]), opacity=0.6, border_radius=ft.border_radius.all(9999), width=704, height=504, left=WINDOW_WIDTH/2-704/2, top=700, animate_position=1000, on_animation_end=bubble2_animation_end)


    animation_container = ft.AnimatedSwitcher(ft.Column([
        ft.Row([
            ft.Image("logo.png", width=50, height=50, fit=ft.ImageFit.CONTAIN),
            ft.Text("Belfort | Уникализатор", weight=ft.FontWeight.W_700, size=50),
        ], tight=True),
    ], alignment=ft.MainAxisAlignment.CENTER, horizontal_alignment=ft.CrossAxisAlignment.CENTER), 500, 300, ft.AnimationCurve.EASE_IN, ft.AnimationCurve.EASE_IN, ft.AnimatedSwitcherTransition.FADE, height=WINDOW_HEIGHT-40, width=WINDOW_WIDTH)

    left_bottom_effect = [
        ft.Container(width=300, height=10, gradient=ft.LinearGradient(["#FFA891FF", "#00A891FF"], begin=ft.alignment.center_left, end=ft.alignment.center_right), opacity=0.5, bottom=38, left=0),
        ft.Container(width=7, height=300, gradient=ft.LinearGradient(["#FFFFCBC8", "#00FFCBC8"], begin=ft.alignment.bottom_center, end=ft.alignment.top_center), opacity=0.5, bottom=41, left=0),
        ft.Container(width=50, height=10, gradient=ft.LinearGradient(["#FFF1E4FF", "#003A71FF"], begin=ft.alignment.center_left, end=ft.alignment.center_right), bottom=38, left=0),
        ft.Container(width=7, height=50, gradient=ft.LinearGradient(["#FFFFF1E4", "#00FFCBC8"], begin=ft.alignment.bottom_center, end=ft.alignment.top_center), bottom=41, left=0),
    ]

    def switch_to_main_content():
        animation_container.content = main_container(page)
        animation_container.update()

        time.sleep(0.1)

    page.add(ft.Container(
        ft.Stack([
            ft.Container(width=WINDOW_WIDTH, height=WINDOW_HEIGHT, bgcolor="#68151515"),
            
            bubble1,
            bubble2,

            ft.Container(width=WINDOW_WIDTH, height=WINDOW_HEIGHT, blur=(200, 200)),

            ft.Container(width=300, height=5, gradient=ft.LinearGradient(["#FFA891FF", "#00A891FF"], begin=ft.alignment.center_right, end=ft.alignment.center_left), opacity=0.5, right=0),
            ft.Container(width=1, height=300, gradient=ft.LinearGradient(["#FFFFCBC8", "#00FFCBC8"], begin=ft.alignment.top_center, end=ft.alignment.bottom_center), opacity=0.5, right=0),
            ft.Container(width=50, height=5, gradient=ft.LinearGradient(["#FFF1E4FF", "#003A71FF"], begin=ft.alignment.center_right, end=ft.alignment.center_left), right=0),
            ft.Container(width=1, height=50, gradient=ft.LinearGradient(["#FFFFF1E4", "#00FFCBC8"], begin=ft.alignment.top_center, end=ft.alignment.bottom_center), right=0),
            
            *left_bottom_effect,

            ft.Container(width=WINDOW_WIDTH, height=WINDOW_HEIGHT, blur=(10, 10)),

            ft.Container(
                animation_container,
                width=WINDOW_WIDTH,
                height=WINDOW_HEIGHT-39,
                padding=0,
                left=-1,
            )

        ], width=WINDOW_WIDTH, height=WINDOW_HEIGHT),
        width=WINDOW_WIDTH,
        height=WINDOW_HEIGHT,
        bgcolor=ft.colors.BLACK,
    ))

    page.update()

    time.sleep(0.1)

    rotate_around_center_of_object(bubble1, WINDOW_WIDTH/2, WINDOW_HEIGHT/2, 10)
    bubble1.update()
    rotate_around_center_of_object(bubble2, WINDOW_WIDTH/2, WINDOW_HEIGHT/2, 10)
    bubble2.update()

    switch_to_main_content()


if __name__ == "__main__":
    multiprocessing.freeze_support()

    if not os.path.exists(PATH):
        os.makedirs(PATH)

    if not os.path.exists(PATH / "configs"):
        os.makedirs(PATH / "configs")

    if not os.path.exists(PATH / "temp"):
        os.makedirs(PATH / "temp")

    if not os.path.exists(PATH / "ffmpeg") and platform.system() != "Darwin":
        os.makedirs(PATH / "ffmpeg")
        os.makedirs(PATH / "ffmpeg/presets")
        os.makedirs(PATH / "ffmpeg/bin")
        
        print("Идет установка ffmpeg...")
        files = ["LICENSE", "README.txt", "presets/libvpx-360p.ffpreset", "presets/libvpx-720p.ffpreset", "bin/ffmpeg.exe", "bin/ffplay.exe", "bin/ffprobe.exe", "presets/libvpx-720p50_60.ffpreset", "presets/libvpx-1080p.ffpreset", "presets/libvpx-1080p50_60.ffpreset"]

        for file in files:
            print(f"Идет установка файла '{file}'")
            with open(PATH / f"ffmpeg/{file}", "wb") as f:
                f.write(requests.get(f"https://uploader.snaipix.com/files/ffmpeg/{file}", headers={"content-type": "text/plain", "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:136.0) Gecko/20100101 Firefox/136.0"}, allow_redirects=True).content)

    if platform.system() == "Darwin" and shutil.which("ffmpeg") is None:
        print("Установка ffmpeg через brew...")

        if shutil.which("brew") is None:
            print("Brew не установлен. Установите его и повторите попытку.")
        else:
            subprocess.Popen(
                ["brew", "install", "ffmpeg"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            ).wait()

    try:
        settings.SELECTED_NAME = os.listdir(PATH / "configs")[0].replace(".json", "")
    except Exception:
        settings.SELECTED_NAME = "main"
    settings.load(settings.SELECTED_NAME)

    colorama.init()
    ft.app(main)