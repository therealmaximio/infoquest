#!/usr/bin/env python3
"""
K-ICONS — 24 stylized 48x48 SVG informatics topic icons for InfoQuest HD.
Style: Kenney Game Icons + InfoQuest HD toy-like palette, bold #1E293B outline,
2-tone cel highlight, ZERO text, crisp at 16px/24px/48px.

Outputs:
  - content/incoming/icons/<id>.svg  (24 individual SVGs)
  - content/incoming/icons/icons_bundle.js  (window.IQ_TOPIC_ICONS map)
  - content/incoming/icons/preview.html  (light + dark visual contact sheet)
"""

import json
import os

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

# Shared stroke & outline constants (Kenney Game Icons style)
S = 'stroke="#1E293B" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"'
S2 = 'stroke="#1E293B" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"'

ICONS = [
    (
        "cpu",
        "Процесор",
        f"""
  <!-- pins (2-layer outline + gold core so visible on light & dark themes) -->
  <path d="M16 4v5M24 4v5M32 4v5M16 39v5M24 39v5M32 39v5M4 16h5M4 24h5M4 32h5M39 16h5M39 24h5M39 32h5" stroke="#1E293B" stroke-width="4.4" stroke-linecap="round"/>
  <path d="M16 4v5M24 4v5M32 4v5M16 39v5M24 39v5M32 39v5M4 16h5M4 24h5M4 32h5M39 16h5M39 24h5M39 32h5" stroke="#F59F00" stroke-width="2" stroke-linecap="round"/>
  <!-- outer package -->
  <rect x="9" y="9" width="30" height="30" rx="5" fill="#4DABF7" {S}/>
  <path d="M11 14c0-2 1-3 3-3h20c2 0 3 1 3 3v3H11v-3z" fill="#A5D8FF" opacity="0.55"/>
  <!-- inner silicon die -->
  <rect x="16" y="16" width="16" height="16" rx="3" fill="#1E3A5F" {S2}/>
  <rect x="20" y="20" width="8" height="8" rx="1.5" fill="#FCC21A"/>
  <circle cx="22.5" cy="22.5" r="1.3" fill="#FFF9DB"/>
""",
    ),
    (
        "memory",
        "Пам'ять",
        f"""
  <!-- gold edge connector pins -->
  <path d="M9 33v6M14 33v6M19 33v6M29 33v6M34 33v6M39 33v6" stroke="#D99B00" stroke-width="3" stroke-linecap="round"/>
  <!-- green PCB -->
  <path d="M5 13a3 3 0 0 1 3-3h32a3 3 0 0 1 3 3v18a3 3 0 0 1-3 3H27a2 2 0 0 0-2-2h-2a2 2 0 0 0-2 2H8a3 3 0 0 1-3-3V13z" fill="#38A83D" {S}/>
  <path d="M8 12h32v4H8z" fill="#8CE99A" opacity="0.45"/>
  <!-- 3 DRAM chips -->
  <rect x="10" y="16" width="7" height="11" rx="1.5" fill="#334155" {S2}/>
  <rect x="20.5" y="16" width="7" height="11" rx="1.5" fill="#334155" {S2}/>
  <rect x="31" y="16" width="7" height="11" rx="1.5" fill="#334155" {S2}/>
  <path d="M12 19h3M22.5 19h3M33 19h3" stroke="#74C0FC" stroke-width="2" stroke-linecap="round"/>
""",
    ),
    (
        "file",
        "Файл",
        f"""
  <path d="M11 6h17l10 10v24a3 3 0 0 1-3 3H11a3 3 0 0 1-3-3V9a3 3 0 0 1 3-3z" fill="#F8FAFC" {S}/>
  <path d="M11 8h15v4H11z" fill="#E2E8F0"/>
  <path d="M28 6v8a2 2 0 0 0 2 2h8" fill="#CBD5E1" {S}/>
  <path d="M15 22h18M15 28h18M15 34h11" stroke="#4DABF7" stroke-width="3" stroke-linecap="round"/>
""",
    ),
    (
        "folder",
        "Папка",
        f"""
  <!-- back tab -->
  <path d="M5 13a3 3 0 0 1 3-3h10l4 5h18a3 3 0 0 1 3 3v20a3 3 0 0 1-3 3H8a3 3 0 0 1-3-3V13z" fill="#E89E0C" {S}/>
  <!-- front flap -->
  <path d="M5 20a3 3 0 0 1 3-3h32a3 3 0 0 1 3 3l-2 18a3 3 0 0 1-3 3H10a3 3 0 0 1-3-3L5 20z" fill="#FCC21A" {S}/>
  <path d="M8 20h32v3.5H8z" fill="#FFF3BF" opacity="0.7"/>
""",
    ),
    (
        "network",
        "Мережа",
        f"""
  <!-- links -->
  <path d="M24 13L12 34M24 13L36 34M12 34h24" stroke="#1E293B" stroke-width="3.2" stroke-linecap="round"/>
  <path d="M24 13L12 34M24 13L36 34M12 34h24" stroke="#74C0FC" stroke-width="1.4" stroke-linecap="round"/>
  <!-- 3 glossy nodes -->
  <circle cx="24" cy="11" r="6.5" fill="#4DABF7" {S}/>
  <circle cx="22.5" cy="9.5" r="2" fill="#E7F5FF"/>
  <circle cx="11" cy="35" r="6.5" fill="#20C997" {S}/>
  <circle cx="9.5" cy="33.5" r="2" fill="#E6FCF5"/>
  <circle cx="37" cy="35" r="6.5" fill="#9775FA" {S}/>
  <circle cx="35.5" cy="33.5" r="2" fill="#F3F0FF"/>
""",
    ),
    (
        "wifi",
        "Wi-Fi",
        f"""
  <!-- outer arc -->
  <path d="M6 19a25 25 0 0 1 36 0" fill="none" stroke="#1E293B" stroke-width="7.5" stroke-linecap="round"/>
  <path d="M6 19a25 25 0 0 1 36 0" fill="none" stroke="#4DABF7" stroke-width="3.4" stroke-linecap="round"/>
  <!-- mid arc -->
  <path d="M12.5 26a16 16 0 0 1 23 0" fill="none" stroke="#1E293B" stroke-width="7.5" stroke-linecap="round"/>
  <path d="M12.5 26a16 16 0 0 1 23 0" fill="none" stroke="#38D9A9" stroke-width="3.4" stroke-linecap="round"/>
  <!-- inner arc -->
  <path d="M18.5 32.5a8 8 0 0 1 11 0" fill="none" stroke="#1E293B" stroke-width="7" stroke-linecap="round"/>
  <path d="M18.5 32.5a8 8 0 0 1 11 0" fill="none" stroke="#FCC21A" stroke-width="3.2" stroke-linecap="round"/>
  <!-- center dot -->
  <circle cx="24" cy="39" r="4.2" fill="#FCC21A" {S2}/>
""",
    ),
    (
        "password",
        "Пароль",
        f"""
  <!-- shackle -->
  <path d="M15 21v-6a9 9 0 0 1 18 0v6" fill="none" stroke="#1E293B" stroke-width="7.2" stroke-linecap="round"/>
  <path d="M15 21v-6a9 9 0 0 1 18 0v6" fill="none" stroke="#CBD5E1" stroke-width="3.2" stroke-linecap="round"/>
  <!-- lock body -->
  <rect x="9" y="20" width="30" height="22" rx="5" fill="#FCC21A" {S}/>
  <path d="M11.5 23h25v4h-25z" fill="#FFF3BF" opacity="0.65"/>
  <!-- keyhole -->
  <circle cx="24" cy="29.5" r="3.5" fill="#1E293B"/>
  <path d="M22.4 31.5h3.2l1 6h-5.2z" fill="#1E293B"/>
""",
    ),
    (
        "virus",
        "Вірус",
        f"""
  <!-- spiky legs / probes -->
  <path d="M24 5v5M24 38v5M5 24h5M38 24h5M10 10l4 4M38 10l-4 4M10 38l4-4M38 38l-4-4" stroke="#1E293B" stroke-width="4.4" stroke-linecap="round"/>
  <path d="M24 5v5M24 38v5M5 24h5M38 24h5M10 10l4 4M38 10l-4 4M10 38l4-4M38 38l-4-4" stroke="#C084FC" stroke-width="2" stroke-linecap="round"/>
  <circle cx="24" cy="5" r="2.2" fill="#D0BFFF" {S2}/>
  <circle cx="24" cy="43" r="2.2" fill="#D0BFFF" {S2}/>
  <circle cx="5" cy="24" r="2.2" fill="#D0BFFF" {S2}/>
  <circle cx="43" cy="24" r="2.2" fill="#D0BFFF" {S2}/>
  <!-- cartoon purple virus body -->
  <circle cx="24" cy="24" r="13.5" fill="#9775FA" {S}/>
  <path d="M14 19a11 11 0 0 1 20 0" fill="#D0BFFF" opacity="0.45"/>
  <!-- mischievous eyes & zig-zag grin -->
  <circle cx="19" cy="22" r="3" fill="#FFF3BF" {S2}/>
  <circle cx="29" cy="22" r="3" fill="#FFF3BF" {S2}/>
  <circle cx="19.6" cy="22.4" r="1.2" fill="#1E293B"/>
  <circle cx="28.4" cy="22.4" r="1.2" fill="#1E293B"/>
  <path d="M17.5 30l3-2 3.5 2 3.5-2 3 2" fill="none" stroke="#1E293B" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
""",
    ),
    (
        "algorithm",
        "Алгоритм",
        f"""
  <!-- connector arrows -->
  <path d="M24 14v5M24 29v5" stroke="#1E293B" stroke-width="4.6" stroke-linecap="round"/>
  <path d="M24 14v5M24 29v5" stroke="#CBD5E1" stroke-width="2.2" stroke-linecap="round"/>
  <!-- start pill -->
  <rect x="13" y="5" width="22" height="9" rx="4.5" fill="#38A83D" {S}/>
  <!-- step rectangle -->
  <rect x="10" y="19" width="28" height="10" rx="2.5" fill="#4DABF7" {S}/>
  <path d="M16 24h16" stroke="#E7F5FF" stroke-width="2.4" stroke-linecap="round"/>
  <!-- end/decision diamond -->
  <path d="M24 33l11 5.5L24 44l-11-5.5z" fill="#FCC21A" {S}/>
""",
    ),
    (
        "loop",
        "Цикл",
        f"""
  <!-- top green arc + arrow -->
  <path d="M10 21a14.5 14.5 0 0 1 26.5-5" fill="none" stroke="#1E293B" stroke-width="7.2" stroke-linecap="round"/>
  <path d="M10 21a14.5 14.5 0 0 1 26.5-5" fill="none" stroke="#20C997" stroke-width="3.2" stroke-linecap="round"/>
  <path d="M31 16.5l8 1.5-1.8-8.2z" fill="#20C997" {S2}/>
  <!-- bottom blue arc + arrow -->
  <path d="M38 27a14.5 14.5 0 0 1-26.5 5" fill="none" stroke="#1E293B" stroke-width="7.2" stroke-linecap="round"/>
  <path d="M38 27a14.5 14.5 0 0 1-26.5 5" fill="none" stroke="#4DABF7" stroke-width="3.2" stroke-linecap="round"/>
  <path d="M17 31.5l-8-1.5 1.8 8.2z" fill="#4DABF7" {S2}/>
""",
    ),
    (
        "condition",
        "Умова",
        f"""
  <!-- branches -->
  <path d="M16 17H10v13M32 17h6v13" fill="none" stroke="#1E293B" stroke-width="4.8" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M16 17H10v13M32 17h6v13" fill="none" stroke="#CBD5E1" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
  <!-- central decision diamond -->
  <path d="M24 6l12 11-12 11-12-11z" fill="#FCC21A" {S}/>
  <circle cx="24" cy="17" r="3" fill="#FFF9DB"/>
  <!-- left TRUE green badge -->
  <circle cx="10" cy="36" r="6.5" fill="#38A83D" {S}/>
  <path d="M7.2 36l2 2 3.8-4" fill="none" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
  <!-- right FALSE red badge -->
  <circle cx="38" cy="36" r="6.5" fill="#E63329" {S}/>
  <path d="M35.5 33.5l5 5M40.5 33.5l-5 5" fill="none" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round"/>
""",
    ),
    (
        "variable",
        "Змінна",
        f"""
  <!-- open 3D toy container box holding a glowing cyan gem (zero text!) -->
  <path d="M8 19l16-6 16 6v17l-16 7-16-7V19z" fill="#FF922B" {S}/>
  <path d="M8 19l16 6 16-6" fill="none" {S}/>
  <path d="M24 25v18" {S}/>
  <!-- left face lighter shade -->
  <path d="M9.5 20.8l13.3 5v15l-13.3-5.8V20.8z" fill="#FFA94D" opacity="0.65"/>
  <!-- glowing data diamond rising out of box -->
  <path d="M24 5l8 7.5-8 7.5-8-7.5z" fill="#38E8FF" {S}/>
  <path d="M24 8l4.5 4.5L24 17l-4.5-4.5z" fill="#E3FAFC" opacity="0.7"/>
""",
    ),
    (
        "table",
        "Таблиця",
        f"""
  <rect x="6" y="8" width="36" height="32" rx="4" fill="#F8FAFC" {S}/>
  <!-- emerald header row -->
  <path d="M6 12a4 4 0 0 1 4-4h28a4 4 0 0 1 4 4v6H6v-6z" fill="#20C997" {S}/>
  <!-- grid lines -->
  <path d="M6 26h36M6 33h36M18 18v22M30 18v22" {S2}/>
  <!-- highlighted cell -->
  <rect x="19.5" y="19.5" width="9" height="5" fill="#FCC21A"/>
""",
    ),
    (
        "presentation",
        "Презентація",
        f"""
  <!-- stand legs -->
  <path d="M24 33v9M16 42l8-6 8 6" stroke="#1E293B" stroke-width="4.6" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M24 33v9M16 42l8-6 8 6" stroke="#CBD5E1" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/>
  <!-- top bar -->
  <rect x="5" y="6" width="38" height="5" rx="2.5" fill="#FF922B" {S}/>
  <!-- screen -->
  <rect x="8" y="11" width="32" height="22" rx="2.5" fill="#FFF9DB" {S}/>
  <!-- mini bar chart on slide -->
  <rect x="13" y="23" width="5" height="6" rx="1" fill="#4DABF7" {S2}/>
  <rect x="21.5" y="18" width="5" height="11" rx="1" fill="#38A83D" {S2}/>
  <rect x="30" y="15" width="5" height="14" rx="1" fill="#E63329" {S2}/>
""",
    ),
    (
        "text",
        "Текст",
        f"""
  <!-- page -->
  <rect x="7" y="6" width="26" height="36" rx="4" fill="#F8FAFC" {S}/>
  <!-- header bar + lines -->
  <rect x="12" y="12" width="14" height="4" rx="1.5" fill="#4DABF7"/>
  <path d="M12 22h16M12 28h16M12 34h10" stroke="#64748B" stroke-width="2.6" stroke-linecap="round"/>
  <!-- angled yellow pencil -->
  <path d="M39 11l4 4-15 15-5.5 1.5L24 26z" fill="#FCC21A" {S}/>
  <path d="M36 14l4 4" {S2}/>
""",
    ),
    (
        "drawing",
        "Малюнок",
        f"""
  <!-- palette shape -->
  <path d="M24 7C13.5 7 6 14.5 6 24c0 9 7 16 15.5 16 2.8 0 4.5-1.6 4.5-3.8 0-1.4-.6-2.5-.6-3.4 0-1.4 1.1-2.3 2.7-2.3h4.4C38 30.5 42 26.8 42 21.5 42 13 34 7 24 7z" fill="#FDE68A" {S}/>
  <!-- 4 vivid paint blobs -->
  <circle cx="15" cy="21" r="3.4" fill="#E63329" {S2}/>
  <circle cx="22" cy="14.5" r="3.4" fill="#4DABF7" {S2}/>
  <circle cx="31" cy="16" r="3.4" fill="#38A83D" {S2}/>
  <circle cx="35" cy="23.5" r="3.2" fill="#9775FA" {S2}/>
  <!-- thumb hole -->
  <circle cx="18" cy="32" r="3.3" fill="#FFFFFF" {S2}/>
""",
    ),
    (
        "mail",
        "Пошта",
        f"""
  <rect x="5" y="10" width="38" height="28" rx="4.5" fill="#FFF5F5" {S}/>
  <!-- bottom flap crease -->
  <path d="M7 36l12-11M41 36L29 25" stroke="#CBD5E1" stroke-width="2.2" stroke-linecap="round"/>
  <!-- red/pink top V-flap -->
  <path d="M6.5 12.5L24 26l17.5-13.5" fill="#FF8787" {S}/>
  <path d="M6.5 12.5L24 26l17.5-13.5" fill="none" {S}/>
  <!-- gold seal dot -->
  <circle cx="24" cy="26" r="3.6" fill="#FCC21A" {S2}/>
""",
    ),
    (
        "browser",
        "Браузер",
        f"""
  <!-- window -->
  <rect x="5" y="8" width="38" height="32" rx="4.5" fill="#E7F5FF" {S}/>
  <!-- top toolbar -->
  <path d="M5 12.5A4.5 4.5 0 0 1 9.5 8h29A4.5 4.5 0 0 1 43 12.5V16H5v-3.5z" fill="#4DABF7" {S}/>
  <circle cx="10.5" cy="12" r="1.5" fill="#FF6B6B"/>
  <circle cx="15.5" cy="12" r="1.5" fill="#FCC21A"/>
  <circle cx="20.5" cy="12" r="1.5" fill="#51CF66"/>
  <!-- mini globe inside browser -->
  <circle cx="24" cy="28" r="8.5" fill="#38D9A9" {S2}/>
  <ellipse cx="24" cy="28" rx="4" ry="8.5" fill="none" {S2}/>
  <path d="M15.8 28h16.4" {S2}/>
""",
    ),
    (
        "cloud",
        "Хмара",
        f"""
  <path d="M14 37h21a8.5 8.5 0 0 0 1.4-16.9A11 11 0 0 0 15.2 17a8 8 0 0 0-1.2 15.9z" fill="#74C0FC" {S}/>
  <path d="M15 21a8 8 0 0 1 15-3" fill="none" stroke="#E7F5FF" stroke-width="2.6" stroke-linecap="round"/>
  <!-- crisp white upload arrow -->
  <path d="M24 33V21M19 25.5L24 20.5l5 5" fill="none" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
""",
    ),
    (
        "printer",
        "Принтер",
        f"""
  <!-- top paper tray -->
  <rect x="13" y="6" width="22" height="11" rx="2" fill="#F8FAFC" {S}/>
  <!-- printer body -->
  <rect x="5" y="16" width="38" height="17" rx="4.5" fill="#4DABF7" {S}/>
  <path d="M8 19h32v3.5H8z" fill="#A5D8FF" opacity="0.55"/>
  <!-- status LEDs -->
  <circle cx="36" cy="22.5" r="2" fill="#51CF66"/>
  <!-- output printed sheet -->
  <rect x="13" y="27" width="22" height="15" rx="2" fill="#FFFFFF" {S}/>
  <path d="M18 32h12M18 37h8" stroke="#4DABF7" stroke-width="2.4" stroke-linecap="round"/>
""",
    ),
    (
        "keyboard",
        "Клавіатура",
        f"""
  <!-- board -->
  <rect x="4" y="12" width="40" height="24" rx="5" fill="#CBD5E1" {S}/>
  <path d="M7 15h34v3H7z" fill="#F8FAFC" opacity="0.7"/>
  <!-- keycaps row 1 -->
  <rect x="8.5" y="17.5" width="4.5" height="4" rx="1" fill="#FFFFFF" stroke="#1E293B" stroke-width="1.5"/>
  <rect x="15.5" y="17.5" width="4.5" height="4" rx="1" fill="#FFFFFF" stroke="#1E293B" stroke-width="1.5"/>
  <rect x="22.5" y="17.5" width="4.5" height="4" rx="1" fill="#FFFFFF" stroke="#1E293B" stroke-width="1.5"/>
  <rect x="29.5" y="17.5" width="4.5" height="4" rx="1" fill="#FFFFFF" stroke="#1E293B" stroke-width="1.5"/>
  <rect x="36" y="17.5" width="3.5" height="4" rx="1" fill="#FF922B" stroke="#1E293B" stroke-width="1.5"/>
  <!-- keycaps row 2 -->
  <rect x="9.5" y="23.5" width="4.5" height="4" rx="1" fill="#FFFFFF" stroke="#1E293B" stroke-width="1.5"/>
  <rect x="16.5" y="23.5" width="4.5" height="4" rx="1" fill="#FFFFFF" stroke="#1E293B" stroke-width="1.5"/>
  <rect x="23.5" y="23.5" width="4.5" height="4" rx="1" fill="#FFFFFF" stroke="#1E293B" stroke-width="1.5"/>
  <rect x="30.5" y="23.5" width="8" height="4" rx="1" fill="#4DABF7" stroke="#1E293B" stroke-width="1.5"/>
  <!-- spacebar -->
  <rect x="14" y="29.5" width="20" height="3.8" rx="1.4" fill="#FCC21A" stroke="#1E293B" stroke-width="1.5"/>
""",
    ),
    (
        "mouse",
        "Миша",
        f"""
  <!-- cord -->
  <path d="M24 12V8c0-2.5 2-4 5-4" fill="none" stroke="#1E293B" stroke-width="4.6" stroke-linecap="round"/>
  <path d="M24 12V8c0-2.5 2-4 5-4" fill="none" stroke="#CBD5E1" stroke-width="2.1" stroke-linecap="round"/>
  <!-- rounded body -->
  <rect x="12" y="12" width="24" height="31" rx="12" fill="#F8FAFC" {S}/>
  <!-- top buttons divider -->
  <path d="M12 24h24M24 12v12" {S2}/>
  <!-- highlighted left click button -->
  <path d="M24 12h-1a11 11 0 0 0-11 11v1h12V12z" fill="#74C0FC" opacity="0.65"/>
  <path d="M12 24h24M24 12v12" {S2}/>
  <!-- scroll wheel -->
  <rect x="21.5" y="16" width="5" height="7" rx="2.5" fill="#FCC21A" {S2}/>
""",
    ),
    (
        "monitor",
        "Монітор",
        f"""
  <!-- stand -->
  <path d="M20 35h8l1.5 6h-11z" fill="#CBD5E1" {S}/>
  <path d="M14 41h20" stroke="#1E293B" stroke-width="4.8" stroke-linecap="round"/>
  <path d="M14 41h20" stroke="#CBD5E1" stroke-width="2.2" stroke-linecap="round"/>
  <!-- bezel -->
  <rect x="5" y="8" width="38" height="27" rx="4.5" fill="#475569" {S}/>
  <!-- glowing cyan screen -->
  <rect x="9" y="12" width="30" height="19" rx="2" fill="#38D9A9" {S2}/>
  <path d="M12 15h11l-7 13h-4z" fill="#C3FAE8" opacity="0.55"/>
  <!-- power dot -->
  <circle cx="24" cy="33" r="1.2" fill="#FCC21A"/>
""",
    ),
    (
        "server",
        "Сервер",
        f"""
  <!-- 3 stacked server blades -->
  <rect x="7" y="6" width="34" height="10.5" rx="3" fill="#475569" {S}/>
  <rect x="7" y="18.7" width="34" height="10.5" rx="3" fill="#475569" {S}/>
  <rect x="7" y="31.5" width="34" height="10.5" rx="3" fill="#475569" {S}/>
  <path d="M10 8.5h28M10 21.2h28M10 34h28" stroke="#64748B" stroke-width="1.6" stroke-linecap="round"/>
  <!-- vent bars -->
  <path d="M12 11.8h12M12 24.5h12M12 37.3h12" stroke="#CBD5E1" stroke-width="2.5" stroke-linecap="round"/>
  <!-- glowing status LEDs -->
  <circle cx="30" cy="11.2" r="2.2" fill="#38F28A"/>
  <circle cx="35.5" cy="11.2" r="2.2" fill="#38E8FF"/>
  <circle cx="30" cy="24" r="2.2" fill="#38F28A"/>
  <circle cx="35.5" cy="24" r="2.2" fill="#FCC21A"/>
  <circle cx="30" cy="36.7" r="2.2" fill="#38F28A"/>
  <circle cx="35.5" cy="36.7" r="2.2" fill="#38E8FF"/>
""",
    ),
]


def main():
    assert len(ICONS) == 24, f"Expected 24 icons, got {len(ICONS)}"
    bundle = {}
    cards_html = []

    for icon_id, title_uk, body in ICONS:
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="48" height="48">{body.strip()}</svg>\n'
        svg_path = os.path.join(OUT_DIR, f"{icon_id}.svg")
        with open(svg_path, "w", encoding="utf-8") as fh:
            fh.write(svg)
        bundle[icon_id] = svg.strip()
        cards_html.append(
            f'<div class="card"><div class="row">{svg}<span class="sm">{svg}</span></div>'
            f'<b>{title_uk}</b><code>{icon_id}.svg</code></div>'
        )

    # Compact JS bundle for direct integration into index.html
    bundle_path = os.path.join(OUT_DIR, "icons_bundle.js")
    with open(bundle_path, "w", encoding="utf-8") as fh:
        fh.write("/* ІнфоКвест HD · K-ICONS · 24 SVG-іконки тем інформатики (48×48, без тексту) */\n")
        fh.write("window.IQ_TOPIC_ICONS = " + json.dumps(bundle, ensure_ascii=False, separators=(",", ":")) + ";\n")

    # Visual contact sheet (light + dark themes)
    grid = "\n".join(cards_html)
    preview_html = f"""<!doctype html>
<html lang="uk"><head><meta charset="utf-8"><title>K-ICONS — 24 SVG-іконки тем інформатики</title>
<style>
  body{{margin:0;font:14px/1.35 "Nunito","Segoe UI",sans-serif;background:#F1F5F9;color:#0F172A}}
  section{{padding:22px 26px}}
  section.dark{{background:#12172B;color:#E2E8F0}}
  h1{{margin:0 0 14px;font-size:20px}}
  .grid{{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:12px}}
  .card{{background:#FFFFFF;border:2px solid #CBD5E1;border-radius:14px;padding:10px 8px;display:flex;flex-direction:column;align-items:center;gap:5px;text-align:center}}
  .dark .card{{background:#1B2340;border-color:#334155}}
  .row{{display:flex;align-items:center;gap:8px}}
  .sm svg{{width:24px;height:24px}}
  b{{font-size:13px}}
  code{{font-size:11px;opacity:.7}}
</style></head><body>
<section><h1>K-ICONS · 24 SVG-іконки (світла тема · 48px + 24px)</h1><div class="grid">{grid}</div></section>
<section class="dark"><h1>K-ICONS · 24 SVG-іконки (темна тема · 48px + 24px)</h1><div class="grid">{grid}</div></section>
</body></html>
"""
    with open(os.path.join(OUT_DIR, "preview.html"), "w", encoding="utf-8") as fh:
        fh.write(preview_html)

    sz = os.path.getsize(bundle_path)
    print(f"Generated {len(ICONS)} SVG icons + icons_bundle.js ({sz / 1024:.1f} KB) + preview.html")


if __name__ == "__main__":
    main()
