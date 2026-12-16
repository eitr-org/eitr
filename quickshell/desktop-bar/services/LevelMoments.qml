pragma Singleton
import ".."
import QtQuick

// Panel sliders report level changes here; each bar's moment queue registers itself. While any bar
// accepts moments the change shows there, otherwise the caller falls back to the on-screen OSD.
QtObject {
    id: levels
    property var owners: []
    readonly property bool onBar: owners.some(owner => owner.accepting)
    function register(owner) { if (owners.indexOf(owner) === -1) owners = owners.concat([owner]); }
    function unregister(owner) { owners = owners.filter(entry => entry !== owner); }
    // Returns false when no bar takes it, so the caller shows its OSD instead.
    function show(payload) {
        if (!onBar) return false;
        owners.forEach(owner => owner.submit(payload));
        return true;
    }
}
