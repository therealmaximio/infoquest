#!/usr/bin/env python3
"""
K-SND Builder: packs 15 curated CC0 Kenney OGG interface/game SFX into snd_ui.js (base64)
and copies 4 lightweight Kenney OGG music loops (music_yard/mini/boss/xmas.ogg) next to index.html.

Usage:
  python content/incoming/build_snd_pack.py
"""

import base64
import json
import os
import shutil

KENNEY_AUDIO = os.environ.get(
    "KENNEY_AUDIO",
    r"E:\3D\3D\Kenney Game Assets All-in-1\Kenney Game Assets All-in-1\Audio",
)
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))

SFX_MAP = [
    ("click", "Interface Sounds/Audio/select_002.ogg", "Натискання кнопки UI"),
    ("ok",    "Interface Sounds/Audio/confirmation_001.ogg", "Правильна відповідь"),
    ("bad",   "Interface Sounds/Audio/error_004.ogg", "Неправильна відповідь"),
    ("combo", "Digital Audio/Audio/powerUp7.ogg", "Серія правильних відповідей"),
    ("coin",  "Digital Audio/Audio/pepSound3.ogg", "Монета / +XP"),
    ("jump",  "Digital Audio/Audio/phaseJump2.ogg", "Стрибок Біта в 3D"),
    ("pop",   "Interface Sounds/Audio/pluck_001.ogg", "Поп-ефект / картка"),
    ("tick",  "Interface Sounds/Audio/tick_001.ogg", "Тік таймера (≤ 3 с)"),
    ("win",   "Music Jingles/Audio (Pizzicato)/jingles-pizzicato_10.ogg", "Перемога / фініш"),
    ("lose",  "Digital Audio/Audio/lowThreeTone.ogg", "Поразка / кінець спроб"),
    ("chest", "RPG Audio/Audio/handleCoins2.ogg", "Відкрити скриню / нагорода"),
    ("boost", "Digital Audio/Audio/phaserUp5.ogg", "Турбо-прискорення"),
    ("hit",   "Digital Audio/Audio/zap1.ogg", "Постріл башти / удар"),
    ("open",  "Interface Sounds/Audio/open_001.ogg", "Відкриття панелі / дверей"),
    ("close", "Interface Sounds/Audio/close_001.ogg", "Закриття / назад"),
]

MUSIC_MAP = [
    ("yard", "music_yard.ogg", "Music Loops/Loops/Farm Frolics.ogg", "Шкільний двір / острови"),
    ("mini", "music_mini.ogg", "Music Loops/Loops/Time Driving.ogg", "Міні-ігри (картинг, оббі, гольф)"),
    ("boss", "music_boss.ogg", "Music Loops/Loops/Mission Plausible.ogg", "Боси та Захисти сервер 3D"),
    ("xmas", "music_xmas.ogg", "Music Loops/Loops/Polka Train.ogg", "Новорічний потяг і Сніжки знань"),
]

PLAYER_JS = r'''/* ==========================================================================
   ІнфоКвест HD · K-SND · Офлайн-звуки інтерфейсу (15 CC0 Kenney OGG) +
   фонова музика за вимогою (music_yard/mini/boss/xmas.ogg).
   API: window.IQ_SND.{play(kind), bgm(mode), stopBgm(), setSfxVol(v),
                       setBgmVol(v), setMuted(b), state(), KINDS, TRACKS}
   ========================================================================== */
(function () {
  const DATA = __SFX_DATA_JSON__;
  const TRACKS = __TRACKS_JSON__;

  const LS = {
    get(k, def) {
      try { const v = localStorage.getItem(k); return v === null ? def : v; } catch (e) { return def; }
    },
    set(k, v) {
      try { localStorage.setItem(k, String(v)); } catch (e) {}
    }
  };

  let sfxVol = Math.max(0, Math.min(1, parseFloat(LS.get("iq_vol_sfx", "0.80")) || 0.80));
  let bgmVol = Math.max(0, Math.min(1, parseFloat(LS.get("iq_vol_bgm", "0.25")) || 0.25));
  let muted  = LS.get("iq_muted", "0") === "1";

  let actx = null;
  const decoded = {};
  const decoding = {};
  let bgmEl = null;
  let bgmMode = null;

  function ensureCtx() {
    if (!actx) {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (AC) actx = new AC();
    }
    if (actx && actx.state === "suspended") {
      actx.resume().catch(() => {});
    }
    return actx;
  }

  function b64ToBuf(dataUrl) {
    const raw = atob(dataUrl.split(",")[1]);
    const buf = new Uint8Array(raw.length);
    for (let i = 0; i < raw.length; i++) buf[i] = raw.charCodeAt(i);
    return buf.buffer;
  }

  function playViaHtmlAudio(kind, vol) {
    try {
      const a = new Audio(DATA[kind]);
      a.volume = vol;
      a.play().catch(() => {});
      return true;
    } catch (e) { return false; }
  }

  function playBuffer(buf, vol) {
    try {
      const ctx = ensureCtx();
      if (!ctx) return false;
      const src = ctx.createBufferSource();
      const gain = ctx.createGain();
      src.buffer = buf;
      gain.gain.value = vol;
      src.connect(gain);
      gain.connect(ctx.destination);
      src.start(0);
      return true;
    } catch (e) { return false; }
  }

  function decodeKind(kind) {
    if (decoded[kind]) return Promise.resolve(decoded[kind]);
    if (decoding[kind]) return decoding[kind];
    const ctx = ensureCtx();
    if (!ctx || !DATA[kind]) return Promise.resolve(null);
    decoding[kind] = ctx.decodeAudioData(b64ToBuf(DATA[kind]))
      .then(buf => { decoded[kind] = buf; delete decoding[kind]; return buf; })
      .catch(() => { delete decoding[kind]; return null; });
    return decoding[kind];
  }

  function play(kind) {
    if (!DATA[kind]) return false;
    if (muted || sfxVol <= 0.001) return true;
    if (decoded[kind]) return playBuffer(decoded[kind], sfxVol);
    // Start async decode for low-latency subsequent plays; play immediately on first hit
    decodeKind(kind).then(buf => { if (buf) playBuffer(buf, sfxVol); else playViaHtmlAudio(kind, sfxVol); });
    return true;
  }

  function syncBgmVol() {
    if (!bgmEl) return;
    bgmEl.volume = muted ? 0 : bgmVol;
    bgmEl.muted = muted || bgmVol <= 0.001;
  }

  function bgm(mode, basePath) {
    if (!mode || !TRACKS[mode]) { stopBgm(); return false; }
    const url = (basePath || "") + TRACKS[mode];
    if (bgmMode === mode && bgmEl) {
      syncBgmVol();
      if (!muted && bgmVol > 0.001 && bgmEl.paused) bgmEl.play().catch(() => {});
      return true;
    }
    stopBgm();
    bgmMode = mode;
    bgmEl = new Audio(url);
    bgmEl.loop = true;
    bgmEl.preload = "auto";
    syncBgmVol();
    if (!muted && bgmVol > 0.001) bgmEl.play().catch(() => {});
    return true;
  }

  function stopBgm() {
    if (bgmEl) {
      try { bgmEl.pause(); bgmEl.currentTime = 0; } catch (e) {}
      bgmEl = null;
    }
    bgmMode = null;
  }

  function setSfxVol(v) {
    sfxVol = Math.max(0, Math.min(1, Number(v) || 0));
    LS.set("iq_vol_sfx", sfxVol.toFixed(2));
  }

  function setBgmVol(v) {
    bgmVol = Math.max(0, Math.min(1, Number(v) || 0));
    LS.set("iq_vol_bgm", bgmVol.toFixed(2));
    syncBgmVol();
    if (bgmEl && !muted && bgmVol > 0.001 && bgmEl.paused) bgmEl.play().catch(() => {});
  }

  function setMuted(b) {
    muted = !!b;
    LS.set("iq_muted", muted ? "1" : "0");
    syncBgmVol();
    if (bgmEl && !muted && bgmVol > 0.001 && bgmEl.paused) bgmEl.play().catch(() => {});
  }

  function preloadAll() {
    return Promise.all(Object.keys(DATA).map(k => decodeKind(k).then(b => [k, !!b])));
  }

  window.IQ_SND = {
    DATA,
    TRACKS,
    KINDS: Object.keys(DATA),
    play,
    bgm,
    stopBgm,
    setSfxVol,
    setBgmVol,
    setMuted,
    preloadAll,
    state: () => ({ sfxVol, bgmVol, muted, bgmMode })
  };
})();
'''


def main():
    sfx_data = {}
    raw_total = 0
    print("=== Packing 15 SFX into snd_ui.js ===")
    for kind, rel, desc in SFX_MAP:
        src = os.path.join(KENNEY_AUDIO, rel)
        assert os.path.exists(src), f"Missing Kenney SFX: {src}"
        raw = open(src, "rb").read()
        raw_total += len(raw)
        b64 = base64.b64encode(raw).decode("ascii")
        sfx_data[kind] = "data:audio/ogg;base64," + b64
        print(f"  {kind:6s} <- {rel:52s} ({len(raw)/1024:5.1f} KB)")

    tracks_dict = {mode: out_name for mode, out_name, _, _ in MUSIC_MAP}
    js_src = (
        PLAYER_JS
        .replace("__SFX_DATA_JSON__", json.dumps(sfx_data, separators=(",", ":")))
        .replace("__TRACKS_JSON__", json.dumps(tracks_dict, separators=(",", ":")))
    )
    out_js = os.path.join(ROOT, "snd_ui.js")
    with open(out_js, "w", encoding="utf-8") as fh:
        fh.write(js_src)
    print(f"Wrote {out_js}: {os.path.getsize(out_js)/1024:.1f} KB (raw OGG {raw_total/1024:.1f} KB)")

    print("=== Copying 4 music loops next to index.html ===")
    for mode, out_name, rel, desc in MUSIC_MAP:
        src = os.path.join(KENNEY_AUDIO, rel)
        assert os.path.exists(src), f"Missing Kenney Music: {src}"
        dst = os.path.join(ROOT, out_name)
        shutil.copyfile(src, dst)
        print(f"  {out_name:16s} <- {rel:36s} ({os.path.getsize(dst)/1024:5.1f} KB)")


if __name__ == "__main__":
    main()
