"""
Y2K Digicam - Utility Functions
Phase 3: GIF recording + Date folders + Stats
"""

import cv2
import numpy as np
import os
import winsound
from datetime import datetime
from PIL import Image


CAPTURES_DIR = "captures"


def get_today_folder():
    """Aaj er date er folder return kore (auto create kore)"""
    today = datetime.now().strftime("%Y-%m-%d")
    folder = os.path.join(CAPTURES_DIR, today)
    if not os.path.exists(folder):
        os.makedirs(folder)
    return folder


def get_gifs_folder():
    """GIF rakhar folder"""
    folder = os.path.join(CAPTURES_DIR, "gifs")
    if not os.path.exists(folder):
        os.makedirs(folder)
    return folder


def play_shutter_sound():
    """Camera shutter click sound"""
    try:
        winsound.Beep(1000, 50)
        winsound.Beep(800, 30)
    except:
        pass


def play_beep():
    """Timer countdown beep"""
    try:
        winsound.Beep(600, 100)
    except:
        pass


def play_gif_start():
    """GIF recording start sound"""
    try:
        winsound.Beep(1200, 100)
        winsound.Beep(1500, 100)
    except:
        pass


def play_gif_end():
    """GIF recording end sound"""
    try:
        winsound.Beep(1500, 100)
        winsound.Beep(1200, 100)
        winsound.Beep(900, 150)
    except:
        pass


def draw_countdown(frame, number):
    """Big countdown number"""
    h, w = frame.shape[:2]
    
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (w, h), (0, 0, 0), -1)
    frame = cv2.addWeighted(overlay, 0.5, frame, 0.5, 0)
    
    text = str(number)
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 8
    thickness = 15
    
    (text_w, text_h), _ = cv2.getTextSize(text, font, font_scale, thickness)
    x = (w - text_w) // 2
    y = (h + text_h) // 2
    
    cv2.putText(frame, text, (x, y), font, font_scale, (0, 0, 0), thickness + 5)
    cv2.putText(frame, text, (x, y), font, font_scale, (0, 255, 255), thickness)
    
    return frame


def get_all_photos():
    """Shob date er sob photo list kore"""
    if not os.path.exists(CAPTURES_DIR):
        return []
    
    all_photos = []
    for root, dirs, files in os.walk(CAPTURES_DIR):
        if "gifs" in root:
            continue
        for f in files:
            if f.endswith('.jpg'):
                all_photos.append(os.path.join(root, f))
    
    all_photos.sort(reverse=True)
    return all_photos


def get_today_photos_count():
    """Today koto ta photo tola hoise"""
    today_folder = get_today_folder()
    if not os.path.exists(today_folder):
        return 0
    return len([f for f in os.listdir(today_folder) if f.endswith('.jpg')])


def get_total_photos_count():
    """Total koto ta photo ache"""
    return len(get_all_photos())


def show_gallery():
    """Gallery viewer"""
    photos = get_all_photos()
    
    if not photos:
        print("📷 No photos yet! Take some first.")
        return
    
    print(f"\n🖼️  GALLERY - {len(photos)} photos")
    print("  [→/D] Next  [←/A] Previous  [Q] Back")
    
    idx = 0
    while True:
        img = cv2.imread(photos[idx])
        if img is None:
            idx = (idx + 1) % len(photos)
            continue
        
        img = cv2.resize(img, (640, 480))
        
        h, w = img.shape[:2]
        cv2.rectangle(img, (0, 0), (w, 40), (0, 0, 0), -1)
        cv2.putText(
            img, f"GALLERY  [{idx + 1}/{len(photos)}]",
            (10, 27),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7, (255, 255, 0), 2
        )
        
        filename = os.path.basename(photos[idx])
        cv2.putText(
            img, filename,
            (10, h - 15),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.4, (255, 255, 255), 1
        )
        
        cv2.imshow("Y2K DIGICAM", img)
        
        key = cv2.waitKey(0) & 0xFF
        
        if key == ord('q'):
            break
        elif key == 83 or key == ord('d'):
            idx = (idx + 1) % len(photos)
        elif key == 81 or key == ord('a'):
            idx = (idx - 1) % len(photos)
    
    print("📷 Back to camera\n")


def draw_recording_dot(frame, blink_state):
    """Recording red dot"""
    if blink_state:
        cv2.circle(frame, (frame.shape[1] - 30, 55), 6, (0, 0, 255), -1)
        cv2.putText(
            frame, "REC",
            (frame.shape[1] - 75, 60),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5, (0, 0, 255), 2
        )
    return frame


def draw_gif_recording(frame, elapsed, total):
    """GIF recording indicator"""
    h, w = frame.shape[:2]
    
    # Red border (recording)
    cv2.rectangle(frame, (0, 0), (w - 1, h - 1), (0, 0, 255), 4)
    
    # GIF indicator
    cv2.rectangle(frame, (w // 2 - 80, h - 60), (w // 2 + 80, h - 30), (0, 0, 0), -1)
    cv2.putText(
        frame, f"GIF REC {elapsed:.1f}s",
        (w // 2 - 70, h - 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6, (0, 0, 255), 2
    )
    
    # Progress bar
    progress = int((elapsed / total) * (w - 100))
    cv2.rectangle(frame, (50, h - 20), (w - 50, h - 10), (50, 50, 50), -1)
    cv2.rectangle(frame, (50, h - 20), (50 + progress, h - 10), (0, 0, 255), -1)
    
    return frame


def draw_frame_border(frame):
    """Viewfinder corners"""
    h, w = frame.shape[:2]
    color = (255, 255, 0)
    thickness = 2
    length = 25
    margin = 50
    
    cv2.line(frame, (margin, margin), (margin + length, margin), color, thickness)
    cv2.line(frame, (margin, margin), (margin, margin + length), color, thickness)
    cv2.line(frame, (w - margin, margin), (w - margin - length, margin), color, thickness)
    cv2.line(frame, (w - margin, margin), (w - margin, margin + length), color, thickness)
    cv2.line(frame, (margin, h - margin), (margin + length, h - margin), color, thickness)
    cv2.line(frame, (margin, h - margin), (margin, h - margin - length), color, thickness)
    cv2.line(frame, (w - margin, h - margin), (w - margin - length, h - margin), color, thickness)
    cv2.line(frame, (w - margin, h - margin), (w - margin, h - margin - length), color, thickness)
    
    return frame


def save_gif(frames, duration=100):
    """Frames theke GIF banay"""
    if not frames:
        return None
    
    gifs_folder = get_gifs_folder()
    filename = f"{gifs_folder}/gif_{datetime.now().strftime('%Y%m%d_%H%M%S')}.gif"
    
    # Convert BGR (OpenCV) to RGB (PIL)
    pil_frames = []
    for frame in frames:
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pil_frames.append(Image.fromarray(rgb))
    
    pil_frames[0].save(
        filename,
        save_all=True,
        append_images=pil_frames[1:],
        duration=duration,
        loop=0,
        optimize=True
    )
    
    print(f"🎞️  GIF saved: {filename}")
    return filename


def draw_stats(frame, today_count, total_count, intensity):
    """Bottom stats bar"""
    h, w = frame.shape[:2]
    
    # Stats bar background
    cv2.rectangle(frame, (0, h - 30), (w, h), (0, 0, 0), -1)
    
    cv2.putText(
        frame, f"TODAY: {today_count}",
        (10, h - 10),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.45, (0, 255, 255), 1
    )
    
    cv2.putText(
        frame, f"TOTAL: {total_count}",
        (130, h - 10),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.45, (0, 255, 255), 1
    )
    
    cv2.putText(
        frame, f"FX: {int(intensity * 100)}%",
        (w - 100, h - 10),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.45, (255, 100, 255), 1
    )
    
    return frame


# ============ PHASE 4 ADDITIONS ============

def show_splash_screen():
    """Cool startup splash screen"""
    splash = np.zeros((480, 640, 3), dtype=np.uint8)
    
    # Gradient background
    for y in range(480):
        color_val = int(50 + (y / 480) * 100)
        splash[y, :] = [color_val // 2, 20, color_val]
    
    # Title
    cv2.putText(
        splash, "Y2K",
        (180, 200),
        cv2.FONT_HERSHEY_DUPLEX,
        4, (255, 255, 255), 8
    )
    cv2.putText(
        splash, "Y2K",
        (180, 200),
        cv2.FONT_HERSHEY_DUPLEX,
        4, (255, 100, 255), 4
    )
    
    cv2.putText(
        splash, "DIGICAM",
        (160, 280),
        cv2.FONT_HERSHEY_DUPLEX,
        2, (0, 255, 255), 3
    )
    
    cv2.putText(
        splash, "v4.0",
        (290, 320),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7, (255, 255, 0), 2
    )
    
    cv2.putText(
        splash, "Press any key to start...",
        (180, 420),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6, (200, 200, 200), 1
    )
    
    cv2.putText(
        splash, "by Samia",
        (270, 460),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5, (150, 150, 150), 1
    )
    
    cv2.imshow("Y2K DIGICAM", splash)
    cv2.waitKey(2000)  # Auto continue after 2 sec
    

def show_photo_preview(frame, duration_ms=800):
    """Photo tolar por preview dekhay"""
    h, w = frame.shape[:2]
    
    # White flash border
    preview = frame.copy()
    cv2.rectangle(preview, (0, 0), (w - 1, h - 1), (255, 255, 255), 8)
    
    # "SAVED!" text
    cv2.rectangle(preview, (w // 2 - 100, h // 2 - 30), (w // 2 + 100, h // 2 + 20), (0, 0, 0), -1)
    cv2.putText(
        preview, "SAVED!",
        (w // 2 - 70, h // 2 + 10),
        cv2.FONT_HERSHEY_DUPLEX,
        1, (0, 255, 0), 2
    )
    
    cv2.imshow("Y2K DIGICAM", preview)
    cv2.waitKey(duration_ms)


def draw_help_overlay(frame):
    """Help overlay - controls dekhabe"""
    h, w = frame.shape[:2]
    
    # Dark overlay
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (w, h), (0, 0, 0), -1)
    frame = cv2.addWeighted(overlay, 0.85, frame, 0.15, 0)
    
    # Title
    cv2.putText(
        frame, "CONTROLS",
        (w // 2 - 90, 60),
        cv2.FONT_HERSHEY_DUPLEX,
        1.2, (0, 255, 255), 2
    )
    
    # Line under title
    cv2.line(frame, (w // 2 - 100, 75), (w // 2 + 100, 75), (0, 255, 255), 2)
    
    controls = [
        ("SPACE", "Take Photo"),
        ("T", "Self-Timer (3 sec)"),
        ("R", "Record GIF (3 sec)"),
        ("G", "Open Gallery"),
        ("1-5", "Change Filter"),
        ("+/-", "Filter Intensity"),
        ("H", "Toggle This Help"),
        ("Q", "Quit"),
    ]
    
    y_start = 130
    for i, (key, action) in enumerate(controls):
        y = y_start + i * 35
        
        # Key (yellow)
        cv2.putText(
            frame, f"[{key}]",
            (150, y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7, (0, 255, 255), 2
        )
        
        # Action (white)
        cv2.putText(
            frame, action,
            (270, y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6, (255, 255, 255), 1
        )
    
    # Footer
    cv2.putText(
        frame, "Press H to close",
        (w // 2 - 80, h - 20),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5, (200, 200, 200), 1
    )
    
    return frame