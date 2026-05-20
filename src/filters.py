"""
Y2K Digicam - Filters Module
Phase 3: With intensity support
"""

import cv2
import numpy as np
from datetime import datetime


def add_noise(frame, intensity=25):
    noise = np.random.randint(0, max(1, intensity), frame.shape, dtype=np.uint8)
    return cv2.add(frame, noise)


def add_timestamp(frame, color=(0, 165, 255)):
    now = datetime.now().strftime("%m/%d/%Y  %H:%M:%S")
    cv2.putText(
        frame, now,
        (10, frame.shape[0] - 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5, color, 1, cv2.LINE_AA
    )
    return frame


def pixelate(frame, scale=2):
    h, w = frame.shape[:2]
    small = cv2.resize(frame, (max(1, w // scale), max(1, h // scale)))
    return cv2.resize(small, (w, h), interpolation=cv2.INTER_NEAREST)


def blend_with_original(original, filtered, intensity):
    """Original ar filtered mix kore intensity onujayi"""
    intensity = max(0.0, min(1.0, intensity))
    return cv2.addWeighted(filtered, intensity, original, 1 - intensity, 0)


# ============ FILTER 1: Y2K ============
def filter_y2k(frame, intensity=1.0):
    original = frame.copy()
    
    f = pixelate(frame, 2)
    f = f.astype(np.float32)
    f[:, :, 0] += 20
    f[:, :, 1] -= 10
    f[:, :, 2] -= 10
    f = np.clip(f, 0, 255).astype(np.uint8)
    f = cv2.convertScaleAbs(f, alpha=1.2, beta=20)
    f = add_noise(f, 25)
    
    result = blend_with_original(original, f, intensity)
    result = add_timestamp(result)
    return result


# ============ FILTER 2: VINTAGE SEPIA ============
def filter_vintage(frame, intensity=1.0):
    original = frame.copy()
    
    kernel = np.array([
        [0.272, 0.534, 0.131],
        [0.349, 0.686, 0.168],
        [0.393, 0.769, 0.189]
    ])
    sepia = cv2.transform(frame, kernel)
    sepia = np.clip(sepia, 0, 255).astype(np.uint8)
    sepia = add_noise(sepia, 30)
    
    result = blend_with_original(original, sepia, intensity)
    result = add_timestamp(result, color=(50, 100, 150))
    return result


# ============ FILTER 3: POLAROID ============
def filter_polaroid(frame, intensity=1.0):
    original = frame.copy()
    
    f = frame.astype(np.float32)
    f[:, :, 2] += 15
    f[:, :, 1] += 5
    f[:, :, 0] -= 10
    f = np.clip(f, 0, 255).astype(np.uint8)
    f = cv2.GaussianBlur(f, (3, 3), 0)
    
    result = blend_with_original(original, f, intensity)
    
    h, w = result.shape[:2]
    border = 25
    bottom_border = 60
    bordered = cv2.copyMakeBorder(
        result, border, bottom_border, border, border,
        cv2.BORDER_CONSTANT, value=[245, 245, 240]
    )
    
    cv2.putText(
        bordered, "POLAROID",
        (border + 10, h + border + 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7, (80, 80, 80), 2
    )
    
    return cv2.resize(bordered, (w, h))


# ============ FILTER 4: VAPORWAVE ============
def filter_vaporwave(frame, intensity=1.0):
    original = frame.copy()
    
    f = frame.astype(np.float32)
    f[:, :, 0] += 40
    f[:, :, 2] += 30
    f[:, :, 1] -= 20
    f = np.clip(f, 0, 255).astype(np.uint8)
    
    b, g, r = cv2.split(f)
    M = np.float32([[1, 0, 3], [0, 1, 0]])
    r = cv2.warpAffine(r, M, (f.shape[1], f.shape[0]))
    f = cv2.merge([b, g, r])
    
    result = blend_with_original(original, f, intensity)
    result = add_timestamp(result, color=(255, 100, 255))
    return result


# ============ FILTER 5: NIGHT VISION ============
def filter_nightvision(frame, intensity=1.0):
    original = frame.copy()
    
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    green = np.zeros_like(frame)
    green[:, :, 1] = gray
    green = cv2.convertScaleAbs(green, alpha=1.5, beta=20)
    green = add_noise(green, 40)
    
    for y in range(0, green.shape[0], 3):
        green[y, :] = green[y, :] * 0.7
    
    result = blend_with_original(original, green, intensity)
    result = add_timestamp(result, color=(0, 255, 0))
    
    return result


# ============ FILTER REGISTRY ============
FILTERS = {
    '1': ('Y2K', filter_y2k),
    '2': ('VINTAGE', filter_vintage),
    '3': ('POLAROID', filter_polaroid),
    '4': ('VAPORWAVE', filter_vaporwave),
    '5': ('NIGHT VISION', filter_nightvision),
}