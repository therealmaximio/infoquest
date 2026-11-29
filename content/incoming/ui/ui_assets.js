/* ==========================================================================
   ІнфоКвест HD · K-UI SVG Assets Bundle (ui_assets.js)
   Офлайн SVG-компоненти у стилі Kenney UI Pack / Game Icons / Input Prompts /
   Mobile Controls / Medals (працює у file:// та Android APK без CDN).
   ========================================================================== */
window.IQ_UI_ASSETS = {
  hud: {
    coin: `<svg viewBox="0 0 32 32" xmlns="http://www.w3.org/2000/svg"><circle cx="16" cy="16" r="13" fill="#FFBF1F" stroke="#1E293B" stroke-width="2.2"/><circle cx="16" cy="16" r="9" fill="#FFD866" stroke="#D49500" stroke-width="1.6"/><path d="M16 10l2 4 4.5.7-3.2 3.1.8 4.4L16 20l-4.1 2.2.8-4.4-3.2-3.1 4.5-.7z" fill="#D49500"/></svg>`,
    heart: `<svg viewBox="0 0 32 32" xmlns="http://www.w3.org/2000/svg"><path d="M16 27.5S4.5 20.4 4.5 11.8A6.3 6.3 0 0 1 16 8.3a6.3 6.3 0 0 1 11.5 3.5c0 8.6-11.5 15.7-11.5 15.7z" fill="#EE4949" stroke="#1E293B" stroke-width="2.2" stroke-linejoin="round"/><path d="M9.5 11.2a2.6 2.6 0 0 1 3.4-1.7" fill="none" stroke="#FFC9C9" stroke-width="2.2" stroke-linecap="round"/></svg>`,
    heart_off: `<svg viewBox="0 0 32 32" xmlns="http://www.w3.org/2000/svg"><path d="M16 27.5S4.5 20.4 4.5 11.8A6.3 6.3 0 0 1 16 8.3a6.3 6.3 0 0 1 11.5 3.5c0 8.6-11.5 15.7-11.5 15.7z" fill="#475569" fill-opacity="0.45" stroke="#94A3B8" stroke-width="2" stroke-linejoin="round"/></svg>`,
    timer: `<svg viewBox="0 0 32 32" xmlns="http://www.w3.org/2000/svg"><path d="M12 4h8M16 4v4" stroke="#CBD5E1" stroke-width="2.6" stroke-linecap="round"/><circle cx="16" cy="18" r="10.5" fill="#334155" stroke="#F8FAFC" stroke-width="2.2"/><path d="M16 12v6l4 2.5" fill="none" stroke="#FFD43B" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/></svg>`,
    key: `<svg viewBox="0 0 32 32" xmlns="http://www.w3.org/2000/svg"><path d="M14.5 18.5l12-12M22.5 10.5l3 3M25 8l2.5 2.5" stroke="#1E293B" stroke-width="5" stroke-linecap="round"/><path d="M14.5 18.5l12-12M22.5 10.5l3 3M25 8l2.5 2.5" stroke="#FFBF1F" stroke-width="2.6" stroke-linecap="round"/><circle cx="10.5" cy="21.5" r="6" fill="#FFBF1F" stroke="#1E293B" stroke-width="2.2"/><circle cx="10.5" cy="21.5" r="2.2" fill="#1E293B"/></svg>`,
    star: `<svg viewBox="0 0 32 32" xmlns="http://www.w3.org/2000/svg"><path d="M16 3.5l3.7 7.6 8.3 1.2-6 5.9 1.4 8.3-7.4-3.9-7.4 3.9 1.4-8.3-6-5.9 8.3-1.2z" fill="#FFBF1F" stroke="#1E293B" stroke-width="2" stroke-linejoin="round"/></svg>`,
    star_off: `<svg viewBox="0 0 32 32" xmlns="http://www.w3.org/2000/svg"><path d="M16 3.5l3.7 7.6 8.3 1.2-6 5.9 1.4 8.3-7.4-3.9-7.4 3.9 1.4-8.3-6-5.9 8.3-1.2z" fill="#CBD5E1" fill-opacity="0.45" stroke="#94A3B8" stroke-width="1.8" stroke-linejoin="round"/></svg>`,
    sound_on: `<svg viewBox="0 0 32 32" xmlns="http://www.w3.org/2000/svg">
      <!-- rounded speaker body (crisp white + slate shade so it pops on green, dark & light) -->
      <path d="M5 12.2a2.2 2.2 0 0 1 2.2-2.2H11l5.6-4.7A1.4 1.4 0 0 1 19 6.4v19.2a1.4 1.4 0 0 1-2.4 1.1L11 22H7.2A2.2 2.2 0 0 1 5 19.8z" fill="#F8FAFC" stroke="#1E293B" stroke-width="2.2" stroke-linejoin="round"/>
      <path d="M11 10.6v10.8" stroke="#CBD5E1" stroke-width="2" stroke-linecap="round"/>
      <!-- bold 2-layer sound waves (dark outline + warm bright core) -->
      <path d="M22.2 11.4a6.4 6.4 0 0 1 0 9.2M25.6 8.2a11 11 0 0 1 0 15.6" fill="none" stroke="#1E293B" stroke-width="4.6" stroke-linecap="round"/>
      <path d="M22.2 11.4a6.4 6.4 0 0 1 0 9.2M25.6 8.2a11 11 0 0 1 0 15.6" fill="none" stroke="#FFE066" stroke-width="2.3" stroke-linecap="round"/>
    </svg>`,
    sound_off: `<svg viewBox="0 0 32 32" xmlns="http://www.w3.org/2000/svg">
      <path d="M5 12.2a2.2 2.2 0 0 1 2.2-2.2H11l5.6-4.7A1.4 1.4 0 0 1 19 6.4v19.2a1.4 1.4 0 0 1-2.4 1.1L11 22H7.2A2.2 2.2 0 0 1 5 19.8z" fill="#CBD5E1" stroke="#1E293B" stroke-width="2.2" stroke-linejoin="round"/>
      <path d="M21.8 12.2l6.4 7.6M28.2 12.2l-6.4 7.6" fill="none" stroke="#1E293B" stroke-width="5" stroke-linecap="round"/>
      <path d="M21.8 12.2l6.4 7.6M28.2 12.2l-6.4 7.6" fill="none" stroke="#FF6B6B" stroke-width="2.6" stroke-linecap="round"/>
    </svg>`,
    music: `<svg viewBox="0 0 32 32" xmlns="http://www.w3.org/2000/svg">
      <!-- chunky double eighth-note in warm white/gold with dark outline (pops on purple & dark HUD) -->
      <path d="M12.5 22.5V8.6l13-3.2V19.5" fill="none" stroke="#1E293B" stroke-width="6.4" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M12.5 8.6l13-3.2v4.4l-13 3.2z" fill="#FFE066" stroke="#1E293B" stroke-width="2" stroke-linejoin="round"/>
      <path d="M12.5 22.5V9.5M25.5 19.5V6.2" fill="none" stroke="#FFF9DB" stroke-width="2.6" stroke-linecap="round"/>
      <ellipse cx="9.6" cy="23.2" rx="4.4" ry="3.4" transform="rotate(-18 9.6 23.2)" fill="#FFE066" stroke="#1E293B" stroke-width="2.2"/>
      <ellipse cx="22.6" cy="20.2" rx="4.4" ry="3.4" transform="rotate(-18 22.6 20.2)" fill="#FFE066" stroke="#1E293B" stroke-width="2.2"/>
      <circle cx="8.6" cy="22.4" r="1.2" fill="#FFFFFF"/>
      <circle cx="21.6" cy="19.4" r="1.2" fill="#FFFFFF"/>
    </svg>`,
    music_off: `<svg viewBox="0 0 32 32" xmlns="http://www.w3.org/2000/svg">
      <path d="M12.5 22.5V8.6l13-3.2V19.5" fill="none" stroke="#1E293B" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M12.5 8.6l13-3.2v4.4l-13 3.2z" fill="#CBD5E1" stroke="#1E293B" stroke-width="2" stroke-linejoin="round"/>
      <path d="M12.5 22.5V9.5M25.5 19.5V6.2" fill="none" stroke="#CBD5E1" stroke-width="2.4" stroke-linecap="round"/>
      <ellipse cx="9.6" cy="23.2" rx="4.2" ry="3.2" transform="rotate(-18 9.6 23.2)" fill="#CBD5E1" stroke="#1E293B" stroke-width="2"/>
      <ellipse cx="22.6" cy="20.2" rx="4.2" ry="3.2" transform="rotate(-18 22.6 20.2)" fill="#CBD5E1" stroke="#1E293B" stroke-width="2"/>
      <path d="M6 6l20 20" stroke="#1E293B" stroke-width="5.2" stroke-linecap="round"/>
      <path d="M6 6l20 20" stroke="#FF6B6B" stroke-width="2.6" stroke-linecap="round"/>
    </svg>`,
    fullscreen: `<svg viewBox="0 0 32 32" xmlns="http://www.w3.org/2000/svg"><path d="M5 12V5h7M20 5h7v7M27 20v7h-7M12 27H5v-7" fill="none" stroke="currentColor" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/></svg>`
  },

  touch: {
    joy_base: `<svg viewBox="0 0 132 132" xmlns="http://www.w3.org/2000/svg">
      <circle cx="66" cy="66" r="61" fill="#10162A" fill-opacity="0.48" stroke="#FFFFFF" stroke-opacity="0.42" stroke-width="3"/>
      <circle cx="66" cy="66" r="46" fill="none" stroke="#FFFFFF" stroke-opacity="0.2" stroke-width="2" stroke-dasharray="6 6"/>
      <path d="M66 13l8 11H58zM66 119l8-11H58zM13 66l11-8v16zM119 66l-11-8v16z" fill="#FFFFFF" fill-opacity="0.68"/>
    </svg>`,
    joy_knob: `<svg viewBox="0 0 60 60" xmlns="http://www.w3.org/2000/svg">
      <circle cx="30" cy="30" r="26" fill="#4DABF7" stroke="#FFFFFF" stroke-width="3.2"/>
      <circle cx="30" cy="28" r="18" fill="#74C0FC" fill-opacity="0.6"/>
      <circle cx="23" cy="21" r="6" fill="#FFFFFF" fill-opacity="0.55"/>
    </svg>`,
    jump_icon: `<svg viewBox="0 0 36 36" xmlns="http://www.w3.org/2000/svg"><path d="M18 6l11 12h-7v12h-8V18H7z" fill="#FFFFFF" stroke="#1E293B" stroke-width="2.2" stroke-linejoin="round"/></svg>`,
    action_icon: `<svg viewBox="0 0 36 36" xmlns="http://www.w3.org/2000/svg"><path d="M19.5 4L8 20h9l-1.5 12L28 16h-9z" fill="#FFFFFF" stroke="#1E293B" stroke-width="2.2" stroke-linejoin="round"/></svg>`
  },

  prompts: {
    wasd: `<svg viewBox="0 0 76 52" xmlns="http://www.w3.org/2000/svg">
      <g font-family="Nunito,sans-serif" font-weight="900" font-size="11" text-anchor="middle">
        <rect x="27" y="3" width="22" height="20" rx="5" fill="#F8FAFC" stroke="#1E293B" stroke-width="2"/><path d="M29 22h18" stroke="#CBD5E1" stroke-width="2"/>
        <text x="38" y="17" fill="#18203A">W</text>
        <rect x="3" y="27" width="22" height="20" rx="5" fill="#F8FAFC" stroke="#1E293B" stroke-width="2"/><text x="14" y="41" fill="#18203A">A</text>
        <rect x="27" y="27" width="22" height="20" rx="5" fill="#F8FAFC" stroke="#1E293B" stroke-width="2"/><text x="38" y="41" fill="#18203A">S</text>
        <rect x="51" y="27" width="22" height="20" rx="5" fill="#F8FAFC" stroke="#1E293B" stroke-width="2"/><text x="62" y="41" fill="#18203A">D</text>
      </g>
    </svg>`,
    space: `<svg viewBox="0 0 76 52" xmlns="http://www.w3.org/2000/svg">
      <rect x="4" y="14" width="68" height="24" rx="7" fill="#38D9A9" stroke="#1E293B" stroke-width="2.2"/>
      <rect x="7" y="16" width="62" height="6" rx="3" fill="#C3FAE8" opacity="0.5"/>
      <path d="M22 29v3h32v-3" fill="none" stroke="#18203A" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>`,
    key_e: `<svg viewBox="0 0 76 52" xmlns="http://www.w3.org/2000/svg">
      <rect x="20" y="9" width="36" height="34" rx="8" fill="#FF922B" stroke="#1E293B" stroke-width="2.4"/>
      <rect x="24" y="12" width="28" height="7" rx="3" fill="#FFD8A8" opacity="0.55"/>
      <text x="38" y="32" text-anchor="middle" font-family="Nunito,sans-serif" font-weight="900" font-size="18" fill="#FFFFFF">E</text>
    </svg>`,
    touch_joy: `<svg viewBox="0 0 76 52" xmlns="http://www.w3.org/2000/svg">
      <circle cx="38" cy="26" r="20" fill="#E7F5FF" stroke="#1E293B" stroke-width="2.2"/>
      <circle cx="44" cy="22" r="9.5" fill="#4DABF7" stroke="#1E293B" stroke-width="2.2"/>
      <path d="M38 9l4 5h-8zM38 43l4-5h-8zM21 26l5-4v8zM55 26l-5-4v8z" fill="#64748B"/>
    </svg>`,
    mouse_drag: `<svg viewBox="0 0 76 52" xmlns="http://www.w3.org/2000/svg">
      <rect x="25" y="7" width="26" height="38" rx="13" fill="#F8FAFC" stroke="#1E293B" stroke-width="2.2"/>
      <path d="M25 22h26M38 7v15" stroke="#1E293B" stroke-width="2"/>
      <rect x="35.5" y="12" width="5" height="7" rx="2.5" fill="#FFBF1F" stroke="#1E293B" stroke-width="1.8"/>
      <path d="M12 26h8M15 22l-4 4 4 4M64 26h-8M61 22l4 4-4 4" fill="none" stroke="#4DABF7" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>`,
    touch_tap: `<svg viewBox="0 0 76 52" xmlns="http://www.w3.org/2000/svg">
      <circle cx="34" cy="18" r="11" fill="none" stroke="#4DABF7" stroke-width="2.5" stroke-dasharray="4 3"/>
      <circle cx="34" cy="18" r="5" fill="#4DABF7"/>
      <path d="M34 19v15l-4-3.5a3 3 0 0 0-4.2 4.2l8.2 9.3h12l2-13a3 3 0 0 0-3-3.5h-6V19a2.5 2.5 0 0 0-5 0z" fill="#FFE066" stroke="#1E293B" stroke-width="2.2" stroke-linejoin="round"/>
    </svg>`
  },

  medals: {
    bronze: `<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
      <path d="M20 6h10l6 22H26z" fill="#4DABF7" stroke="#1E293B" stroke-width="2.4" stroke-linejoin="round"/>
      <path d="M44 6H34l-6 22h10z" fill="#2279C4" stroke="#1E293B" stroke-width="2.4" stroke-linejoin="round"/>
      <circle cx="32" cy="40" r="18" fill="#CD7F32" stroke="#1E293B" stroke-width="2.6"/>
      <circle cx="32" cy="40" r="13.5" fill="#E69A50" stroke="#9C571B" stroke-width="2"/>
      <path d="M32 30l2.8 5.8 6.4.9-4.6 4.5 1.1 6.4-5.7-3-5.7 3 1.1-6.4-4.6-4.5 6.4-.9z" fill="#FFF3E0" stroke="#9C571B" stroke-width="1.6" stroke-linejoin="round"/>
    </svg>`,
    silver: `<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
      <path d="M20 6h10l6 22H26z" fill="#9775FA" stroke="#1E293B" stroke-width="2.4" stroke-linejoin="round"/>
      <path d="M44 6H34l-6 22h10z" fill="#6741D9" stroke="#1E293B" stroke-width="2.4" stroke-linejoin="round"/>
      <circle cx="32" cy="40" r="18" fill="#CBD5E1" stroke="#1E293B" stroke-width="2.6"/>
      <circle cx="32" cy="40" r="13.5" fill="#E2E8F0" stroke="#64748B" stroke-width="2"/>
      <path d="M32 30l2.8 5.8 6.4.9-4.6 4.5 1.1 6.4-5.7-3-5.7 3 1.1-6.4-4.6-4.5 6.4-.9z" fill="#FFFFFF" stroke="#64748B" stroke-width="1.6" stroke-linejoin="round"/>
    </svg>`,
    gold: `<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
      <path d="M20 6h10l6 22H26z" fill="#EE4949" stroke="#1E293B" stroke-width="2.4" stroke-linejoin="round"/>
      <path d="M44 6H34l-6 22h10z" fill="#BE3131" stroke="#1E293B" stroke-width="2.4" stroke-linejoin="round"/>
      <circle cx="32" cy="40" r="18" fill="#FFBF1F" stroke="#1E293B" stroke-width="2.6"/>
      <circle cx="32" cy="40" r="13.5" fill="#FFE066" stroke="#D49500" stroke-width="2"/>
      <path d="M32 30l2.8 5.8 6.4.9-4.6 4.5 1.1 6.4-5.7-3-5.7 3 1.1-6.4-4.6-4.5 6.4-.9z" fill="#FFFFFF" stroke="#D49500" stroke-width="1.6" stroke-linejoin="round"/>
    </svg>`,
    trophy: `<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
      <path d="M18 14H9c0 10 4 16 11 17M46 14h9c0 10-4 16-11 17" fill="none" stroke="#1E293B" stroke-width="6.5" stroke-linecap="round"/>
      <path d="M18 14H9c0 10 4 16 11 17M46 14h9c0 10-4 16-11 17" fill="none" stroke="#FFBF1F" stroke-width="3.2" stroke-linecap="round"/>
      <path d="M18 10h28v16c0 9-6 15-14 15s-14-6-14-15z" fill="#FFBF1F" stroke="#1E293B" stroke-width="2.6" stroke-linejoin="round"/>
      <path d="M22 14h6v14c0 3 1 5 2 7-5-1-8-5-8-11z" fill="#FFF3BF" opacity="0.7"/>
      <rect x="28" y="41" width="8" height="9" fill="#D49500" stroke="#1E293B" stroke-width="2.4"/>
      <rect x="19" y="50" width="26" height="8" rx="3" fill="#3F5EA8" stroke="#1E293B" stroke-width="2.6"/>
      <path d="M32 18l2 4 4.5.7-3.3 3.1.8 4.4-4-2.1-4 2.1.8-4.4-3.3-3.1 4.5-.7z" fill="#FFFFFF" stroke="#D49500" stroke-width="1.4" stroke-linejoin="round"/>
    </svg>`,
    perfect: `<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
      <path d="M32 6l6.5 4.8 8-.8 3.2 7.4 7.4 3.2-.8 8L61 35l-4.8 6.5.8 8-7.4 3.2-3.2 7.4-8-.8L32 64l-6.5-4.8-8 .8-3.2-7.4-7.4-3.2.8-8L3 35l4.8-6.5-.8-8 7.4-3.2 3.2-7.4 8 .8z" transform="scale(0.86) translate(5.2,3)" fill="#20C997" stroke="#1E293B" stroke-width="2.6" stroke-linejoin="round"/>
      <circle cx="32" cy="33" r="16" fill="#E6FCF5" stroke="#128F6A" stroke-width="2.2"/>
      <path d="M23.5 33.5l5.5 5.5 11.5-12" fill="none" stroke="#128F6A" stroke-width="4.4" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>`,
    rank_shield: `<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
      <path d="M32 6l22 8v18c0 14-9.5 22-22 26C19.5 54 10 46 10 32V14z" fill="#3F5EA8" stroke="#1E293B" stroke-width="2.6" stroke-linejoin="round"/>
      <path d="M32 11l17 6v14c0 11-7 17.5-17 21-10-3.5-17-10-17-21V17z" fill="#4DABF7" stroke="#1E3A5F" stroke-width="2"/>
      <path d="M22 36l10-9 10 9M22 27l10-9 10 9" fill="none" stroke="#FFE066" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>`
  }
};
