const HOST_NAME = "com.mcpai.bridge";
let nativePort = null;

function forwardToPopup(message) {
  chrome.runtime.sendMessage({ type: "bridgeMessage", message }).catch(() => {});
}

function ensureNativePort() {
  if (nativePort) {
    return nativePort;
  }
  nativePort = chrome.runtime.connectNative(HOST_NAME);
  nativePort.onMessage.addListener(forwardToPopup);
  nativePort.onDisconnect.addListener(() => {
    const error = chrome.runtime.lastError;
    nativePort = null;
    forwardToPopup({
      type: "error",
      error: error
        ? error.message
        : "Native bridge disconnected. Reload the extension.",
    });
  });
  return nativePort;
}

chrome.runtime.onMessage.addListener((message) => {
  if (!message || typeof message !== "object") {
    return;
  }
  if (["ping", "chat", "approval"].includes(message.type)) {
    try {
      ensureNativePort().postMessage(message);
    } catch (error) {
      forwardToPopup({ type: "error", error: String(error) });
    }
  }
});
