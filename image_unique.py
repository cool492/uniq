import faker
import requests
import numpy as np
from PIL import Image, ImageOps, ImageDraw, ImageEnhance, ImageFont, ImageFilter
import random
import time
import shutil
import string
import io
import ffmpeg
import json
import platform
from datetime import datetime, timedelta
import os, os.path
from pathlib import Path
import hashlib
import asyncio
import zendriver as uc
from tqdm import tqdm
from zendriver.core import element
import cloudscraper
import traceback
import re
import curl_cffi
from settings import RandomDict


def switch_frame(browser, iframe) -> uc.Tab:
    iframe = next(
        filter(
            lambda x: str(x.target.target_id) == str(iframe.frame_id), browser.targets
        )
    )
    iframe.websocket_url = iframe.websocket_url.replace("iframe", "page")
    return iframe

async def get_user_key() -> str:
    user_key = None

    browser = await uc.start(headless=False)

    await browser.main_tab.send(uc.cdp.page.add_script_to_evaluate_on_new_document(
        source="""
                Element.prototype._as = Element.prototype.attachShadow;
                Element.prototype.attachShadow = function (params) {
                    return this._as({mode: "open"})
                };
            """
    ))

    page = await browser.get("https://perchance.org/ai-text-to-image-generator")
    frame = None
    while frame is None:
        frame = await page.query_selector("iframe[src]")

    iframe = element.create(frame, page, frame.content_document)
    await page.sleep(1)
    iframe = switch_frame(browser, iframe)
    await page.sleep(1.3)
    div_host = await iframe.select("body")
    el = await div_host.query_selector("#generateButtonEl")
    await el.click()

    scraper = curl_cffi.Session(impersonate="chrome")

    while user_key is None:
        verify_user = scraper.get(f"https://image-generation.perchance.org/api/verifyUser?thread=1&__cacheBust={random.random()}")

        if verify_user.json()["status"] != "failed_verification":
            user_key = verify_user.json()["userKey"]
            break
        time.sleep(2)

    await page.close()

    return user_key


def generate_image_sync(prompt: str, negative_prompt: str, seed: int = -1, shape: str = "portrait", guidance_scale: int = 7) -> bytes | None:
    shapes = {"portrait": "512x768", "square": "512x512", "landscape": "768x512"}
    resolution = shapes[shape] if shape in shapes else "512x512"

    scraper = curl_cffi.Session(impersonate="chrome")
    for _ in range(10):
        if _ > 0: time.sleep(5)
        
        try:
            verify_user = scraper.get(f"https://image-generation.perchance.org/api/verifyUser?thread=1&__cacheBust={random.random()}")
            
            if verify_user.json()["status"] != "failed_verification":
                api_key = verify_user.json()["userKey"]
            else:
                api_key = asyncio.run(get_user_key())
            
            image_res = scraper.post("https://image-generation.perchance.org/api/generate", params={
                "userKey": api_key,
                "requestId": random.random(),
                "adAccessCode": "",
                "__cacheBust": random.random(),
            }, json={
                "adAccessCode": "",
                "channel": "ai-text-to-image-generator",
                "guidanceScale": guidance_scale,
                "negativePrompt": "",
                "prompt": prompt,
                "requestId": random.random(),
                "resolution": resolution,
                "seed": seed,
                "subChannel": "public",
                "userKey": api_key,
            }, timeout=20)
            status = image_res.json()["status"]

            if status != "success":
                continue

            imageId = image_res.json()["imageId"]

            return scraper.get("https://image-generation.perchance.org/api/downloadTemporaryImage", params={"imageId": imageId}).content
        except Exception as e: print(repr(e))
    return None


def generate_background_func(background_scale: float = 1, width: int = 0, height: int = 0) -> Image.Image:
    img = Image.new("RGBA", (int(width+(400 * background_scale)), int(height+(300 * background_scale))))

    draw = ImageDraw.Draw(img)
    draw.rectangle((0, 0, int(width+(400 * background_scale)), int(height+(300 * background_scale))), (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255), 255))

    for i in range(random.randint(10, 20)):
        x = int(int(width+(400 * background_scale))*random.uniform(0, 1))
        y = int(int(height+(300 * background_scale))*random.uniform(0, 1))
        w = 100 * random.uniform(0.1, 10)
        h = 100 * random.uniform(0.1, 10)
        col = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255), 255)
        draw.rectangle((x, y, x+w, y+h), col)
        
    for i in range(random.randint(10, 20)):
        x = int(int(width+(400 * background_scale))*random.uniform(0, 1))
        y = int(int(height+(300 * background_scale))*random.uniform(0, 1))
        w = int(int(width+(400 * background_scale))*random.uniform(0, 1))
        h = int(int(height+(300 * background_scale))*random.uniform(0, 1))
        col = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255), 255)
        draw.line((x, y, w, h), col, width=5)

    for i in range(random.randint(10, 20)):
        x = int(int(width+(400 * background_scale))*random.uniform(0, 1))
        y = int(int(height+(300 * background_scale))*random.uniform(0, 1))
        w = 100 * random.uniform(0.1, 3)
        h = 100 * random.uniform(0.1, 3)
        col = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255), 255)
        draw.ellipse((x, y, x+w, y+h), fill=col)

    return img


def add_uniform_noise(image, noise_level=0.1):
    noise = np.random.uniform(low=0, high=255*noise_level, size=image.shape).astype(np.uint16)
    noisy_image_array = image.astype(np.int16) + noise
    noisy_image_array = np.clip(noisy_image_array, 0, 255)
    return noisy_image_array


def get_audio_info(audio_path: str):
    probe = ffmpeg.probe(audio_path, "ffprobe" if platform.system() in ["Darwin", "Linux"] else "C:/BelfortUniq/ffmpeg/bin/ffprobe.exe")

    audio_stream = next((stream for stream in probe["streams"] if stream["codec_type"] == "audio"), None)

    return audio_stream


def get_video_size(video_path, is_9_16 = False):
    probe = ffmpeg.probe(video_path, "ffprobe" if platform.system() in ["Darwin", "Linux"] else "C:/BelfortUniq/ffmpeg/bin/ffprobe.exe")
    video_stream = next((stream for stream in probe['streams'] if stream['codec_type'] == 'video'), None)
    width = int(video_stream['width'])
    height = int(video_stream['height'])
    duration = 5
    try:
        fps = eval(video_stream['avg_frame_rate'])
    except Exception:
        fps = 25

    if "tags" in video_stream and "DURATION" in video_stream["tags"]:
        duration = int(video_stream["tags"]["DURATION"].split(":")[2].split(".")[0])
    if "duration" in video_stream:
        try:
            duration = float(video_stream["duration"])
        except Exception:
            duration = int(video_stream["duration"].split(".")[0])
    
    if is_9_16:
        return 1080, 1920, duration, fps
    else:
        return width, height, duration, fps


def split_number(n: int, segments: int):
    step = n // segments
    intervals = [(i * step, (i + 1) * step) for i in range(segments)]
    intervals[-1] = (intervals[-1][0], n)
    return intervals


def generate_formatted_string(original_string: str) -> str:
    current_date = datetime.now()

    days = {
        "Monday": ["Monday", "Понедельник"],
        "Tuesday": ["Tuesday", "Вторник"],
        "Wednesday": ["Wednesday", "Среда"],
        "Thursday": ["Thursday", "Четверг"],
        "Friday": ["Friday", "Пятница"],
        "Saturday": ["Saturday", "Суббота"],
        "Sunday": ["Sunday", "Воскресенье"],
    }
    emojis = {
        "Smilies & Emotion": ["😀", "😁", "😂", "🤣", "😃", "😄", "😅", "😆", "😉", "😊", "😋", "😎", "😍", "😘", "😗", "😙", "😚", "🙂", "🤗", "🤔"],
        "People & Body": ["👶", "👧", "👦", "👩", "👨", "👩‍🦰", "👨‍🦱", "👩‍🦳", "👨‍🦳", "👩‍🦲", "👨‍🦲", "👩‍🦱", "👨‍🦱", "👩‍🦰", "👨‍🦰", "👩‍🦳", "👨‍🦳", "👩‍🦲", "👨‍🦲", "👩‍🦱"],
        "Animals & Nature": ["🐶", "🐱", "🐭", "🐹", "🐰", "🦊", "🐻", "🐼", "🐨", "🐯", "🦁", "🐮", "🐷", "🐽", "🐸", "🐵", "🙈", "🙉", "🙊", "🐒"],
        "Food & Drink": ["🍏", "🍎", "🍐", "🍊", "🍋", "🍌", "🍉", "🍇", "🍓", "🍈", "🍒", "🍑", "🍍", "🥭", "🍅", "🍆", "🥑", "🥦", "🥒", "🥬"],
        "Activities": ["⚽", "🏀", "🏈", "⚾", "🥎", "🎾", "🏐", "🏉", "🎱", "🏓", "🏸", "🥊", "🥋", "🥅", "⛳", "⛸️", "🎣", "🎿", "🛷", "🥌"],
        "Travel & Places": ["🚗", "🚕", "🚙", "🚌", "🚎", "🏎️", "🚓", "🚑", "🚒", "🚐", "🚚", "🚛", "🚜", "🏍️", "🛵", "🚲", "🛴", "🚏", "🛣️", "🛤️"],
        "Objects": ["💡", "🔦", "🕯️", "💸", "💵", "💴", "💶", "💷", "💰", "💳", "💎", "⚖️", "🔧", "🔨", "🔩", "🔧", "🔨", "🔩", "🗜️", "⚙️"],
        "Symbols": ["❤️", "🧡", "💛", "💚", "💙", "💜", "🖤", "💔", "❣️", "💕", "💞", "💓", "💗", "💖", "💘", "💝", "💟", "☮️", "✝️", "☪️"],
        "Flags": ["🇺🇸", "🇨🇦", "🇬🇧", "🇦🇺", "🇫🇷", "🇩🇪", "🇮🇹", "🇪🇸", "🇯🇵", "🇨🇳", "🇷🇺", "🇧🇷", "🇮🇳", "🇲🇽", "🇿🇦"]
    }
    emojis["all"] = emojis["Smilies & Emotion"] + emojis["People & Body"] + emojis["Animals & Nature"] + emojis["Food & Drink"] + emojis["Activities"] + emojis["Travel & Places"] + emojis["Objects"] + emojis["Symbols"] + emojis["Flags"]

    def replace_numbers(input_string):
        def replace_match(match):
            range_str = match.group(1)
            if '-' in range_str:
                start, end = map(int, range_str.split('-'))
                if start > end:
                    return "{" + str(start) + "-" + str(end) + "}"
                return str(random.randint(start, end))
            else:
                number = int(range_str)
                return str(random.randint(0, number))

        return re.sub(r'\{(\d+-\d+|\d+)\}', replace_match, input_string)

    def replace_file_once(input_string):
        def replace_match(key, once):
            filePath = Path(f"C:/BelfortUniq/{key}.txt")
            if platform.system() in ["Darwin", "Linux"]:
                filePath = Path.home() / f"BelfortUniq/{key}.txt"

            if not filePath.exists():
                filePath = Path(f"C:/BelfortUniq/{key}.txt.txt")
                if platform.system() in ["Darwin", "Linux"]:
                    filePath = Path.home() / f"BelfortUniq/{key}.txt.txt"

            if not filePath.exists():
                return ""

            with filePath.open("r", encoding="utf-8") as f:
                lines = f.readlines()

            if not lines:
                return ""

            chosen = random.choice(lines).strip()

            if once:
                lines = [line for line in lines if line.strip() != chosen]
                with filePath.open("w", encoding="utf-8") as f:
                    f.writelines(lines)

            return chosen

        input_string = re.sub(r"\{file_once-([^}]+)\}", lambda m: replace_match(m.group(1), once=True), input_string)
        input_string = re.sub(r"\{file-([^}]+)\}", lambda m: replace_match(m.group(1), once=False), input_string)
        return input_string

    def replace_file(input_string):
        def replace_match(match):
            range_str = match.group(1)
            filePath = Path(f"C:/BelfortUniq/{range_str}.txt")
            if platform.system() in ["Darwin", "Linux"]: filePath = Path.home() / f"BelfortUniq/{range_str}.txt"

            if not filePath.exists():
                filePath = Path(f"C:/BelfortUniq/{range_str}.txt.txt")
                if platform.system() in ["Darwin", "Linux"]: filePath = Path.home() / f"BelfortUniq/{range_str}.txt.txt"

            if filePath.exists():
                all_lines = []
                with filePath.open("r", encoding="utf-8") as f:
                    all_lines = f.readlines()

                if len(all_lines) > 0:
                    return random.choice(all_lines).replace("\r", "").replace("\n", "")

        return re.sub(r"\{file-([^}]+)\}", replace_match, input_string)

    original_string = replace_file(original_string)
    original_string = replace_file_once(original_string)
    original_string = replace_numbers(original_string)
    original_string = original_string.replace("\\n", "\n")

    original_string = original_string.replace("{today}", days[current_date.strftime("%A")][0])
    original_string = original_string.replace("{dd}", current_date.strftime("%d"))
    original_string = original_string.replace("{mm}", current_date.strftime("%m"))
    original_string = original_string.replace("{yyyy}", current_date.strftime("%Y"))
    original_string = original_string.replace("{yy}", current_date.strftime("%y"))
    original_string = original_string.replace("{hour}", current_date.strftime("%H"))
    original_string = original_string.replace("{min}", current_date.strftime("%M"))
    original_string = original_string.replace("{sec}", current_date.strftime("%S"))
    original_string = original_string.replace("{emoji}", random.choice(emojis["all"]))
    original_string = original_string.replace("{emoji_face}", random.choice(emojis["Smilies & Emotion"]))
    original_string = original_string.replace("{emoji_people}", random.choice(emojis["People & Body"]))
    original_string = original_string.replace("{emoji_animal}", random.choice(emojis["Animals & Nature"]))
    original_string = original_string.replace("{emoji_food}", random.choice(emojis["Food & Drink"]))
    original_string = original_string.replace("{emoji_activities}", random.choice(emojis["Activities"]))
    original_string = original_string.replace("{emoji_car}", random.choice(emojis["Travel & Places"]))
    original_string = original_string.replace("{emoji_objects}", random.choice(emojis["Objects"]))
    original_string = original_string.replace("{emoji_symbols}", random.choice(emojis["Symbols"]))
    original_string = original_string.replace("{emoji_flags}", random.choice(emojis["Flags"]))

    all_tags = []
    tagsFilePath = Path("C:/BelfortUniq/tags.txt")
    if platform.system() in ["Darwin", "Linux"]: tagsFilePath = Path.home() / "BelfortUniq/tags.txt"
    if tagsFilePath.exists():
        with tagsFilePath.open("r", encoding="utf-8") as f:
            all_tags = f.readlines()
    
    for _ in range(original_string.count("{tag}")):
        if len(all_tags) > 0:
            selected_tag = random.choice(all_tags)
            original_string = original_string.replace("{tag}", selected_tag.replace("\r", "").replace("\n", ""), 1)
            all_tags.remove(selected_tag)

    pattern = re.compile(r"\{([^{}]+)\}")
    while True:
        match = pattern.search(original_string)
        if not match:
            break
        options = match.group(1).split("|")
        replacement = random.choice(options)
        original_string = original_string[:match.start()] + replacement + original_string[match.end():]

    return original_string


def probe_video(file_path: str):
    probe = ffmpeg.probe(file_path, "ffprobe" if platform.system() in ["Darwin", "Linux"] else "C:/BelfortUniq/ffmpeg/bin/ffprobe.exe")

    video_stream = next((stream for stream in probe["streams"] if stream["codec_type"] == "video"), None)
    audio_stream = next((stream for stream in probe["streams"] if stream["codec_type"] == "audio"), None)
    
    return video_stream, audio_stream


def video_unique_new(video_path : str, dist_path : str, selected_config: dict, render_index: int):
    tempFolder = Path("C:/BelfortUniq/temp")
    if platform.system() in ["Darwin", "Linux"]: tempFolder = Path.home() / "BelfortUniq/temp"

    if not os.path.exists(tempFolder):
        os.makedirs(tempFolder)

    video_encoder = selected_config.get("codec", "libxvid").split("(")[1].split(")")[0] if "(" in selected_config.get("codec", "libxvid") else selected_config.get("codec", "libxvid")

    # Particle
    if selected_config.get("particle", False):
        tmp_particle_file = "".join(random.choices(string.ascii_uppercase + string.digits, k=16)) + ".png"
        particle = Image.new("RGBA", (selected_config.get("particle_size", 50)*2, selected_config.get("particle_size", 50)*2), "#00000000")

        draw = ImageDraw.Draw(particle)
        max_radius = selected_config.get("particle_size", 50)
        circle_center = (selected_config.get("particle_size", 50), selected_config.get("particle_size", 50))
        for r in range(max_radius, 0, -1):
            alpha = int(255 * ((max_radius - r) / max_radius))
            draw.ellipse((circle_center[0] - r, circle_center[1] - r, circle_center[0] + r, circle_center[1] + r), fill=(255, 255, 255, alpha))

        particle.save(tempFolder / tmp_particle_file)

    # Background
    if selected_config.get("apply_background", False):
        bg = None
        tmp_file = "".join(random.choices(string.ascii_uppercase + string.digits, k=16)) + ".png"

        if bg is None and len(selected_config.get("bg_images_folder", "").strip()) > 0 or os.path.exists(selected_config.get("bg_images_folder", "")):
            image_files = selected_config.get("image_files", None)

            if image_files is None:
                image_files = [file for file in os.listdir(selected_config.get("bg_images_folder", "")) if file.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff', '.mp4', '.webm', '.mov', '.avi'))]
            if len(image_files) == 0: bg = None
            else:
                random_image = image_files[render_index % len(image_files)]
                if not random_image: bg = None
                else:
                    if random_image.split(".")[-1].lower() in ["mp4", "webm", "mov", "avi"]:
                        bg = os.path.join(selected_config.get("bg_images_folder", ""), random_image)
                    else:
                        bg = Image.open(os.path.join(selected_config.get("bg_images_folder", ""), random_image))
                        if selected_config.get("remove_used_bg", False):
                            os.unlink(os.path.join(selected_config.get("bg_images_folder", ""), random_image))

        if bg is None:
            if selected_config.get("ai_generation", False):
                bg = Image.open(io.BytesIO(generate_image_sync(selected_config.get("prompt", ""), selected_config.get("negative_prompt", ""), selected_config.get("shape", "portrait"))))
            else:
                res = requests.get("https://uploader.snaipix.com/get_image.php", headers={"content-type": "image/png"})
                bg = Image.open(io.BytesIO(res.content))

        if isinstance(bg, Image.Image):
            if selected_config.get("mirror_x", False):
                bg = ImageOps.mirror(bg)
            if selected_config.get("mirror_y", False):
                bg = ImageOps.flip(bg)

            bg.save(tempFolder / tmp_file)
        else:
            tmp_file = tmp_file.replace(".png", ".mp4")
            shutil.copyfile(bg, tempFolder / tmp_file)
            if selected_config.get("remove_used_bg", False):
                os.unlink(bg)

    # Calc size
    width, height, duration, fps = get_video_size(video_path, selected_config.get("is_9_16", False))
    background_width = int(width)
    background_height = int(height)
    if selected_config.get("apply_background", False):
        if selected_config.get("video_position", "По центру") != "По центру" and ".mp4" in tmp_file:
            bg_width, bg_height, bg_duration, bg_fps = get_video_size(tempFolder / tmp_file)
            background_width = int(width + bg_width)
            background_height = int(height + bg_height)
        elif selected_config.get("video_position", "По центру") != "По центру" and ".png" in tmp_file:
            bg_width, bg_height = Image.open(tempFolder / tmp_file).size
            background_width = int(width + bg_width*2)
            background_height = int(height + bg_height*2)
        else:
            background_width = int(width + selected_config.get("background_size_left", 0) + selected_config.get("background_size_right", 0))
            background_height = int(height + selected_config.get("background_size_top", 0) + selected_config.get("background_size_bottom", 0))

    # Noise Image
    noise_tmp_file = "".join(random.choices(string.ascii_uppercase + string.digits, k=16)) + ".png"
    noise = np.random.rand(background_height, background_width, 3) * 255
    noise = noise.astype(np.uint8)
    noise_alpha_channel = np.full((background_height, background_width), int(255*selected_config.get("noise_intensity", 0.3)) if selected_config.get("noise_enabled", False) else 0, dtype=np.uint8)
    noise_image = Image.fromarray(np.dstack((noise, noise_alpha_channel)), 'RGBA')
    noise_width, noise_height = noise_image.size

    # Snow
    if selected_config.get("snow", False):
        tmp_snow_file = "".join(random.choices(string.ascii_uppercase + string.digits, k=16)) + ".png"
        snow_image = Image.new("RGBA", (background_width*1, background_height*4), color="#00000000")
        draw = ImageDraw.Draw(snow_image)

        custom_snow = False
        if selected_config.get("snow_dir", "") != "" and os.path.exists(selected_config.get("snow_dir", "")):
            snow_files = [file for file in os.listdir(selected_config.get("snow_dir", "")) if file.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff'))]
            if len(snow_files) > 0:
                custom_snow = True
                
                for _ in range(selected_config.get("snow_count", 100)):
                    x = random.randint(0, background_width*1-1)
                    y = random.randint(0, background_height*4-1)
                    size = random.randint(selected_config.get("snow_size_min", 1), selected_config.get("snow_size_max", 5))
                    custom_snow_image = Image.open(f"{selected_config.get('snow_dir', '')}/{random.choice(snow_files)}").resize((size, size)).convert('RGBA')
                    snow_image.paste(custom_snow_image, (x, y), mask=custom_snow_image)
                

        if not custom_snow:
            for _ in range(selected_config.get("snow_count", 100)):
                x = random.randint(0, background_width*1-1)
                y = random.randint(0, background_height*4-1)
                r = random.randint(selected_config.get("snow_size_min", 1), selected_config.get("snow_size_max", 5))
                draw.ellipse((x-r, y-r, x+r, y+r), fill="white")
        
        snow_image.save(tempFolder / tmp_snow_file)

    # Lines
    draw = ImageDraw.Draw(noise_image)
    if selected_config.get("draw_lines", False):
        for y in np.arange(0, 1, 0.01):
            for x in np.arange(random.uniform(0, 0.3), 1, random.uniform(0.1, 0.3)):
                color = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255), 255)
                draw.line((int(x * noise_width), int(y * noise_height), int(x * noise_width + int(selected_config.get("line_width", 5))), int(y * noise_height + int(selected_config.get("line_width", 5)))), fill=color, width=int(selected_config.get("line_thickness", 1)))

    # Pixel static
    if selected_config.get("enable_pixel", False): # and not selected_config.get("enable_dynamic_pixel", False)
        width, height = noise_image.size
        overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        for y in range(0, height, selected_config.get("pixel_size", 16)):
            for x in range(0, width, selected_config.get("pixel_size", 16)):
                r = random.randint(0, 255)
                g = random.randint(0, 255)
                b = random.randint(0, 255)
                a = random.uniform(selected_config.get("pixel_opacity_min", 0), selected_config.get("pixel_opacity_max", 0.3))
                
                draw.rectangle([x, y, x + selected_config.get("pixel_size", 16) - 1, y + selected_config.get("pixel_size", 16) - 1], fill=(r, g, b, int(255*a)))
        noise_image = Image.alpha_composite(noise_image, overlay)

    # Emoji
    if selected_config.get("emoji", False):
        emojo_res = requests.get("https://uploader.snaipix.com/get_image_emoji.php", headers={"content-type": "image/png"})
        emoji_image = Image.open(io.BytesIO(emojo_res.content))
        emoji_image = emoji_image.resize((int(32*selected_config.get("emoji_scale_factor", 1.2)), int(32*selected_config.get("emoji_scale_factor", 1.2))))

        emoji_data = emoji_image.getdata()
        emoji_new_data = []
        for item in emoji_data:
            emoji_new_data.append((item[0], item[1], item[2], int(item[3] * selected_config.get("emoji_opacity", 1))))
        emoji_image.putdata(emoji_new_data)

        for i in range(int(selected_config.get("emoji_count", 30))):
            noise_image.paste(emoji_image, (random.randint(0, background_width), random.randint(0, background_height)), mask=emoji_image.split()[-1])

    noise_image.save(tempFolder / noise_tmp_file)

    if "libx" in video_encoder:
        input_stream = ffmpeg.input(video_path)
    else:
        input_stream = ffmpeg.input(video_path, hwaccel="d3d11va" if video_encoder == "h264_amf" else "cuda")
    input_video_audio = input_stream.audio
    input_video_stream = input_stream.video.filter('format', 'rgba')

    if selected_config.get("is_9_16", False):
        input_video_stream = input_video_stream.filter("scale", "1080", "-2")

    if selected_config.get("chromokey", False):
        input_video_stream = input_video_stream.filter("colorkey", color=selected_config.get("chromokey_color", "#000000").replace("#", "0x"), similarity=selected_config.get("chromokey_similarity", 0.1), blend=selected_config.get("chromokey_blend", 0))

    noise_stream = ffmpeg.input(str(tempFolder / noise_tmp_file)).filter("scale", width=background_width, height=background_height)

    if selected_config.get("watermark", False):
        text_positions = {
            "Слева сверху": ("10", "10"),
            "Вверху по центру": ("(w-text_w)/2", "10"),
            "Справа вверху": ("w-tw-10", "10"),
            "Слева внизу": ("10", "h-th-10"),
            "Внизу по центру": ("(w-text_w)/2", "h-th-10"),
            "Справа внизу": ("w-tw-10", "h-th-10"),
            "По центру": ("(w-text_w)/2", "(h-text_h)/2")
        }
        text_x, text_y = text_positions[selected_config.get("watermark_position", "Слева сверху")] if selected_config.get("watermark_position", "Слева сверху") in text_positions else random.choice(list(text_positions.values()))
        input_video_stream = input_video_stream.filter("drawtext", text=selected_config.get("watermark_text", "watermark"), fontfile=f"C:/Windows/fonts/{selected_config.get('watermark_font', 'ARIALN.TTF')}", fontcolor=f"0xFFFFFF{hex(int(selected_config.get('watermark_opacity', 1)*255))[2:].upper()}", fontsize=selected_config.get("watermark_size", 100), x=text_x, y=text_y)

    if selected_config.get("draw_text", False) and os.path.exists(selected_config.get("draw_text_font", "")) and len(os.listdir(selected_config.get("draw_text_font", ""))) > 0:
        font_file = random.choice(os.listdir(selected_config.get("draw_text_font", "")))
        font_file = os.path.join(selected_config.get("draw_text_font", ""), font_file)

        pos_x = random.uniform(selected_config.get("draw_text_pos_x_min", 0), selected_config.get("draw_text_pos_x_max", 1))
        pos_y = random.uniform(selected_config.get("draw_text_pos_y_min", 0), selected_config.get("draw_text_pos_y_max", 1))

        x_expr = f"min((w-tw), w*{pos_x})"
        y_expr = f"min((h-th), h*{pos_y})"

        if selected_config.get("draw_text_move_x", False):
            amp = random.uniform(50, 250)
            speed = random.uniform(0.5, 5)
            x_expr =  f"min((w-tw), w*{pos_x} + {amp}*sin(t*{speed}))"
        if selected_config.get("draw_text_move_y", False):
            amp = random.uniform(50, 250)
            speed = random.uniform(0.5, 5)
            y_expr = f"min((h-th), h*{pos_y} + {amp}*sin(t*{speed}))"

        fontsize_expr = random.uniform(selected_config.get("draw_text_size_min", 100), selected_config.get("draw_text_size_max", 100))

        if selected_config.get("draw_text_dynamic_size", False):
            speed_size = random.uniform(0.5, 2)
            fontsize_expr = f"{fontsize_expr} + 20*sin(t*{speed_size})"

        input_video_stream = input_video_stream.filter("drawtext",
                                                        text=generate_formatted_string(selected_config.get("draw_text_text", "")),
                                                        x=f'{x_expr}-(tw/2)',
                                                        y=f'{y_expr}-(th/2)',
                                                        alpha=random.uniform(selected_config.get("draw_text_alpha_min", 1), selected_config.get("draw_text_alpha_max", 1)),
                                                        fontfile=font_file,
                                                        fontsize=fontsize_expr,
                                                        fontcolor=generate_formatted_string(selected_config.get("draw_text_color", "")))

    if selected_config.get("apply_background", False):
        if tmp_file.endswith(".mp4"):
            background_info, background_audio_info = probe_video(str(tempFolder / tmp_file))
            background_duration = float(background_info["duration"])

            background = ffmpeg.input(str(tempFolder / tmp_file))
            background_audio = background.audio
            background_stream = background.video

            if selected_config.get("clip", False) and background_duration > duration:
                rnd = random.uniform(0, 1)
                background_stream = background_stream.filter("trim", start=rnd*(background_duration-duration), duration=duration).filter("setpts", "PTS-STARTPTS")
                if background_audio_info is not None:
                    background_audio = background_audio.filter("atrim", start=rnd*(background_duration-duration), duration=duration).filter("asetpts", "PTS-STARTPTS")
            else:
                background_stream = background_stream.filter("trim", duration=duration)
                if background_audio_info is not None:
                    background_audio = background_audio.filter("atrim", duration=duration).filter("asetpts", "PTS-STARTPTS")

            
            if background_audio is not None:
                if selected_config.get("background_audio_volume", False):
                    background_audio = background_audio.filter("volume", random.uniform(selected_config.get("background_audio_volume_min", 0.5), selected_config.get("background_audio_volume_max", 1.5)))

                input_video_audio = ffmpeg.filter([input_video_audio, background_audio], "amix", inputs=2, duration="longest", dropout_transition=2)

        else:
            background_stream = ffmpeg.input(str(tempFolder / tmp_file), loop=1).filter('format', 'yuv420p').filter("trim", duration=duration)

        if selected_config.get("video_position", "По центру") == "По центру":
            if selected_config.get("background_blur", False):
                background_stream = background_stream.filter("gblur", sigma=selected_config.get("background_blur_value", 0))
            if selected_config.get("zoom", False):
                background_stream = background_stream.filter("zoompan", z="if(lte(mod(on,120),60),zoom+0.1,zoom-0.1)", x='iw/2-(iw/zoom)/2', y='ih/2-(ih/zoom)/2', d=25 * duration)
            background_stream = background_stream.filter("scale", width=background_width, height=background_height).filter("trim", duration=duration)

            x_offset = random.randint(0, int(background_width - width))
            y_offset = random.randint(0, int(background_height - height))
            
            if selected_config.get("is_9_16", False):
                x_offset = "(W-w)/2"
                y_offset = "(H-h)/2"
            elif not selected_config.get("random_position", False):
                x_offset = int(selected_config.get("background_size_left", 0))
                y_offset = int(selected_config.get("background_size_top", 0))

            if selected_config.get("rounded_border", False):
                radius = selected_config.get("border_radius", 40)
                input_video_stream = input_video_stream.filter("geq", lum='p(X,Y)', a=f"if(gt(abs(W/2-X),W/2-{radius})*gt(abs(H/2-Y),H/2-{radius}),if(lte(hypot({radius}-(W/2-abs(W/2-X)),{radius}-(H/2-abs(H/2-Y))),{radius}),255,0),255)")
            if selected_config.get("border", False):
                border_size = selected_config.get("border_size", 10)
                border_color = selected_config.get("border_color", "black")
                input_video_stream = input_video_stream.filter("pad", f"iw+{border_size}", f"ih+{border_size}", f"iw-{border_size}", f"ih-{border_size}", border_color)

            if selected_config.get("image_opacity", 1) < 1:
                input_video_stream = input_video_stream.filter("colorchannelmixer", aa=selected_config.get("image_opacity", 1))
                
            if selected_config.get("smooth_appear", False):
                input_video_stream = input_video_stream.filter("tpad", start_duration=selected_config.get("smooth_appear_st", 3)).setpts("PTS-STARTPTS").filter("fade", type="in", start_time=selected_config.get("smooth_appear_st", 3), duration=selected_config.get("smooth_appear_dur", 5))
                input_video_audio = input_video_audio.filter("adelay", delays=f"{selected_config.get('smooth_appear_st', 3)*1000}|{selected_config.get('smooth_appear_st', 3)*1000}").filter('asetpts', 'PTS-STARTPTS').filter("afade", type="in", start_time=selected_config.get("smooth_appear_st", 3), duration=selected_config.get("smooth_appear_dur", 5))

            output_stream = ffmpeg.overlay(background_stream, input_video_stream, x=f"max(0,min(W-w,(W-w)/2+(W/4-W/8)*sin({selected_config.get('speed_x', 1)}*PI*t/{selected_config.get('oscillations_x', 2)})))" if selected_config.get("move_x", False) else x_offset, y=f"max(0,min(H-h,(H-h)/2+(H/4-H/8)*sin({selected_config.get('speed_y', 1)}*PI*t/{selected_config.get('oscillations_y', 4)})))" if selected_config.get("move_y", False) else y_offset)
        elif selected_config.get("video_position", "По центру") == "Сверху":
            background_stream = background_stream.filter("scale", width, -1).filter("trim", duration=duration)
            output_stream = ffmpeg.filter([input_video_stream, background_stream], "vstack")
        elif selected_config.get("video_position", "По центру") == "Снизу":
            background_stream = background_stream.filter("scale", width, -1).filter("trim", duration=duration)
            output_stream = ffmpeg.filter([background_stream, input_video_stream], "vstack")
        elif selected_config.get("video_position", "По центру") == "Слева":
            background_stream = background_stream.filter("scale", -1, height).filter("trim", duration=duration)
            output_stream = ffmpeg.filter([input_video_stream, background_stream], "hstack")
        elif selected_config.get("video_position", "По центру") == "Справо":
            background_stream = background_stream.filter("scale", -1, height).filter("trim", duration=duration)
            output_stream = ffmpeg.filter([background_stream, input_video_stream], "hstack")
    else:
        output_stream = input_video_stream


    if selected_config.get("grid_mask", False) and len(selected_config.get("grid_mask_folder", "")) > 0 and os.path.exists(selected_config.get("grid_mask_folder", "")):
        grid_mask_files = [file for file in os.listdir(selected_config.get("grid_mask_folder", "")) if file.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff'))]
        
        if grid_mask_files:
            grid_mask_file = random.choice(grid_mask_files)
            zoomscale = random.uniform(selected_config.get('grid_mask_scale_min', 0.001), selected_config.get('grid_mask_scale_max', 0.005))
            grid_mask_stream = ffmpeg.input(os.path.join(selected_config.get("grid_mask_folder", ""), grid_mask_file)).filter(
                "zoompan",
                z = f"if(lte(mod(on+{random.randint(0, 10)},120),60),zoom+{zoomscale}*sin(on*0.05),zoom-{zoomscale}*cos(on*0.07))",
                x="iw/2-(iw/zoom)/2",
                y="ih/2-(ih/zoom)/2",
                s=f"{int(background_width*1.5)}x{int(background_height*1.5)}",
                d=25 * duration
            )

            mask_w = int(background_width * 1.5)
            mask_h = int(background_height * 1.5)
            video_w = background_width
            video_h = background_height

            x_min = video_w - mask_w
            y_min = video_h - mask_h

            amp_x = abs(x_min) // 2
            amp_y = abs(y_min) // 2

            speed = random.uniform(selected_config.get('grid_mask_speed_min', 0.1), selected_config.get('grid_mask_speed_max', 1))

            freq_x = round(random.uniform(0.008, 0.015) * speed, 5)
            freq_y = round(random.uniform(0.008, 0.015) * speed, 5)
            phase_x = round(random.uniform(0, 6.28), 5)
            phase_y = round(random.uniform(0, 6.28), 5)

            x_expr = f"{x_min // 2} + {amp_x}*sin(n*{freq_x}+{phase_x})"
            y_expr = f"{y_min // 2} + {amp_y}*cos(n*{freq_y}+{phase_y})"

            output_stream = ffmpeg.overlay(output_stream, grid_mask_stream, x=x_expr, y=y_expr)

    output_stream = ffmpeg.overlay(output_stream, noise_stream, x=0, y=0)

    if selected_config.get("set_brightness", False):
        output_stream = output_stream.filter("eq", brightness=random.uniform(selected_config.get("brightness_min", -0.1), selected_config.get("brightness_max", 0.1)))

    if selected_config.get("fadein", False):
        output_stream = output_stream.filter("fade", type="in", duration=selected_config.get("fadein_duration", 5))
    
    if selected_config.get("fadeout", False):
        output_stream = output_stream.filter("fade", type="out", start_time=duration-selected_config.get("fadeout_duration", 5), duration=selected_config.get("fadeout_duration", 5))

    if selected_config.get("snow", False):
        snow_stream = ffmpeg.input(str(tempFolder / tmp_snow_file)).filter("trim", duration=duration)
        output_stream = ffmpeg.overlay(output_stream, snow_stream, x="40*sin(t*2*PI/5)", y=f"((H+{background_height})*-cos(t*0.1*PI/3))-({background_height*2}-H/2)")

    if selected_config.get("particle", False):
        offset_between = int(background_width / (selected_config.get("particle_count", 10)-1))
        for particle_index in range(selected_config.get("particle_count", 10)):
            particle_stream = ffmpeg.input(str(tempFolder / tmp_particle_file)).filter("trim", duration=duration).filter_multi_output('split').stream(particle_index)
            output_stream = ffmpeg.overlay(output_stream, particle_stream, x=f"{int(offset_between*particle_index)}+{offset_between}*sin(t*2*PI/5)", y=f"H/2+H/2*cos(t*{random.uniform(0, 1)}*PI/3)")    

    if selected_config.get("dynamic_noise", False):
        output_stream = output_stream.filter('noise', alls=5, allf="t+u")

    if selected_config.get("random_speed", False):
        def process_video_speed(stream, start, end, expr, stream_no):
            return stream.filter_multi_output('split').stream(stream_no).trim(start=start, end=end).setpts(expr).setpts('PTS-STARTPTS')

        parts = []
        audio_parts = []
        speed_up = random.randint(0, 1) == 1
        stream_no = 0
        for start, end in split_number(duration, selected_config.get("random_speed_segments", 6)):
            speedval = random.uniform(selected_config.get('random_speed_min', 1), selected_config.get('random_speed_max', 2))
            parts.append(process_video_speed(output_stream, start, end, f"PTS/{speedval}" if speed_up else f"{speedval}*PTS", stream_no))
            audio_parts.append(ffmpeg.input(video_path).audio.filter("atrim", start=start, end=end).filter("atempo", speedval if speed_up else f"1/{speedval}").filter('asetpts', 'PTS-STARTPTS'))
            stream_no += 1
            speed_up = not speed_up

        output_stream = ffmpeg.concat(*parts, v=1, a=0).node[0]
        input_video_audio = ffmpeg.concat(*audio_parts, v=0, a=1).node[0]

    if selected_config.get("video_position", "По центру") in ["Справо", "Слева"]:
        output_stream = output_stream.filter("scale", 1920, -1)
    elif selected_config.get("video_position", "По центру") in ["Снизу", "Сверху"]:
        output_stream = output_stream.filter("scale", -1, 1920)
    else:
        if selected_config.get("video_quality", "1080p") != "Не изменять":
            video_quality = int(selected_config.get("video_quality", "1080p").replace("p", ""))

            if width > height:
                output_stream = output_stream.filter("scale", -1, video_quality)
            else:
                output_stream = output_stream.filter("scale", video_quality, -1)

    output_stream = output_stream.filter("scale", width="trunc(iw/2)*2", height="trunc(ih/2)*2")
    output_stream = output_stream.filter('fps', fps=25, round='up')
    fake = faker.Faker()

    metadata = {
        "metadata:g:0": f"title={fake.name()}"
    }

    if selected_config.get("random_metadata", False):
        metadata = {
            "metadata:s:v:0": "handler_name=Core Media Video",
            "metadata:s:v:2": f"creation_time={(datetime.now() - timedelta(hours=random.randint(1, 5))).strftime('%Y-%m-%dT%H:%M:%S.000000Z')}",
            "metadata:s:a:0": "handler_name=Core Media Video",
            "metadata:s:a:2": f"creation_time={(datetime.now() - timedelta(hours=random.randint(1, 5))).strftime('%Y-%m-%dT%H:%M:%S.000000Z')}",
            "metadata:g:0": "major_brand=mp42",
            "metadata:g:1": "minor_version=1",
            "metadata:g:2": f"creation_time={(datetime.now() - timedelta(hours=random.randint(1, 5))).strftime('%Y-%m-%dT%H:%M:%S.000000Z')}",
        }
    
    try:
        if selected_config.get("random_audio", False):
            if selected_config.get("audio_random_volume", False):
                input_video_audio = input_video_audio.filter("volume", random.uniform(selected_config.get("audio_random_volume_min", 0.7), selected_config.get("audio_random_volume_max", 1.5)))
            if selected_config.get("audio_music", False) and len(selected_config.get("audio_music_path", "")) > 0:
                audio_files = [file for file in os.listdir(selected_config.get("audio_music_path", "")) if file.lower().endswith(('.mp3', '.wav', '.ogg'))]
                audio_files = audio_files[render_index % len(audio_files)]
                music_info = get_audio_info(os.path.join(selected_config.get("audio_music_path", ""), audio_files))

                music_stream = ffmpeg.input(os.path.join(selected_config.get("audio_music_path", ""), audio_files))
                if music_info is not None and float(music_info.get("duration", "0")) > duration and selected_config.get("music_clip", False):
                    music_stream = music_stream.filter("volume", random.uniform(selected_config.get("music_volume_min", 1), selected_config.get("music_volume_max", 1))).filter("atrim", start=random.uniform(0, 1)*(float(music_info.get("duration", "0"))-duration), duration=duration).filter("asetpts", "PTS-STARTPTS")
                else:
                    music_stream = music_stream.filter("volume", random.uniform(selected_config.get("music_volume_min", 1), selected_config.get("music_volume_max", 1))).filter("atrim", duration=duration)
                input_video_audio = ffmpeg.filter([input_video_audio, music_stream], "amix", inputs=2, duration="longest")
            if selected_config.get("audio_noise", False):
                noise_audio = ffmpeg.input(f"anoisesrc=a={random.uniform(selected_config.get('audio_noise_volume_min', 0.1), selected_config.get('audio_noise_volume_max', 0.3))}:c={random.choice(['white', 'pink', 'brown', 'blue', 'violet', 'velvet'])}", f='lavfi', t=duration).filter("volume", random.uniform(0.1, 0.3))
                input_video_audio = ffmpeg.filter([input_video_audio, noise_audio], "amix", inputs=2, duration="longest")
        if video_encoder == "libx265":
            final_stream = ffmpeg.output(output_stream, input_video_audio, dist_path, **metadata, map_metadata=-1, bitexact=None, acodec='aac', threads=selected_config.get("threads", 4), vcodec=video_encoder, crf="28", preset="fast", **{"tag:v": "hvc1"}).global_args("-flags", "+bitexact").global_args("-fflags", "+bitexact").global_args("-flags:v", "+bitexact")
        elif video_encoder == "h264_nvenc":
            final_stream = ffmpeg.output(output_stream, input_video_audio, dist_path, **metadata, map_metadata=-1, bitexact=None, acodec='aac', threads=selected_config.get("threads", 4), vcodec=video_encoder, **{"preset": "slow", "rc": "vbr_hq", "cq": "19"}).global_args("-flags", "+bitexact").global_args("-fflags", "+bitexact").global_args("-flags:v", "+bitexact")
        else:
            final_stream = ffmpeg.output(output_stream, input_video_audio, dist_path, **metadata, map_metadata=-1, bitexact=None, acodec='aac', threads=selected_config.get("threads", 4), vcodec=video_encoder, **{"qscale:v": "3"}).global_args("-flags", "+bitexact").global_args("-fflags", "+bitexact").global_args("-flags:v", "+bitexact")
        ffmpeg.run(final_stream, cmd="ffmpeg" if platform.system() in ["Darwin", "Linux"] else "C:/BelfortUniq/ffmpeg/bin/ffmpeg.exe", overwrite_output=True)
    except Exception as e:
        print(repr(e))
        if video_encoder == "libx265":
            final_stream = ffmpeg.output(output_stream, dist_path, **metadata, map_metadata=-1, bitexact=None, threads=selected_config.get("threads", 4), vcodec=video_encoder, crf="28", preset="fast", **{"tag:v": "hvc1"}).global_args("-flags", "+bitexact").global_args("-fflags", "+bitexact").global_args("-flags:v", "+bitexact")
        elif video_encoder == "h264_nvenc":
            final_stream = ffmpeg.output(output_stream, dist_path, **metadata, map_metadata=-1, bitexact=None, threads=selected_config.get("threads", 4), vcodec=video_encoder, **{"preset": "slow", "rc": "vbr_hq", "cq": "19"}).global_args("-flags", "+bitexact").global_args("-fflags", "+bitexact").global_args("-flags:v", "+bitexact")
        else:
            final_stream = ffmpeg.output(output_stream, dist_path, **metadata, map_metadata=-1, bitexact=None, threads=selected_config.get("threads", 4), vcodec=video_encoder, **{"qscale:v": "3"}).global_args("-flags", "+bitexact").global_args("-fflags", "+bitexact").global_args("-flags:v", "+bitexact")
        ffmpeg.run(final_stream, cmd="ffmpeg" if platform.system() in ["Darwin", "Linux"] else "C:/BelfortUniq/ffmpeg/bin/ffmpeg.exe", overwrite_output=True)

    try:
        if selected_config.get("apply_background", False):
            Path(tempFolder / tmp_file).unlink()
    except Exception as e: pass
    try:
        if selected_config.get("snow", False):
            Path(tempFolder / tmp_snow_file).unlink()
    except Exception as e: pass
    try:
        if selected_config.get("particle", False):
            Path(tempFolder / tmp_particle_file).unlink()
    except Exception as e: pass
    try:
        Path(tempFolder / noise_tmp_file).unlink()
    except Exception as e: pass

    return dist_path


def random_linear_gradient(draw, x0, y0, x1, y1, start_color, end_color):
    gradient = Image.new('RGBA', (abs(x1 - x0), abs(y1 - y0)))
    step = (
        (end_color[0] - start_color[0]) // gradient.width,
        (end_color[1] - start_color[1]) // gradient.width,
        (end_color[2] - start_color[2]) // gradient.width
    )
    for i in range(gradient.width):
        color = (
            start_color[0] + step[0] * i,
            start_color[1] + step[1] * i,
            start_color[2] + step[2] * i
        )
        draw.line((x0 + i, y0, x0 + i, y1), fill=color)


def draw_gradient_line(draw, start, end, start_color, end_color, width=1):
    x0, y0 = start
    x1, y1 = end
    length = max(abs(x1 - x0), abs(y1 - y0))
    for i in range(length):
        ratio = i / float(length)
        r = int(start_color[0] * (1 - ratio) + end_color[0] * ratio)
        g = int(start_color[1] * (1 - ratio) + end_color[1] * ratio)
        b = int(start_color[2] * (1 - ratio) + end_color[2] * ratio)
        x = int(x0 + (x1 - x0) * ratio)
        y = int(y0 + (y1 - y0) * ratio)
        draw.point((x, y), fill=(r, g, b))


def slice_list(lst, N):
    k, m = divmod(len(lst), N)
    return [lst[i*k + min(i, m):(i+1)*k + min(i+1, m)] for i in range(N)]

def add_rounded_corners(im, radius):
    mask = Image.new("L", im.size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle([0, 0, im.size[0], im.size[1]], radius, fill=255)
    im.putalpha(mask)
    return im

def custom_unique(image: Image.Image, params: RandomDict):
    # Background
    background = None
    if params.get("generate_background", False):
        width, height = image.size
        
        background = Image.new("RGBA", (int(width+(400 * params.get("background_scale", 1))), int(height+(300 * params.get("background_scale", 1)))))

        draw = ImageDraw.Draw(background)
        draw.rectangle((0, 0, int(width+(400 * params.get("background_scale", 1))), int(height+(300 * params.get("background_scale", 1)))), (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255), 255))

        for _ in range(random.randint(10, 20)):
            x = int(int(width+(400 * params.get("background_scale", 1)))*random.uniform(0, 1))
            y = int(int(height+(300 * params.get("background_scale", 1)))*random.uniform(0, 1))
            w = 100 * random.uniform(0.1, 10)
            h = 100 * random.uniform(0.1, 10)
            start_color = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255), 255)
            end_color = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255), 255)
            
            for i in range(int(w)):
                r = int(start_color[0] * (1 - i / w) + end_color[0] * (i / w))
                g = int(start_color[1] * (1 - i / w) + end_color[1] * (i / w))
                b = int(start_color[2] * (1 - i / w) + end_color[2] * (i / w))
                col = (r, g, b, 255)
                
                draw.line([(x + i, y), (x + i, y + h)], fill=col)
            
        for _ in range(random.randint(10, 20)):
            x = int(int(width+(400 * params.get("background_scale", 1)))*random.uniform(0, 1))
            y = int(int(height+(300 * params.get("background_scale", 1)))*random.uniform(0, 1))
            w = int(int(width+(400 * params.get("background_scale", 1)))*random.uniform(0, 1))
            h = int(int(height+(300 * params.get("background_scale", 1)))*random.uniform(0, 1))
            start_color = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))
            end_color = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))
            draw_gradient_line(draw, (x, y), (w, h), start_color, end_color)

        for _ in range(random.randint(10, 20)):
            x = int(int(width+(400 * params.get("background_scale", 1)))*random.uniform(0, 1))
            y = int(int(height+(300 * params.get("background_scale", 1)))*random.uniform(0, 1))
            w = 100 * random.uniform(0.1, 3)
            h = 100 * random.uniform(0.1, 3)
            col = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255), 255)
            draw.ellipse((x, y, x+w, y+h), fill=col)

        del draw
    else:
        if background is None and len(params.get("bg_images_folder", "").strip()) > 0 or os.path.exists(params.get("bg_images_folder", "")):
            image_files = params.get("image_files", None)
            if image_files is None:
                image_files = [file for file in os.listdir(params.get("bg_images_folder", "")) if file.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff'))]
            if len(image_files) == 0: background = None
            else:
                random_image = random.choice(image_files)
                if not random_image: background = None
                else: 
                    background = Image.open(os.path.join(params.get("bg_images_folder", ""), random_image))
                    if params.get("remove_used_bg", False):
                        os.unlink(os.path.join(params.get("bg_images_folder", ""), random_image))
        
        if background is None:
            if params.get("ai_generation", False):
                background = Image.open(io.BytesIO(generate_image_sync(params.get("prompt", ""), params.get("negative_prompt", ""), params.get("shape", "portrait"))))
            else:
                res = requests.get("https://uploader.snaipix.com/get_image.php", headers={"content-type": "image/png"})
                background = Image.open(io.BytesIO(res.content))
    
    # Background blur
    try:
        if params.get("background_blur", False):
            background = background.filter(ImageFilter.GaussianBlur(radius=params.get("background_blur_value", 0)))
    except Exception: raise Exception("Failed to blur background")

    # Mirror
    if params.get("mirror_x", False):
        background = ImageOps.mirror(background)
    if params.get("mirror_y", False):
        background = ImageOps.flip(background)

    # Pixel
    try:
        image = image.convert('RGBA')
        if params.get("enable_pixel", False):
            width, height = image.size
            overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
            draw = ImageDraw.Draw(overlay)
            for y in range(0, height, params.get("pixel_size", 1)):
                for x in range(0, width, params.get("pixel_size", 1)):
                    r = random.randint(0, 255)
                    g = random.randint(0, 255)
                    b = random.randint(0, 255)
                    a = random.uniform(params.get("pixel_opacity_min", 0.2), params.get("pixel_opacity_max", 0.2))
                    
                    draw.rectangle([x, y, x + params.get("pixel_size", 1) - 1, y + params.get("pixel_size", 1) - 1], fill=(r, g, b, int(255*a)))
            image = Image.alpha_composite(image, overlay)
    except Exception: raise Exception("Failed to add pixel effect")

    # Noise
    if not params.get("noise_all", False) and params.get("noise_enabled", False):
        image_array = np.array(image)
        noise = np.random.uniform(low=0, high=255*params.get("noise_intensity", 0.3), size=image_array.shape).astype(np.uint16)
        noisy_image_array = image_array.astype(np.int16) + noise
        noisy_image_array = np.clip(noisy_image_array, 0, 255)
        image = Image.fromarray(noisy_image_array.astype(np.uint8))

    # Border radius
    if params.get("rounded_border", False):
        image = add_rounded_corners(image, params.get("border_radius", 40))

    # Rotate
    image = image.convert('RGBA')
    image = image.rotate(int(random.uniform(float(params.get("rotate_angle_min", 0)), float(params.get("rotate_angle_max", 0)))), expand=True)

    try:
        if params.get("image_blur", False):
            image = image.filter(ImageFilter.GaussianBlur(radius=params.get("image_blur_value", 0)))
    except Exception: raise Exception("Failed to blur background")

    # Overlay
    width, height = image.size
    if params.get("apply_background", False) and background is not None:
        background = background.convert("RGBA")

        if params.get("image_opacity", 1) < 0:
            data = image.getdata()
            new_data = []
            for item in data:
                new_data.append((item[0], item[1], item[2], int(item[3] * params.get("image_opacity", 1))))
            image.putdata(new_data)

        background = background.resize((int(width+(400*params.get("background_scale", 1))), int(height+(300*params.get("background_scale", 1)))))
        x_offset = random.randint(0, int(width + (400 * params.get("background_scale", 1)) - width))
        y_offset = random.randint(0, int(height + (300 * params.get("background_scale", 1)) - height))
        
        if params.get("random_position", False):
            x_position = x_offset
            y_position = y_offset
        else:
            x_position = int((width+(400*params.get("background_scale", 1)))/2)-int(width/2)
            y_position = int((height+(300*params.get("background_scale", 1)))/2)-int(height/2)
        
        background.paste(image, (x_position, y_position), image.split()[-1])
    else:
        background = image

    # Noise
    if params.get("noise_all", False) and params.get("noise_enabled", False):
        image_array = np.array(background)
        noise = np.random.uniform(low=0, high=255*params.get("noise_intensity", 0.3), size=image_array.shape).astype(np.uint16)
        noisy_image_array = image_array.astype(np.int16) + noise
        noisy_image_array = np.clip(noisy_image_array, 0, 255)
        background = Image.fromarray(noisy_image_array.astype(np.uint8))

    # Lines
    width, height = background.size
    draw = ImageDraw.Draw(background)
    if params.get("draw_lines", False):
        for y in np.arange(0, 1, 0.01):
            for x in np.arange(random.uniform(0, 0.3), 1, random.uniform(0.1, 0.3)):
                color = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255), 255)
                draw.line((int(x * width), int(y * height), int(x * width + int(params.get("line_width", 5))), int(y * height + int(params.get("line_width", 5)))), fill=color, width=int(params.get("line_thickness", 1)))

    # Emoji
    if params.get("emoji", False):
        emojo_res = requests.get("https://uploader.snaipix.com/get_image_emoji.php", headers={"content-type": "image/png"})
        emoji_image = Image.open(io.BytesIO(emojo_res.content))
        emoji_image = emoji_image.resize((int(32*params.get("emoji_scale_factor", 1.2)), int(32*params.get("emoji_scale_factor", 1.2))))

        emoji_data = emoji_image.getdata()
        emoji_new_data = []
        for item in emoji_data:
            emoji_new_data.append((item[0], item[1], item[2], int(item[3] * params.get("emoji_opacity", 1))))
        emoji_image.putdata(emoji_new_data)

        for i in range(int(params.get("emoji_count", 30))):
            background.paste(emoji_image, (random.randint(0, width), random.randint(0, height)), mask=emoji_image.split()[-1])

    # Snow
    if params.get("snow", False):
        custom_snow = False
        if params.get("snow_dir", "") != "" and os.path.exists(params.get("snow_dir", "")):
            snow_files = [file for file in os.listdir(params.get("snow_dir", "")) if file.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff'))]
            if len(snow_files) > 0:
                custom_snow = True
                
                for _ in range(params.get("snow_count", 100)):
                    x = random.randint(0, width)
                    y = random.randint(0, height)
                    size = random.randint(params.get("snow_size_min", 1), params.get("snow_size_max", 5))
                    custom_snow_image = Image.open(f"{params.get('snow_dir', '')}/{random.choice(snow_files)}").resize((size, size)).convert('RGBA')
                    background.paste(custom_snow_image, (x, y), mask=custom_snow_image)
                
        if not custom_snow:
            for _ in range(params.get("snow_count", 100)):
                x = random.randint(0, width)
                y = random.randint(0, height)
                r = random.randint(params.get("snow_size_min", 1), params.get("snow_size_max", 5))
                draw.ellipse((x-r, y-r, x+r, y+r), fill="white")
    
    # Color correction
    if params.get("color_correction", False):
        width, height = background.size
        enhancer = ImageEnhance.Color(background)
        background = enhancer.enhance(0.5)

    # Random Size
    if params.get("random_size", False):
        width, height = background.size
        resize_factor = random.uniform(0.05, 0.1)
        background = background.resize((int(width * (1+resize_factor)), int(height * (1+resize_factor))))

    # Final image size
    if params.get("final_image_size", 100) != 100:
        background = background.resize((int(background.width * (params.get("final_image_size", 100) / 100)), int(background.height * (params.get("final_image_size", 100) / 100))))
    
    # Compression
    if params.get("quality", 100) != 100:
        compressed_image_io = io.BytesIO()
        
        background = background.convert("RGB")
        background.save(compressed_image_io, format="JPEG", quality=params.get("quality", 100), optimize=True, progressive=True)
        
        compressed_image_io.seek(0)
        
        return Image.open(compressed_image_io)
    else:
        background = background.convert("RGB")
        
        return background


class VideoUniqueError(Exception):
    pass


def PrerenderPhotos(thread, dir, selected_config, count, max_threads):
    try:
        image_files = [file for file in os.listdir(selected_config.get("bg_images_folder", "")) if file.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff'))]
        image_files = slice_list(image_files, max_threads)[thread]
    except Exception:
        image_files = None
    
    for i in range(count):
        secondindex = 0
        for path in sorted(selected_config.get("photoPath", [])):
            try:
                image = Image.open(path)
                noise_img = custom_unique(image, selected_config.copy())
                noise_img.save(f"{dir}/{thread}_{i}_{secondindex}.png")
                
                secondindex += 1
            except Exception as e: 
                print(traceback.format_exc())
    
def PreRenderVideos(thread, dir, selected_config, count, max_threads):
    render_index = count*thread

    try:
        selected_config["image_files"] = [file for file in os.listdir(selected_config.get("bg_images_folder", "")) if file.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff', '.mp4', '.webm', '.mov', '.avi'))]
        selected_config["image_files"] = slice_list(selected_config["image_files"], max_threads)[thread]
    except Exception:
        selected_config["image_files"] = None

    for i in range(count):
        secondindex = 0
        for path in sorted(selected_config.get("photoPath", [])):
            try:
                if selected_config.get("use_ffmpeg", False):
                    video_unique_new(path, f"{dir}/{thread}_{i}_{secondindex}.mp4", selected_config.copy(), render_index)
                else:
                    pass
                render_index += 1
                secondindex += 1
            except Exception as e: 
                print(traceback.format_exc())
