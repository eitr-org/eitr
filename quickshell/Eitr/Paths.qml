pragma Singleton
// Shared import for package shells and deliberate component overrides.
import QtQuick
import Quickshell

QtObject {
    readonly property string codeRoot: Quickshell.env("EITR_CODE_ROOT") || "/usr/share/eitr"
    readonly property string configRoot: {
        const configured = Quickshell.env("XDG_CONFIG_HOME");
        return configured && configured.startsWith("/") ? configured : Quickshell.env("HOME") + "/.config";
    }
    readonly property string stateRoot: {
        const configured = Quickshell.env("XDG_STATE_HOME");
        return configured && configured.startsWith("/") ? configured : Quickshell.env("HOME") + "/.local/state";
    }
    function code(relative) { return codeRoot + "/" + relative; }
    // A Python library module: the package installs distro/lib as lib/, a checkout keeps it in distro/lib.
    function library(name) { return codeRoot + (codeRoot === "/usr/share/eitr" ? "/lib/" : "/distro/lib/") + name; }
    function config(relative) { return configRoot + "/" + relative; }
    function state(relative) { return stateRoot + "/" + relative; }
    // A path inside the home folder as ~/...; anything else unchanged.
    function tilde(path) {
        const home = Quickshell.env("HOME") || "";
        const text = String(path || "");
        return home && (text === home || text.startsWith(home + "/")) ? "~" + text.slice(home.length) : text;
    }
    function settings(text) {
        const value = JSON.parse(text);
        if (!value || typeof value !== "object" || Array.isArray(value)
            || (value.version !== undefined && value.version !== 1))
            throw new Error("Unsupported EITR settings schema");
        return Object.assign({}, value, {version: 1});
    }
}
