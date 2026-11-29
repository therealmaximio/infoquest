/* ІнфоКвест для Windows: вікно Electron відкриває index.html з цього ж репозиторію.
   Electron 22 — остання версія, що працює на Windows 7/8/8.1, тому програма запускається і на старих шкільних ПК. */
const { app, BrowserWindow, Menu, shell } = require("electron");
const path = require("path");
const fs = require("fs");

app.setName("ІнфоКвест");
const lock = app.requestSingleInstanceLock();
let win = null;

function create() {
  win = new BrowserWindow({
    width: 1280, height: 800, minWidth: 900, minHeight: 600, show: false,
    title: "ІнфоКвест", backgroundColor: "#131927", autoHideMenuBar: true,
    icon: path.join(__dirname, "build", "icon.png"),
    webPreferences: { contextIsolation: true, nodeIntegration: false, sandbox: true, spellcheck: false, preload: path.join(__dirname, "preload.js") }
  });
  /* saveFile() у грі завантажує файл; кладемо його в Документи\ІнфоКвест і відкриваємо (крім .py/.zip — про них гра каже «збережено»).
     shortcut: файл з тим самим ім'ям перезаписується, upgrade — якщо учні скаржитимуться на втрачені копії */
  win.webContents.session.on("will-download", (e, item) => {
    const dir = path.join(app.getPath("documents"), "ІнфоКвест"), file = path.join(dir, item.getFilename());
    fs.mkdirSync(dir, { recursive: true }); item.setSavePath(file);
    item.once("done", (ev, state) => { if (state === "completed" && !/\.(py|zip)$/i.test(file)) shell.openPath(file); });
  });
  Menu.setApplicationMenu(null);
  win.once("ready-to-show", () => win.show());
  win.on("page-title-updated", e => e.preventDefault());
  win.webContents.on("before-input-event", (e, input) => {
    if (input.type === "keyDown" && input.key === "F11") { e.preventDefault(); win.setFullScreen(!win.isFullScreen()); }
  });
  const external = url => /^https?:/i.test(url);
  win.webContents.setWindowOpenHandler(({ url }) => { if (external(url)) shell.openExternal(url); return { action: "deny" }; });
  win.webContents.on("will-navigate", (e, url) => { if (external(url)) { e.preventDefault(); shell.openExternal(url); } });
  win.loadFile(path.join(__dirname, "index.html"));
  win.on("closed", () => { win = null; });
}

if (!lock) app.quit();
else {
  app.on("second-instance", () => { if (win) { if (win.isMinimized()) win.restore(); win.focus(); } });
  app.whenReady().then(create);
  app.on("window-all-closed", () => app.quit());
}
