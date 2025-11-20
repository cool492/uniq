import os
from pathlib import Path
import platform
import json
import random

USER_INFORMATION = {}
SELECTED_NAME = "settings"

init_photoPath = []
init_removeUsedFile = False
init_noise_intensity = 0.1
init_noise_all = False
init_line_thickness = 1
init_line_width = 5
init_rotate_angle_min = 0
init_rotate_angle_max = 0
init_emoji = False
init_emoji_count = 30
init_emoji_scale_factor = 1.2
init_random_size = False
init_noise_enabled = False
init_draw_lines = False
init_color_correction = False
init_mirror_x = False
init_mirror_y = False
init_apply_background = True
init_image_opacity = 1
init_background_scale = 1
init_bg_images_folder = ""
init_background_size_left = 0
init_background_size_right = 0
init_background_size_top = 0
init_background_size_bottom = 0
init_video_position = "По центру"
init_generate_background = False
init_random_position = False
init_zoom = False
init_threads = 4
init_codec = "libx264"
init_particle = False
init_particle_size = 50
init_particle_count = 10
init_rounded_border = False
init_border_radius = 40
init_dynamic_noise = False
init_border = False
init_border_size = 10
init_oscillations_x = 2
init_move_x = False
init_speed_x = 1
init_oscillations_y = 4
init_move_y = False
init_speed_y = 1
init_random_metadata = False
init_random_audio = False
init_video_quality = "1080p"
init_snow = False
init_snow_count = 100
init_snow_size_min = 1
init_snow_size_max = 5
init_snow_dir = ""
init_set_brightness = False
init_brightness_min = -0.1
init_brightness_max = 0.1
init_fadein = False
init_fadein_duration = 5
init_fadeout = False
init_fadeout_duration = 5
init_random_speed = False
init_random_speed_segments = 6
init_random_speed_min = 1
init_random_speed_max = 1.2
init_watermark = False
init_watermark_position = "Случайное"
init_watermark_text = "watermark"
init_watermark_font = "ARIALN.TTF"
init_watermark_opacity = 1
init_watermark_size = 100
init_ai_generation = False
init_ai_generation_mirror = False
init_prompt = ""
init_negative_prompt = ""
init_emoji_opacity = 1
init_shape = "portrait"
init_audio_random_volume = False
init_audio_random_volume_min = 0.7
init_audio_random_volume_max = 1.5
init_audio_music = False
init_audio_music_path = ""
init_music_volume_min = 1
init_music_volume_max = 1
init_audio_noise = False
init_audio_noise_volume_min = 0.1
init_audio_noise_volume_max = 0.3
init_music_clip = False
init_new_filter_system = False
init_video_filters = []
init_use_ffmpeg = False
init_smooth_appear = False
init_smooth_appear_st = 5
init_smooth_appear_dur = 3
init_quality = 100
init_final_image_size = 100
init_is_9_16 = False
init_remove_used_bg = False
init_background_blur = False
init_background_blur_value = 0
init_image_blur = False
init_image_blur_value = 0

init_grid_mask = False
init_grid_mask_folder = ""
init_grid_mask_speed_min = 0.1
init_grid_mask_speed_max = 1
init_grid_mask_scale_min = 0.001
init_grid_mask_scale_max = 0.005

init_enable_pixel = False
init_pixel_size = 1
init_pixel_opacity_min = 0.2
init_pixel_opacity_max = 0.2

init_draw_text = False
init_draw_text_text = ""
init_draw_text_alpha_min = 1
init_draw_text_alpha_max = 1
init_draw_text_font = ""
init_draw_text_size_min = 100
init_draw_text_size_max = 100
init_draw_text_pos_x_min = 0.5
init_draw_text_pos_x_max = 0.5
init_draw_text_pos_y_min = 0.5
init_draw_text_pos_y_max = 0.5
init_draw_text_move_x = False
init_draw_text_move_y = False
init_draw_text_dynamic_size = False
init_draw_text_color = "0xFFFFFF"

init_chromokey = False
init_chromokey_color = "#000000"
init_chromokey_similarity = 0.1
init_chromokey_blend = 0


photoPath = []
removeUsedFile = False
noise_intensity = 0.1
noise_all = False
line_thickness = 1
line_width = 5
rotate_angle_min = 0
rotate_angle_max = 0
emoji = False
emoji_count = 30
emoji_scale_factor = 1.2
random_size = False
noise_enabled = False
draw_lines = False
color_correction = False
mirror_x = False
mirror_y = False
apply_background = True
image_opacity = 1
background_scale = 1
bg_images_folder = ""
background_size_left = 0
background_size_right = 0
background_size_top = 0
background_size_bottom = 0
video_position = "По центру"
generate_background = False
random_position = False
zoom = False
threads = 4
codec = "libx264"
particle = False
particle_size = 50
particle_count = 10
rounded_border = False
border_radius = 40
dynamic_noise = False
border = False
border_size = 10
oscillations_x = 2
move_x = False
speed_x = 1
oscillations_y = 4
move_y = False
speed_y = 1
random_metadata = False
random_audio = False
video_quality = "1080p"
snow = False
snow_count = 100
snow_size_min = 1
snow_size_max = 5
snow_dir = ""
set_brightness = False
brightness_min = -0.1
brightness_max = 0.1
fadein = False
fadein_duration = 5
fadeout = False
fadeout_duration = 5
random_speed = False
random_speed_segments = 6
random_speed_min = 1
random_speed_max = 1.2
watermark = False
watermark_position = "Случайное"
watermark_text = "watermark"
watermark_font = "ARIALN.TTF"
watermark_opacity = 1
watermark_size = 100
ai_generation = False
ai_generation_mirror = False
prompt = ""
negative_prompt = ""
emoji_opacity = 1
shape = "portrait"
audio_random_volume = False
audio_random_volume_min = 0.7
audio_random_volume_max = 1.5
audio_music = False
audio_music_path = ""
music_volume_min = 1
music_volume_max = 1
music_clip = False
audio_noise = False
audio_noise_volume_min = 0.1
audio_noise_volume_max = 0.3
new_filter_system = False
video_filters = []
use_ffmpeg = False
smooth_appear = False
smooth_appear_st = 5
smooth_appear_dur = 3
quality = 100
final_image_size = 100
is_9_16 = False
remove_used_bg = False
background_blur = False
background_blur_value = 0
image_blur = False
image_blur_value = 0

grid_mask = False
grid_mask_folder = ""
grid_mask_speed_min = 0.1
grid_mask_speed_max = 1
grid_mask_scale_min = 0.001
grid_mask_scale_max = 0.005

enable_pixel = False
pixel_size = 1
pixel_opacity_min = 0.2
pixel_opacity_max = 0.2

draw_text = False
draw_text_text = ""
draw_text_alpha_min = 1
draw_text_alpha_max = 1
draw_text_font = ""
draw_text_size_min = 100
draw_text_size_max = 100
draw_text_pos_x_min = 0.5
draw_text_pos_x_max = 0.5
draw_text_pos_y_min = 0.5
draw_text_pos_y_max = 0.5
draw_text_move_x = False
draw_text_move_y = False
draw_text_dynamic_size = False
draw_text_color = "0xFFFFFF"

chromokey = False
chromokey_color = "#000000"
chromokey_similarity = 0.1
chromokey_blend = 0


class RandomDict(dict):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.cached_values = {}
        self.can_random = False

    def __getitem__(self, key):
        if key + "_random_toggle" in self and key + "_random_chance" in self and super().get(key + "_random_toggle", False) and self.can_random and super().get(key, False):
            if key not in self.cached_values:
                self.cached_values[key] = random.randint(0, 100) <= super().get(key + "_random_chance", 100)
            return self.cached_values[key]
        if key in self:
            return super().__getitem__(key)
        raise KeyError(key)

    def get(self, key, default=None):
        if key + "_random_toggle" in self and key + "_random_chance" in self and super().get(key + "_random_toggle", False) and self.can_random and super().get(key, False):
            if key not in self.cached_values:
                self.cached_values[key] = random.randint(0, 100) <= super().get(key + "_random_chance", 100)
            return self.cached_values[key]
        if key in self:
            return super().get(key)
        return default

    def copy(self):
        d = RandomDict(super().copy())
        d.can_random = True
        return d



SETTINGS = RandomDict()


def load(name = "settings"):
    global SELECTED_NAME, SETTINGS, chromokey, chromokey_color, chromokey_similarity, chromokey_blend, enable_pixel, pixel_size, music_clip, draw_text_move_x, draw_text_color, draw_text_move_y, draw_text_dynamic_size, draw_text, draw_text_size_min, draw_text_size_max, draw_text_pos_x_max, draw_text_pos_x_min, draw_text_pos_y_max, draw_text_pos_y_min, draw_text_font, draw_text_text, draw_text_alpha_min, draw_text_alpha_max, pixel_opacity_min, pixel_opacity_max, grid_mask, grid_mask_folder, grid_mask_speed_min, grid_mask_speed_max, grid_mask_scale_min, grid_mask_scale_max, background_blur, background_blur_value, image_blur, image_blur_value, is_9_16, remove_used_bg, photoPath, quality, final_image_size, removeUsedFile, noise_intensity, noise_all, line_thickness, line_width, rotate_angle_min, rotate_angle_max, emoji, emoji_count, emoji_scale_factor, random_size, noise_enabled, draw_lines, color_correction, mirror_x, mirror_y, apply_background, image_opacity, background_scale, bg_images_folder, background_size_left, background_size_right, background_size_top, background_size_bottom, video_position, generate_background, random_position, zoom, threads, codec, particle, particle_size, particle_count, rounded_border, border_radius, dynamic_noise, border, border_size, oscillations_x, move_x, speed_x, oscillations_y, move_y, speed_y, random_metadata, random_audio, video_quality, snow, snow_count, snow_size_min, snow_size_max, snow_dir, set_brightness, brightness_min, brightness_max, fadein, fadein_duration, fadeout, fadeout_duration, random_speed, random_speed_segments, random_speed_min, random_speed_max, watermark, watermark_position, watermark_text, watermark_font, watermark_opacity, watermark_size, ai_generation, ai_generation_mirror, prompt, negative_prompt, emoji_opacity, shape, audio_random_volume, audio_random_volume_min, audio_random_volume_max, audio_music, audio_music_path, music_volume_min, music_volume_max, audio_noise, audio_noise_volume_min, audio_noise_volume_max, new_filter_system, video_filters, use_ffmpeg, smooth_appear, smooth_appear_st, smooth_appear_dur
    
    SELECTED_NAME = name

    tmpPath = Path("C:/BelfortUniq/configs")
    if platform.system() in ["Darwin", "Linux"]: tmpPath = Path.home() / "BelfortUniq" / "configs"
    
    if os.path.exists(tmpPath / (name + ".json")):
        with open(tmpPath / (name + ".json"), "r") as f:
            js = json.load(f)

            SETTINGS = RandomDict(js)
            
            SETTINGS["photoPath"] = js.get("photoPath", init_photoPath)
            SETTINGS["removeUsedFile"] = js.get("removeUsedFile", init_removeUsedFile)
            SETTINGS["noise_intensity"] = js.get("noise_intensity", init_noise_intensity)
            SETTINGS["noise_all"] = js.get("noise_all", init_noise_all)
            SETTINGS["line_thickness"] = js.get("line_thickness", init_line_thickness)
            SETTINGS["line_width"] = js.get("line_width", init_line_width)
            SETTINGS["rotate_angle_min"] = js.get("rotate_angle_min", init_rotate_angle_min)
            SETTINGS["rotate_angle_max"] = js.get("rotate_angle_max", init_rotate_angle_max)
            SETTINGS["emoji"] = js.get("emoji", init_emoji)
            SETTINGS["emoji_count"] = js.get("emoji_count", init_emoji_count)
            SETTINGS["emoji_scale_factor"] = js.get("emoji_scale_factor", init_emoji_scale_factor)
            SETTINGS["random_size"] = js.get("random_size", init_random_size)
            SETTINGS["noise_enabled"] = js.get("noise_enabled", init_noise_enabled)
            SETTINGS["draw_lines"] = js.get("draw_lines", init_draw_lines)
            SETTINGS["color_correction"] = js.get("color_correction", init_color_correction)
            SETTINGS["mirror_x"] = js.get("mirror_x", init_mirror_x)
            SETTINGS["mirror_y"] = js.get("mirror_y", init_mirror_y)
            SETTINGS["apply_background"] = js.get("apply_background", init_apply_background)
            SETTINGS["image_opacity"] = js.get("image_opacity", init_image_opacity)
            SETTINGS["background_scale"] = js.get("background_scale", init_background_scale)
            SETTINGS["bg_images_folder"] = js.get("bg_images_folder", init_bg_images_folder)
            SETTINGS["background_size_left"] = js.get("background_size_left", init_background_size_left)
            SETTINGS["background_size_right"] = js.get("background_size_right", init_background_size_right)
            SETTINGS["background_size_top"] = js.get("background_size_top", init_background_size_top)
            SETTINGS["background_size_bottom"] = js.get("background_size_bottom", init_background_size_bottom)
            SETTINGS["video_position"] = js.get("video_position", init_video_position)
            SETTINGS["generate_background"] = js.get("generate_background", init_generate_background)
            SETTINGS["random_position"] = js.get("random_position", init_random_position)
            SETTINGS["zoom"] = js.get("zoom", init_zoom)
            SETTINGS["threads"] = js.get("threads", init_threads)
            SETTINGS["codec"] = js.get("codec", init_codec)
            SETTINGS["particle"] = js.get("particle", init_particle)
            SETTINGS["particle_size"] = js.get("particle_size", init_particle_size)
            SETTINGS["particle_count"] = js.get("particle_count", init_particle_count)
            SETTINGS["rounded_border"] = js.get("rounded_border", init_rounded_border)
            SETTINGS["border_radius"] = js.get("border_radius", init_border_radius)
            SETTINGS["dynamic_noise"] = js.get("dynamic_noise", init_dynamic_noise)
            SETTINGS["border"] = js.get("border", init_border)
            SETTINGS["border_size"] = js.get("border_size", init_border_size)
            SETTINGS["oscillations_x"] = js.get("oscillations_x", init_oscillations_x)
            SETTINGS["move_x"] = js.get("move_x", init_move_x)
            SETTINGS["speed_x"] = js.get("speed_x", init_speed_x)
            SETTINGS["oscillations_y"] = js.get("oscillations_y", init_oscillations_y)
            SETTINGS["move_y"] = js.get("move_y", init_move_y)
            SETTINGS["speed_y"] = js.get("speed_y", init_speed_y)
            SETTINGS["random_metadata"] = js.get("random_metadata", init_random_metadata)
            SETTINGS["random_audio"] = js.get("random_audio", init_random_audio)
            SETTINGS["video_quality"] = js.get("video_quality", init_video_quality)
            SETTINGS["snow"] = js.get("snow", init_snow)
            SETTINGS["snow_count"] = js.get("snow_count", init_snow_count)
            SETTINGS["snow_size_min"] = js.get("snow_size_min", init_snow_size_min)
            SETTINGS["snow_size_max"] = js.get("snow_size_max", init_snow_size_max)
            SETTINGS["snow_dir"] = js.get("snow_dir", init_snow_dir)
            SETTINGS["set_brightness"] = js.get("set_brightness", init_set_brightness)
            SETTINGS["brightness_min"] = js.get("brightness_min", init_brightness_min)
            SETTINGS["brightness_max"] = js.get("brightness_max", init_brightness_max)
            SETTINGS["fadein"] = js.get("fadein", init_fadein)
            SETTINGS["fadein_duration"] = js.get("fadein_duration", init_fadein_duration)
            SETTINGS["fadeout"] = js.get("fadeout", init_fadeout)
            SETTINGS["fadeout_duration"] = js.get("fadeout_duration", init_fadeout_duration)
            SETTINGS["random_speed"] = js.get("random_speed", init_random_speed)
            SETTINGS["random_speed_segments"] = js.get("random_speed_segments", init_random_speed_segments)
            SETTINGS["random_speed_min"] = js.get("random_speed_min", init_random_speed_min)
            SETTINGS["random_speed_max"] = js.get("random_speed_max", init_random_speed_max)
            SETTINGS["watermark"] = js.get("watermark", init_watermark)
            SETTINGS["watermark_position"] = js.get("watermark_position", init_watermark_position)
            SETTINGS["watermark_text"] = js.get("watermark_text", init_watermark_text)
            SETTINGS["watermark_font"] = js.get("watermark_font", init_watermark_font)
            SETTINGS["watermark_opacity"] = js.get("watermark_opacity", init_watermark_opacity)
            SETTINGS["watermark_size"] = js.get("watermark_size", init_watermark_size)
            SETTINGS["ai_generation"] = js.get("ai_generation", init_ai_generation)
            SETTINGS["ai_generation_mirror"] = js.get("ai_generation_mirror", init_ai_generation_mirror)
            SETTINGS["prompt"] = js.get("prompt", init_prompt)
            SETTINGS["negative_prompt"] = js.get("negative_prompt", init_negative_prompt)
            SETTINGS["emoji_opacity"] = js.get("emoji_opacity", init_emoji_opacity)
            SETTINGS["shape"] = js.get("shape", init_shape)
            SETTINGS["audio_random_volume"] = js.get("audio_random_volume", init_audio_random_volume)
            SETTINGS["audio_random_volume_min"] = js.get("audio_random_volume_min", init_audio_random_volume_min)
            SETTINGS["audio_random_volume_max"] = js.get("audio_random_volume_max", init_audio_random_volume_max)
            SETTINGS["audio_music"] = js.get("audio_music", init_audio_music)
            SETTINGS["audio_music_path"] = js.get("audio_music_path", init_audio_music_path)
            SETTINGS["music_volume_min"] = js.get("music_volume_min", init_music_volume_min)
            SETTINGS["music_volume_max"] = js.get("music_volume_max", init_music_volume_max)
            SETTINGS["audio_noise"] = js.get("audio_noise", init_audio_noise)
            SETTINGS["audio_noise_volume_min"] = js.get("audio_noise_volume_min", init_audio_noise_volume_min)
            SETTINGS["audio_noise_volume_max"] = js.get("audio_noise_volume_max", init_audio_noise_volume_max)
            SETTINGS["music_clip"] = js.get("music_clip", init_music_clip)
            SETTINGS["new_filter_system"] = js.get("new_filter_system", init_new_filter_system)
            SETTINGS["video_filters"] = js.get("video_filters", init_video_filters)
            SETTINGS["use_ffmpeg"] = js.get("use_ffmpeg", init_use_ffmpeg)
            SETTINGS["smooth_appear"] = js.get("smooth_appear", init_smooth_appear)
            SETTINGS["smooth_appear_st"] = js.get("smooth_appear_st", init_smooth_appear_st)
            SETTINGS["smooth_appear_dur"] = js.get("smooth_appear_dur", init_smooth_appear_dur)
            SETTINGS["quality"] = js.get("quality", init_quality)
            SETTINGS["final_image_size"] = js.get("final_image_size", init_final_image_size)
            SETTINGS["is_9_16"] = js.get("is_9_16", init_is_9_16)
            SETTINGS["remove_used_bg"] = js.get("remove_used_bg", init_remove_used_bg)
            SETTINGS["background_blur"] = js.get("background_blur", init_background_blur)
            SETTINGS["background_blur_value"] = js.get("background_blur_value", init_background_blur_value)
            SETTINGS["image_blur"] = js.get("image_blur", init_image_blur)
            SETTINGS["image_blur_value"] = js.get("image_blur_value", init_image_blur_value)
            SETTINGS["grid_mask"] = js.get("grid_mask", init_grid_mask)
            SETTINGS["grid_mask_folder"] = js.get("grid_mask_folder", init_grid_mask_folder)
            SETTINGS["grid_mask_speed_min"] = js.get("grid_mask_speed_min", init_grid_mask_speed_min)
            SETTINGS["grid_mask_speed_max"] = js.get("grid_mask_speed_max", init_grid_mask_speed_max)
            SETTINGS["grid_mask_scale_min"] = js.get("grid_mask_scale_min", init_grid_mask_scale_min)
            SETTINGS["grid_mask_scale_max"] = js.get("grid_mask_scale_max", init_grid_mask_scale_max)
            SETTINGS["enable_pixel"] = js.get("enable_pixel", init_enable_pixel)
            SETTINGS["pixel_size"] = js.get("pixel_size", init_pixel_size)
            SETTINGS["pixel_opacity_min"] = js.get("pixel_opacity_min", init_pixel_opacity_min)
            SETTINGS["pixel_opacity_max"] = js.get("pixel_opacity_max", init_pixel_opacity_max)
            SETTINGS["draw_text"] = js.get("draw_text", init_draw_text)
            SETTINGS["draw_text_text"] = js.get("draw_text_text", init_draw_text_text)
            SETTINGS["draw_text_alpha_min"] = js.get("draw_text_alpha_min", init_draw_text_alpha_min)
            SETTINGS["draw_text_alpha_max"] = js.get("draw_text_alpha_max", init_draw_text_alpha_max)
            SETTINGS["draw_text_font"] = js.get("draw_text_font", init_draw_text_font)
            SETTINGS["draw_text_size_min"] = js.get("draw_text_size_min", init_draw_text_size_min)
            SETTINGS["draw_text_size_max"] = js.get("draw_text_size_max", init_draw_text_size_max)
            SETTINGS["draw_text_pos_x_min"] = js.get("draw_text_pos_x_min", init_draw_text_pos_x_min)
            SETTINGS["draw_text_pos_x_max"] = js.get("draw_text_pos_x_max", init_draw_text_pos_x_max)
            SETTINGS["draw_text_pos_y_min"] = js.get("draw_text_pos_y_min", init_draw_text_pos_y_min)
            SETTINGS["draw_text_pos_y_max"] = js.get("draw_text_pos_y_max", init_draw_text_pos_y_max)
            SETTINGS["draw_text_move_x"] = js.get("draw_text_move_x", init_draw_text_move_x)
            SETTINGS["draw_text_move_y"] = js.get("draw_text_move_y", init_draw_text_move_y)
            SETTINGS["draw_text_dynamic_size"] = js.get("draw_text_dynamic_size", init_draw_text_dynamic_size)
            SETTINGS["draw_text_color"] = js.get("draw_text_color", init_draw_text_color)
            SETTINGS["chromokey"] = js.get("chromokey", init_chromokey)
            SETTINGS["chromokey_color"] = js.get("chromokey_color", init_chromokey_color)
            SETTINGS["chromokey_similarity"] = js.get("chromokey_similarity", init_chromokey_similarity)
            SETTINGS["chromokey_blend"] = js.get("chromokey_blend", init_chromokey_blend)


def save():
    global SELECTED_NAME, SETTINGS, chromokey, chromokey_color, chromokey_similarity, chromokey_blend, enable_pixel, pixel_size, draw_text_size_min, draw_text_size_max, draw_text_color, draw_text_dynamic_size, draw_text_move_x, draw_text_move_y, draw_text_pos_x_min, draw_text_pos_x_max, draw_text_pos_y_min, draw_text_pos_y_max, music_clip, pixel_opacity_min, draw_text_font, draw_text, draw_text_text, draw_text_alpha_min, draw_text_alpha_max, pixel_opacity_max, grid_mask, grid_mask_folder, grid_mask_speed_min, grid_mask_speed_max, grid_mask_scale_min, grid_mask_scale_max, is_9_16, background_blur, background_blur_value, image_blur, image_blur_value, remove_used_bg, quality, final_image_size, photoPath, removeUsedFile, noise_intensity, noise_all, line_thickness, line_width, rotate_angle_min, rotate_angle_max, emoji, emoji_count, emoji_scale_factor, random_size, noise_enabled, draw_lines, color_correction, mirror_x, mirror_y, apply_background, image_opacity, background_scale, bg_images_folder, background_size_left, background_size_right, background_size_top, background_size_bottom, video_position, generate_background, random_position, zoom, threads, codec, particle, particle_size, particle_count, rounded_border, border_radius, dynamic_noise, border, border_size, oscillations_x, move_x, speed_x, oscillations_y, move_y, speed_y, random_metadata, random_audio, video_quality, snow, snow_count, snow_size_min, snow_size_max, snow_dir, set_brightness, brightness_min, brightness_max, fadein, fadein_duration, fadeout, fadeout_duration, random_speed, random_speed_segments, random_speed_min, random_speed_max, watermark, watermark_position, watermark_text, watermark_font, watermark_opacity, watermark_size, ai_generation, ai_generation_mirror, prompt, negative_prompt, emoji_opacity, shape, audio_random_volume, audio_random_volume_min, audio_random_volume_max, audio_music, audio_music_path, music_volume_min, music_volume_max, audio_noise, audio_noise_volume_min, audio_noise_volume_max, new_filter_system, video_filters, use_ffmpeg, smooth_appear, smooth_appear_st, smooth_appear_dur
    
    tmpPath = Path("C:/BelfortUniq/configs")
    if platform.system() in ["Darwin", "Linux"]: tmpPath = Path.home() / "BelfortUniq" / "configs"

    if not os.path.exists(tmpPath):
        os.makedirs(tmpPath)
    
    with open(tmpPath / (SELECTED_NAME + ".json"), "w") as f:
        f.write(json.dumps(SETTINGS))