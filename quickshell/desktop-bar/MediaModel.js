.pragma library

// A live stream (a radio station) can neither seek nor pause: its main control is Stop, it
// has no progress or length to show and no song to look lyrics up for.
function isLive(player) { return !!player && !player.canSeek && !player.canPause; }
function canPlayControl(player) { return !!player && player.canControl && (isLive(player) || player.canTogglePlaying); }
function playControl(player) { if (isLive(player)) player.stop(); else player.togglePlaying(); }
function playGlyph(player, playing) { return isLive(player) ? "\u{F04DB}" : playing ? "\u{F03E4}" : "\u{F040A}"; }

function duration(player) {
    return player && !isLive(player) && player.lengthSupported ? Math.max(0, player.length) : 0;
}

function timeLabel(seconds) {
    const value = Math.max(0, Math.floor(seconds || 0));
    const hours = Math.floor(value / 3600);
    const clock = String(Math.floor(value / 60) % 60).padStart(2, "0") + ":" + String(value % 60).padStart(2, "0");
    return hours ? hours + ":" + clock : clock;
}

function isMeeting(player) {
    var identity = [player.identity, player.desktopEntry, player.dbusName].join(" ").toLowerCase();
    if (/\b(zoom|teams|skype|webex|jitsi)\b|google.?meet/.test(identity)) return true;
    var metadata = player.metadata || {};
    var url = String(metadata["xesam:url"] || metadata.url || "").toLowerCase();
    var host = /^https?:\/\/([^/?#]+)/.exec(url);
    if (host && /^(meet\.google\.com|([\w-]+\.)?(zoom\.us|zoom\.com|webex\.com)|teams\.(microsoft\.com|live\.com|cloud\.microsoft)|meet\.jit\.si)(:\d+)?$/.test(host[1])) return true;
    return /\b(google meet|zoom meeting|microsoft teams|webex meeting)\b/i.test(String(player.trackTitle || ""));
}

function eligible(player) {
    return !String(player.dbusName || "").startsWith("org.mpris.MediaPlayer2.playerctld")
        && !isMeeting(player) && !!(player.trackTitle || player.trackArtist || player.isPlaying);
}
