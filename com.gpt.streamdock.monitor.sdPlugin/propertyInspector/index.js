
"use strict";

const DEFAULT_SETTINGS = Object.freeze({
    interval: 60,
    max_credits: 1000,

    green: "#40DE80",
    yellow: "#FFC342",
    red: "#FF4141",
    blue: "#45A9FF",

    show_resets: true,
    click_action: "browser"
});

let settings = { ...DEFAULT_SETTINGS };

let websocket = null;
let context = null;

const fields = Object.keys(DEFAULT_SETTINGS);


function setStatus(message, type = "") {
    const status = document.getElementById("status");

    status.textContent = message;
    status.className = type;
}


function setEnabled(enabled) {
    document.getElementById(
        "settings"
    ).disabled = !enabled;
}


function sendMessage(event, payload) {
    if (
        !websocket ||
        websocket.readyState !== WebSocket.OPEN
    ) {
        setStatus("Not connected", "error");
        return false;
    }

    const message = {
        event: event,
        context: context
    };

    if (payload !== undefined) {
        message.payload = payload;
    }

    websocket.send(JSON.stringify(message));

    return true;
}


function renderSettings() {
    for (const key of fields) {
        const element = document.getElementById(key);

        if (element.type === "checkbox") {
            element.checked = settings[key];
        } else {
            element.value = settings[key];
        }
    }
}


function applySettings(payload) {
    settings = {
        ...DEFAULT_SETTINGS,
        ...(payload || {})
    };

    renderSettings();
}


function readSettings() {
    const result = { ...settings };

    for (const key of fields) {
        const element = document.getElementById(key);

        if (!element.checkValidity()) {
            element.reportValidity();

            throw new Error(
                `Invalid value: ${key}`
            );
        }

        if (element.type === "checkbox") {
            result[key] = element.checked;

        } else if (element.type === "number") {
            result[key] = Number(element.value);

            if (
                !Number.isInteger(result[key]) ||
                element.value.trim() === ""
            ) {
                throw new Error(
                    `Invalid number: ${key}`
                );
            }

        } else {
            result[key] = element.value;
        }
    }

    return result;
}


function saveSettings() {
    try {
        const updatedSettings = readSettings();

        if (
            sendMessage(
                "setSettings",
                updatedSettings
            )
        ) {
            settings = updatedSettings;

            setStatus(
                "Settings sent",
                "connected"
            );
        }

    } catch (error) {
        setStatus(error.message, "error");
    }
}


window.connectElgatoStreamDeckSocket = function (
    port,
    uuid,
    registerEvent,
    info,
    actionInfo
) {
    context = uuid;

    try {
        const action = JSON.parse(
            actionInfo || "{}"
        );

        applySettings(
            action.payload?.settings
        );

    } catch (error) {
        console.error(error);
        applySettings(DEFAULT_SETTINGS);
    }

    websocket = new WebSocket(
        `ws://127.0.0.1:${port}`
    );

    websocket.onopen = function () {
        websocket.send(JSON.stringify({
            event: registerEvent,
            uuid: uuid
        }));

        sendMessage("getSettings");

        setEnabled(true);

        setStatus("Connected", "connected");
    };

    websocket.onmessage = function (message) {
        try {
            const data = JSON.parse(message.data);

            if (
                data.event === "didReceiveSettings"
            ) {
                applySettings(
                    data.payload?.settings
                );

                setStatus(
                    "Settings received",
                    "connected"
                );
            }

        } catch (error) {
            console.error(error);

            setStatus(
                "Invalid settings response",
                "error"
            );
        }
    };

    websocket.onerror = function () {
        setEnabled(false);

        setStatus(
            "Connection error",
            "error"
        );
    };

    websocket.onclose = function () {
        setEnabled(false);

        setStatus(
            "Disconnected",
            "error"
        );
    };
};


for (const key of fields) {
    document.getElementById(key)
        .addEventListener(
            "change",
            saveSettings
        );
}


document.getElementById("reset_defaults")
    .addEventListener("click", function () {
        settings = { ...DEFAULT_SETTINGS };

        renderSettings();
        saveSettings();
    });


renderSettings();
