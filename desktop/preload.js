/* Каже грі, що вона в програмі для Windows: saveFile() тоді зберігає файли напряму, а результати мають джерело «програма». */
require("electron").contextBridge.exposeInMainWorld("IQ_DESKTOP", true);
