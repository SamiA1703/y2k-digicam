"""
Y2K Digicam - Main Application
Phase 4: Splash + Settings + Preview + Help (FINAL)
Author: Samia
"""

import cv2
import numpy as np
import os
import time
from datetime import datetime
from filters import FILTERS
from settings import load_settings, save_settings
from utils import (
    play_shutter_sound,
    play_beep,
    play_gif_start,
    play_gif_end,
    draw_countdown,
    show_gallery,
    draw_recording_dot,
    draw_frame_border,
    draw_gif_recording,
    draw_stats,
    save_gif,
    get_today_folder,
    get_today_photos_count,
    get_total_photos_count,
    show_splash_screen,
    show_photo_preview,
    draw_help_overlay,
)


# ============ SETUP ============
CAPTURES_DIR = "captures"
if not os.path.exists(CAPTURES_DIR):
    os.makedirs(CAPTURES_DIR)

# Load settings
settings = load_settings()
settings["total_sessions"] += 1
save_settings(settings)

# Camera setup
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("❌ Camera open hocche na! Camera connect ache?")
    exit()

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

# State (restore from settings)
current_filter = settings.get("last_filter", "1")
intensity = settings.get("last_intensity", 1.0)
photo_count = 0
flash_frames = 0
frame_counter = 0
show_help = False

# GIF recording
gif_recording = False
gif_frames = []
gif_start_time = 0
GIF_DURATION = 3.0


def draw_ui(frame, filter_name, count):
    h, w = frame.shape[:2]
    
    cv2.rectangle(frame, (0, 0), (w, 35), (0, 0, 0), -1)
    cv2.putText(
        frame, f"MODE: {filter_name}",
        (10, 23),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6, (0, 255, 255), 2
    )
    cv2.putText(
        frame, f"[{count:03d}]",
        (w - 80, 23),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6, (0, 255, 255), 2
    )
    cv2.rectangle(frame, (w - 130, 10), (w - 95, 25), (0, 255, 0), 2)
    cv2.rectangle(frame, (w - 128, 12), (w - 100, 23), (0, 255, 0), -1)
    
    # Help hint
    cv2.putText(
        frame, "[H] Help",
        (10, 55),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.4, (150, 150, 150), 1
    )
    
    return frame


def flash_effect(frame):
    return np.ones_like(frame) * 255


def capture_photo(frame, count):
    today_folder = get_today_folder()
    filename = f"{today_folder}/y2k_{datetime.now().strftime('%H%M%S')}.jpg"
    cv2.imwrite(filename, frame)
    print(f"📸 Saved: {filename}")
    play_shutter_sound()
    return count + 1, frame


def self_timer_capture(cap, filter_func, count, intensity):
    print("⏱️  Self-timer started!")
    
    for num in [3, 2, 1]:
        start_time = time.time()
        play_beep()
        
        while time.time() - start_time < 1:
            ret, frame = cap.read()
            if not ret:
                continue
            
            filtered = filter_func(frame, intensity)
            filtered = cv2.resize(filtered, (640, 480))
            filtered = draw_countdown(filtered, num)
            
            cv2.imshow("Y2K DIGICAM", filtered)
            cv2.waitKey(1)
    
    ret, frame = cap.read()
    if ret:
        filtered = filter_func(frame, intensity)
        filtered = cv2.resize(filtered, (640, 480))
        new_count, captured = capture_photo(filtered, count)
        return new_count, True, captured
    
    return count, False, None


def print_welcome():
    print("\n" + "=" * 55)
    print("  📸  Y2K DIGICAM v4.0  📸")
    print("=" * 55)
    print(f"  Welcome back! Session #{settings['total_sessions']}")
    print(f"  📊 Today: {get_today_photos_count()} photos")
    print(f"  📊 All-time: {get_total_photos_count()} photos")
    print(f"  🎨 Last filter: {FILTERS[current_filter][0]}")
    print(f"  🎚️  Intensity: {int(intensity * 100)}%")
    print("=" * 55)
    print("  Press H in camera for controls")
    print("=" * 55 + "\n")


# ============ START ============
print_welcome()

# Splash screen
show_splash_screen()

# Show help on first run
if settings["total_sessions"] == 1:
    show_help = True
    print("👋 First time? Press H to see controls!")


# ============ MAIN LOOP ============
try:
    while True:
        ret, frame = cap.read()
        if not ret:
            print("❌ Camera error!")
            break
        
        # Apply filter
        filter_name, filter_func = FILTERS[current_filter]
        try:
            filtered = filter_func(frame, intensity)
            filtered = cv2.resize(filtered, (640, 480))
        except Exception as e:
            print(f"⚠️  Filter error: {e}")
            filtered = frame
        
        # GIF recording mode
        if gif_recording:
            elapsed = time.time() - gif_start_time
            
            if frame_counter % 3 == 0:
                gif_frames.append(filtered.copy())
            
            filtered = draw_gif_recording(filtered, elapsed, GIF_DURATION)
            
            if elapsed >= GIF_DURATION:
                gif_recording = False
                play_gif_end()
                print(f"🎞️  Recording done! {len(gif_frames)} frames")
                save_gif(gif_frames, duration=100)
                gif_frames = []
        else:
            # Normal mode UI
            if flash_frames > 0:
                filtered = flash_effect(filtered)
                flash_frames -= 1
            
            filtered = draw_frame_border(filtered)
            filtered = draw_ui(filtered, filter_name, photo_count)
            
            blink = (frame_counter // 15) % 2 == 0
            filtered = draw_recording_dot(filtered, blink)
            
            filtered = draw_stats(
                filtered,
                get_today_photos_count(),
                get_total_photos_count(),
                intensity
            )
            
            # Help overlay (on top of everything)
            if show_help:
                filtered = draw_help_overlay(filtered)
        
        frame_counter += 1
        
        cv2.imshow("Y2K DIGICAM", filtered)
        
        key = cv2.waitKey(1) & 0xFF
        
        # ============ KEY HANDLING ============
        if key == ord('q'):
            break
        
        elif key == ord('h'):
            show_help = not show_help
        
        elif key == ord(' ') and not gif_recording:
            photo_count, captured = capture_photo(filtered, photo_count)
            flash_frames = 3
            # Show preview
            show_photo_preview(captured, 600)
        
        elif key == ord('t') and not gif_recording:
            photo_count, success, captured = self_timer_capture(
                cap, filter_func, photo_count, intensity
            )
            if success:
                flash_frames = 3
                show_photo_preview(captured, 600)
        
        elif key == ord('g') and not gif_recording:
            show_gallery()
        
        elif key == ord('r') and not gif_recording:
            gif_recording = True
            gif_frames = []
            gif_start_time = time.time()
            play_gif_start()
            print("🎞️  GIF Recording started (3 sec)...")
        
        elif key == ord('+') or key == ord('='):
            intensity = min(1.0, intensity + 0.1)
            print(f"🎚️  Intensity: {int(intensity * 100)}%")
        
        elif key == ord('-') or key == ord('_'):
            intensity = max(0.0, intensity - 0.1)
            print(f"🎚️  Intensity: {int(intensity * 100)}%")
        
        elif chr(key) in FILTERS:
            current_filter = chr(key)
            print(f"🎨 Filter: {FILTERS[current_filter][0]}")

except KeyboardInterrupt:
    print("\n⚠️  Interrupted by user")

except Exception as e:
    print(f"\n❌ Unexpected error: {e}")

finally:
    # Save settings before exit
    settings["last_filter"] = current_filter
    settings["last_intensity"] = intensity
    save_settings(settings)
    
    cap.release()
    cv2.destroyAllWindows()
    
    print(f"\n✅ Session ended!")
    print(f"📊 This session: {photo_count} photos")
    print(f"📊 Today total: {get_today_photos_count()} photos")
    print(f"📊 All-time: {get_total_photos_count()} photos")
    print(f"💾 Settings saved")
    print(f"📁 Folder: {CAPTURES_DIR}/")
    print(f"\n👋 See you next time!\n")