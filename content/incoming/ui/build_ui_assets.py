#!/usr/bin/env python3
"""
Builds content/incoming/ui/ui_assets.js combining:
- Official CC0 Kenney SVG vector paths (from Kenney Game Assets All-in-1):
  * Mobile Controls/Vector/Icons: icon_sound, icon_sound_disabled, icon_music,
    icon_music_disabled, icon_size_larger, icon_jump, icon_hand, icon_steering_wheel
  * Mobile Controls/Vector/Style C: joystick_circle_pad_b, joystick_circle_nub_a
  * Input Prompts/Keyboard & Mouse/Vector: keyboard_w/a/s/d, keyboard_space,
    keyboard_e, mouse_move
- InfoQuest HD stylized colorful HUD icons (coin, heart, timer, key, star) & 6 medals.

Run:
  python content/incoming/ui/build_ui_assets.py
"""

import json
import os
import re
import xml.etree.ElementTree as ET

KENNEY_ROOT = os.environ.get(
    "KENNEY_ROOT",
    r"E:\3D\3D\Kenney Game Assets All-in-1\Kenney Game Assets All-in-1",
)
OUT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_JS = os.path.join(OUT_DIR, "ui_assets.js")


def extract_paths(rel_path):
    """Extract all <path d="..."> from an official Kenney SVG file."""
    full = os.path.join(KENNEY_ROOT, rel_path)
    root = ET.parse(full).getroot()
    w = int(float(root.attrib.get("width", "48")))
    h = int(float(root.attrib.get("height", "48")))
    paths = [el.attrib["d"] for el in root.iter() if el.tag.endswith("path") and "d" in el.attrib]
    return w, h, paths


def wrap_kenney_icon(rel_path, fill="#FFFFFF", pad=4, stroke=None, stroke_w=0):
    w, h, paths = extract_paths(rel_path)
    vb = f"{-pad} {-pad} {w + pad * 2} {h + pad * 2}"
    st = f' stroke="{stroke}" stroke-width="{stroke_w}" stroke-linejoin="round" paint-order="stroke"' if stroke else ""
    body = "".join(f'<path d="{d}" fill="{fill}"{st}/>' for d in paths)
    return f'<svg viewBox="{vb}" xmlns="http://www.w3.org/2000/svg">{body}</svg>'


def build_wasd_prompt():
    """Compose official Kenney keyboard_w/a/s/d vector paths into one crisp 2-row key cluster."""
    keys = [
        ("Icons/Input Prompts/Keyboard & Mouse/Vector/keyboard_w.svg", 60, 0),
        ("Icons/Input Prompts/Keyboard & Mouse/Vector/keyboard_a.svg", 0, 56),
        ("Icons/Input Prompts/Keyboard & Mouse/Vector/keyboard_s.svg", 60, 56),
        ("Icons/Input Prompts/Keyboard & Mouse/Vector/keyboard_d.svg", 120, 56),
    ]
    parts = []
    for rel, tx, ty in keys:
        _, _, paths = extract_paths(rel)
        # Subtle bottom keycap shadow + official crisp Kenney keycap silhouette
        p_html = "".join(
            f'<path d="{d}" fill="#F8FAFC" stroke="#1E293B" stroke-width="4.2" stroke-linejoin="round" paint-order="stroke"/>'
            for d in paths
        )
        parts.append(f'<g transform="translate({tx},{ty})">{p_html}</g>')
    return f'<svg viewBox="-6 -4 196 128" xmlns="http://www.w3.org/2000/svg">{"".join(parts)}</svg>'


def build_single_key_prompt(rel_path, fill="#F8FAFC"):
    w, h, paths = extract_paths(rel_path)
    body = "".join(
        f'<path d="{d}" fill="{fill}" stroke="#1E293B" stroke-width="4" stroke-linejoin="round" paint-order="stroke"/>'
        for d in paths
    )
    return f'<svg viewBox="-6 -4 {w + 12} {h + 8}" xmlns="http://www.w3.org/2000/svg">{body}</svg>'


def build_joy_base():
    """Official Kenney Mobile Controls Style C joystick_circle_pad_b over translucent HUD disc."""
    _, _, paths = extract_paths("UI assets/Mobile Controls/Vector/Style C/joystick_circle_pad_b.svg")
    k_paths = "".join(f'<path d="{d}" fill="#FFFFFF" fill-opacity="0.88"/>' for d in paths)
    return (
        '<svg viewBox="0 0 128 128" xmlns="http://www.w3.org/2000/svg">'
        '<circle cx="64" cy="64" r="61" fill="#10162A" fill-opacity="0.52"/>'
        f'{k_paths}</svg>'
    )


def build_joy_knob():
    """Official Kenney Mobile Controls Style C joystick_circle_nub_a with glossy sky-blue thumb."""
    _, _, paths = extract_paths("UI assets/Mobile Controls/Vector/Style C/joystick_circle_nub_a.svg")
    k_paths = "".join(f'<path d="{d}" fill="#FFFFFF" fill-opacity="0.95"/>' for d in paths)
    return (
        '<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">'
        '<circle cx="32" cy="32" r="28" fill="#4DABF7" stroke="#1E293B" stroke-width="3"/>'
        f'{k_paths}</svg>'
    )


def build_touch_joy_prompt():
    _, _, pad_p = extract_paths("UI assets/Mobile Controls/Vector/Style C/joystick_circle_pad_b.svg")
    _, _, nub_p = extract_paths("UI assets/Mobile Controls/Vector/Style C/joystick_circle_nub_a.svg")
    pad_h = "".join(f'<path d="{d}" fill="#1E293B"/>' for d in pad_p)
    nub_h = "".join(f'<path d="{d}" fill="#FFFFFF"/>' for d in nub_p)
    return (
        '<svg viewBox="-12 0 152 128" xmlns="http://www.w3.org/2000/svg">'
        '<circle cx="64" cy="64" r="58" fill="#E7F5FF"/>'
        f'{pad_h}'
        '<g transform="translate(40,26)"><circle cx="32" cy="32" r="27" fill="#4DABF7" stroke="#1E293B" stroke-width="4"/>'
        f'{nub_h}</g></svg>'
    )


def main():
    assets = {
        "hud": {
            "coin": '<svg viewBox="0 0 32 32" xmlns="http://www.w3.org/2000/svg"><circle cx="16" cy="16" r="13" fill="#FFBF1F" stroke="#1E293B" stroke-width="2.2"/><circle cx="16" cy="16" r="9" fill="#FFD866" stroke="#D49500" stroke-width="1.6"/><path d="M16 10l2 4 4.5.7-3.2 3.1.8 4.4L16 20l-4.1 2.2.8-4.4-3.2-3.1 4.5-.7z" fill="#D49500"/></svg>',
            "heart": '<svg viewBox="0 0 32 32" xmlns="http://www.w3.org/2000/svg"><path d="M16 27.5S4.5 20.4 4.5 11.8A6.3 6.3 0 0 1 16 8.3a6.3 6.3 0 0 1 11.5 3.5c0 8.6-11.5 15.7-11.5 15.7z" fill="#EE4949" stroke="#1E293B" stroke-width="2.2" stroke-linejoin="round"/><path d="M9.5 11.2a2.6 2.6 0 0 1 3.4-1.7" fill="none" stroke="#FFC9C9" stroke-width="2.2" stroke-linecap="round"/></svg>',
            "heart_off": '<svg viewBox="0 0 32 32" xmlns="http://www.w3.org/2000/svg"><path d="M16 27.5S4.5 20.4 4.5 11.8A6.3 6.3 0 0 1 16 8.3a6.3 6.3 0 0 1 11.5 3.5c0 8.6-11.5 15.7-11.5 15.7z" fill="#475569" fill-opacity="0.45" stroke="#94A3B8" stroke-width="2" stroke-linejoin="round"/></svg>',
            "timer": '<svg viewBox="0 0 32 32" xmlns="http://www.w3.org/2000/svg"><path d="M12 4h8M16 4v4" stroke="#CBD5E1" stroke-width="2.6" stroke-linecap="round"/><circle cx="16" cy="18" r="10.5" fill="#334155" stroke="#F8FAFC" stroke-width="2.2"/><path d="M16 12v6l4 2.5" fill="none" stroke="#FFD43B" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></svg>',
            "key": wrap_kenney_icon("UI assets/Mobile Controls/Vector/Icons/icon_key.svg", fill="#FFD43B", pad=4, stroke="#1E293B", stroke_w=3.2),
            "star": wrap_kenney_icon("UI assets/Mobile Controls/Vector/Icons/icon_star.svg", fill="#FFBF1F", pad=4, stroke="#1E293B", stroke_w=3.2),
            "star_off": wrap_kenney_icon("UI assets/Mobile Controls/Vector/Icons/icon_star.svg", fill="#64748B", pad=4, stroke="#94A3B8", stroke_w=2.4),
            # Official Kenney CC0 Mobile Controls / Game Icons audio, music & fullscreen vectors!
            "sound_on": wrap_kenney_icon("UI assets/Mobile Controls/Vector/Icons/icon_sound.svg", fill="#FFFFFF", pad=4, stroke="#1E293B", stroke_w=3.2),
            "sound_off": wrap_kenney_icon("UI assets/Mobile Controls/Vector/Icons/icon_sound_disabled.svg", fill="#FF8787", pad=4, stroke="#1E293B", stroke_w=3.2),
            "music": wrap_kenney_icon("UI assets/Mobile Controls/Vector/Icons/icon_music.svg", fill="#FFFFFF", pad=4, stroke="#1E293B", stroke_w=3.2),
            "music_off": wrap_kenney_icon("UI assets/Mobile Controls/Vector/Icons/icon_music_disabled.svg", fill="#FF8787", pad=4, stroke="#1E293B", stroke_w=3.2),
            "fullscreen": wrap_kenney_icon("UI assets/Mobile Controls/Vector/Icons/icon_size_larger.svg", fill="#FFFFFF", pad=4),
        },
        "touch": {
            "joy_base": build_joy_base(),
            "joy_knob": build_joy_knob(),
            "jump_icon": wrap_kenney_icon("UI assets/Mobile Controls/Vector/Icons/icon_jump.svg", fill="#FFFFFF", pad=6, stroke="#1E293B", stroke_w=2.6),
            "action_icon": wrap_kenney_icon("UI assets/Mobile Controls/Vector/Icons/icon_hand.svg", fill="#FFFFFF", pad=6, stroke="#1E293B", stroke_w=2.6),
            "steering_icon": wrap_kenney_icon("UI assets/Mobile Controls/Vector/Icons/icon_steering_wheel.svg", fill="#FFFFFF", pad=6, stroke="#1E293B", stroke_w=2.6),
        },
        "prompts": {
            "wasd": build_wasd_prompt(),
            "space": build_single_key_prompt("Icons/Input Prompts/Keyboard & Mouse/Vector/keyboard_space.svg", fill="#38D9A9"),
            "key_e": build_single_key_prompt("Icons/Input Prompts/Keyboard & Mouse/Vector/keyboard_e.svg", fill="#FF922B"),
            "mouse_drag": build_single_key_prompt("Icons/Input Prompts/Keyboard & Mouse/Vector/mouse_move.svg", fill="#74C0FC"),
            "touch_joy": build_touch_joy_prompt(),
            "touch_tap": wrap_kenney_icon("UI assets/Mobile Controls/Vector/Icons/icon_hand.svg", fill="#FFE066", pad=8, stroke="#1E293B", stroke_w=3.6),
        },
        "medals": {
            "bronze": '<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg"><path d="M20 6h10l6 22H26z" fill="#4DABF7" stroke="#1E293B" stroke-width="2.4" stroke-linejoin="round"/><path d="M44 6H34l-6 22h10z" fill="#2279C4" stroke="#1E293B" stroke-width="2.4" stroke-linejoin="round"/><circle cx="32" cy="40" r="18" fill="#CD7F32" stroke="#1E293B" stroke-width="2.6"/><circle cx="32" cy="40" r="13.5" fill="#E69A50" stroke="#9C571B" stroke-width="2"/><path d="M32 30l2.8 5.8 6.4.9-4.6 4.5 1.1 6.4-5.7-3-5.7 3 1.1-6.4-4.6-4.5 6.4-.9z" fill="#FFF3E0" stroke="#9C571B" stroke-width="1.6" stroke-linejoin="round"/></svg>',
            "silver": '<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg"><path d="M20 6h10l6 22H26z" fill="#9775FA" stroke="#1E293B" stroke-width="2.4" stroke-linejoin="round"/><path d="M44 6H34l-6 22h10z" fill="#6741D9" stroke="#1E293B" stroke-width="2.4" stroke-linejoin="round"/><circle cx="32" cy="40" r="18" fill="#CBD5E1" stroke="#1E293B" stroke-width="2.6"/><circle cx="32" cy="40" r="13.5" fill="#E2E8F0" stroke="#64748B" stroke-width="2"/><path d="M32 30l2.8 5.8 6.4.9-4.6 4.5 1.1 6.4-5.7-3-5.7 3 1.1-6.4-4.6-4.5 6.4-.9z" fill="#FFFFFF" stroke="#64748B" stroke-width="1.6" stroke-linejoin="round"/></svg>',
            "gold": '<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg"><path d="M20 6h10l6 22H26z" fill="#EE4949" stroke="#1E293B" stroke-width="2.4" stroke-linejoin="round"/><path d="M44 6H34l-6 22h10z" fill="#BE3131" stroke="#1E293B" stroke-width="2.4" stroke-linejoin="round"/><circle cx="32" cy="40" r="18" fill="#FFBF1F" stroke="#1E293B" stroke-width="2.6"/><circle cx="32" cy="40" r="13.5" fill="#FFE066" stroke="#D49500" stroke-width="2"/><path d="M32 30l2.8 5.8 6.4.9-4.6 4.5 1.1 6.4-5.7-3-5.7 3 1.1-6.4-4.6-4.5 6.4-.9z" fill="#FFFFFF" stroke="#D49500" stroke-width="1.6" stroke-linejoin="round"/></svg>',
            "trophy": '<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg"><path d="M18 14H9c0 10 4 16 11 17M46 14h9c0 10-4 16-11 17" fill="none" stroke="#1E293B" stroke-width="6.5" stroke-linecap="round"/><path d="M18 14H9c0 10 4 16 11 17M46 14h9c0 10-4 16-11 17" fill="none" stroke="#FFBF1F" stroke-width="3.2" stroke-linecap="round"/><path d="M18 10h28v16c0 9-6 15-14 15s-14-6-14-15z" fill="#FFBF1F" stroke="#1E293B" stroke-width="2.6" stroke-linejoin="round"/><path d="M22 14h6v14c0 3 1 5 2 7-5-1-8-5-8-11z" fill="#FFF3BF" opacity="0.7"/><rect x="28" y="41" width="8" height="9" fill="#D49500" stroke="#1E293B" stroke-width="2.4"/><rect x="19" y="50" width="26" height="8" rx="3" fill="#3F5EA8" stroke="#1E293B" stroke-width="2.6"/><path d="M32 18l2 4 4.5.7-3.3 3.1.8 4.4-4-2.1-4 2.1.8-4.4-3.3-3.1 4.5-.7z" fill="#FFFFFF" stroke="#D49500" stroke-width="1.4" stroke-linejoin="round"/></svg>',
            "perfect": '<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg"><path d="M32 6l6.5 4.8 8-.8 3.2 7.4 7.4 3.2-.8 8L61 35l-4.8 6.5.8 8-7.4 3.2-3.2 7.4-8-.8L32 64l-6.5-4.8-8 .8-3.2-7.4-7.4-3.2.8-8L3 35l4.8-6.5-.8-8 7.4-3.2 3.2-7.4 8 .8z" transform="scale(0.86) translate(5.2,3)" fill="#20C997" stroke="#1E293B" stroke-width="2.6" stroke-linejoin="round"/><circle cx="32" cy="33" r="16" fill="#E6FCF5" stroke="#128F6A" stroke-width="2.2"/><path d="M23.5 33.5l5.5 5.5 11.5-12" fill="none" stroke="#128F6A" stroke-width="4.4" stroke-linecap="round" stroke-linejoin="round"/></svg>',
            "rank_shield": '<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg"><path d="M32 6l22 8v18c0 14-9.5 22-22 26C19.5 54 10 46 10 32V14z" fill="#3F5EA8" stroke="#1E293B" stroke-width="2.6" stroke-linejoin="round"/><path d="M32 11l17 6v14c0 11-7 17.5-17 21-10-3.5-17-10-17-21V17z" fill="#4DABF7" stroke="#1E3A5F" stroke-width="2"/><path d="M22 36l10-9 10 9M22 27l10-9 10 9" fill="none" stroke="#FFE066" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
        },
    }

    header = (
        "/* ==========================================================================\n"
        "   ІнфоКвест HD · K-UI SVG Assets Bundle (ui_assets.js)\n"
        "   Офіційні CC0 SVG-вектори Kenney (Mobile Controls, Input Prompts, Game Icons)\n"
        "   + стилізовані медалі й HUD-іконки (офлайн, працює у file:// та Android APK).\n"
        "   ========================================================================== */\n"
    )
    js_src = header + "window.IQ_UI_ASSETS = " + json.dumps(assets, ensure_ascii=False, separators=(",", ":")) + ";\n"
    with open(OUT_JS, "w", encoding="utf-8") as fh:
        fh.write(js_src)
    print(f"Generated {OUT_JS} ({os.path.getsize(OUT_JS)/1024:.1f} KB) using official CC0 Kenney SVGs!")


if __name__ == "__main__":
    main()
