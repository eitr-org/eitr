# Leiste und Arbeitsflächen

<!-- eitr-figure: bar-anatomy -->

Die volle Leiste. Das Eitr-Logo öffnet das Kontrollzentrum; danach folgen standardmäßig Übersicht, Arbeitsflächenmarkierungen, KI-Nutzung, Hardware und automatische Sperre. Datum und Uhrzeit bleiben mittig, die Medien davor und das Wetter dahinter. **Symbole anzeigen** blendet die Statussymbole rechts ein oder aus; die Benachrichtigungen stehen standardmäßig ganz am Ende.

Plugin-Elemente können nach der Leerlaufsperre, vor oder nach der Uhr oder in der Statusgruppe erscheinen. Wählen Sie die Position unter Einstellungen > Plugins > das Plugin > In der Leiste, oder ordnen Sie alle integrierten und Plugin-Symbole gemeinsam unter **Einstellungen > Desktopleiste > Symbole**. Dort spiegelt eine Live-Vorschau Änderungen sofort wider: Ziehen Sie ein beliebiges Symbol (oder fokussieren Sie einen Chip, drücken Sie die Leertaste oder Eingabetaste zum Aufnehmen, verschieben Sie ihn mit den Pfeiltasten innerhalb oder zwischen **Linke Seite**, **Vor der Uhr**, **Nach der Uhr** und **Rechte Seite**, und drücken Sie Eingabe oder Leertaste zum Ablegen oder Esc zum Abbrechen) und klicken Sie auf **Auf Standard zurücksetzen**, um das in `bar-settings.json` gespeicherte `iconOrder` zu löschen. Feste Leistenelemente (Eitr-Logo, Übersicht, Arbeitsflächen, Medienleiste, zentrierte Stecknadel, Aufnahmeanzeige und Uhr) bleiben verankert, Panels öffnen sich in jedem Layout und an jedem Rand auf der Seite passend zum aktuellen Bereich des Symbols, und neue Symbole erscheinen in ihrem Standardbereich, ohne bestehende Anpassungen zu verlieren. Ohne eigene Sortierung betragen die Grenzen vier nach der Leerlaufsperre, zwei auf jeder Seite der Uhr und acht im Statusbereich, in Platzierungsreihenfolge; weitere Elemente bleiben an ihrer gewählten Position verborgen. Centered und Dynamic zeigen sie im erweiterten Zustand; Tabs und Islands enthalten sie; Drop zeigt platzierte Plugin-Elemente in der Seitenleiste des Dashboards. Die Uhr bleibt in der Bildschirmmitte. World clock ist ein optionales offizielles Plugin und folgt dem 12-/24-Stundenformat der Leiste.

Weather ist ein offizielles integriertes Plugin und wird standardmäßig nach der Uhr installiert. Entfernen Sie es unter Eitr Store > Installiert > Plugins, um das Wetter überall auszublenden, auch auf Drops Startseite. Es bleibt nach Updates entfernt; unter Entdecken kann es ohne Download aus der Paketkopie erneut installiert werden. Die Stadtsuche gilt nur für die Sitzung.

KI-Nutzung und Hardware sind ebenfalls vorinstallierte integrierte Plugins. Beim Entfernen von KI-Nutzung verschwinden das Symbol, die Drop-Seite und der Tab „Nutzung“ in den KI-Assistenten-Einstellungen; die übrigen Assistentenfunktionen bleiben verfügbar. Hardware umfasst sowohl das Leistensymbol (samt Drops Leistungsseite) als auch das Desktop-Widget (kompakt oder detailliert); beim Entfernen verschwinden beide, während **In der Leiste anzeigen** in den Plugin-Details nur das Leistensymbol ausblendet und platzierte Desktop-Widgets aktiv lässt. Eine Neuinstallation ist offline im Store möglich.

In den Nutzungslimits zeigen ↗, → und ↘ das Tempo im Vergleich zu einer gleichmäßigen Nutzung. Bei höherem Tempo wird geschätzt, wann das Limit erreicht wird. Dafür müssen Fensterdauer und Rücksetzzeit bekannt und mindestens 5 % des Fensters verstrichen sein.

**Einstellungen > Desktop > Fenster > Fensterlayout** — Kacheln · Scrollen · [Fenstermodus](handbook:windowed)

Monitore bietet zwei Optionen. Arbeitsflächenanzahl und Immer anzeigen verwenden Auswahllisten; Immer anzeigen bietet 2 bis zur aktuellen Anzahl an. Beschreibungen unter den Einstellungen erklären ihre Wirkung, auch für das gewählte Fensterlayout und die Scrolloptionen.

## Aktualisierungen

Das Updatesymbol vor Benachrichtigungen prüft kurz nach der Anmeldung und alle sechs Stunden. Klicken startet die Systemaktualisierung, Rechtsklick prüft erneut. Nach erfolgreicher Systemaktualisierung gilt es bis zur nächsten Prüfung als aktuell, ohne sofort erneut zu prüfen. Offline oder bei Fehlern wird ein nicht verfügbarer Zustand angezeigt, niemals fälschlich „aktuell“. Die Prüfung verwendet eine private Paketdatenbank und aktualisiert keine Pakete.

## Das Leistenlayout ändern

- Doppelklicke mit links auf **leere Leistenfläche**, um Designfarbe → Unschärfe → Klar → Website zu durchlaufen; Neuinstallationen beginnen mit Designfarbe. Website verwendet die Farben der Eitr-Website, hell oder dunkel passend zum Thema. Klar lässt hinter der Leiste nur das Hintergrundbild. Unschärfe und Klar prüfen das Hintergrundbild hinter der Leiste und wechseln Text und Symbole der Leiste zur Gegenfarbe des Themas, wo dessen Textfarbe schwer lesbar wäre (ein helles Bild bei einem dunklen Thema). Panels behalten die Farben des Themas.
- Ein rechter Doppelklick auf leere Fläche wechselt Voll → Zentriert → Laschen → Inseln → Dynamisch → Tropfen → Voll.
- Ziehe leere Fläche nach oben, unten, links oder rechts, um die Leiste zu verschieben. Links und rechts ist die Leiste so schmal wie oben und unten: Die Uhr zeigt Stunde über Minuten mit einem Kalendersymbol, das Wetter nur sein Symbol; Datum und Temperatur erscheinen beim Darüberfahren.
- **Uhr** unter Einstellungen > Desktopleiste zeigt die Zeit im 12-Stunden-Format mit AM/PM (Standard) oder im 24-Stunden-Format, an jedem Leistenrand.
- Dieselben Einstellungen findest du unter **Einstellungen > Desktopleiste**, in den Reitern Layout, Aussehen, Symbole und Verhalten.
- **Bildschirme** (Anzeigen auf) zeigt die Leiste standardmäßig nur auf dem Hauptbildschirm oder auf allen Bildschirmen. Bei mehreren Leisten markiert jede die Arbeitsfläche ihres Bildschirms; Kürzel wie SUPER + I öffnen auf dem gerade genutzten Bildschirm, Benachrichtigungen erscheinen nur auf dem Hauptbildschirm. Wähle diesen im Bildschirm-Panel.

<!-- eitr-figure: bar-layouts -->

Die sechs Layouts in der Reihenfolge, in der ein rechter Doppelklick sie durchläuft. In Ruhe zeigt Zentriert nur die Uhr, Dynamisch drei kleine Inseln und Tropfen eine einzelne Uhrzeit-Fläche; Zentriert und Dynamisch klappen beim Darüberfahren auf.

Wähle ein Layout unter Einstellungen > Desktopleiste. Alle sechs funktionieren an jedem Bildschirmrand.

| Layout | Verhalten |
| :--- | :--- |
| Vollständig | Vollständig hält die ganze Leiste am Rand. Panels schließen daran an. |
| Zentriert | Zentriert zeigt bis zum Darüberfahren nur die Uhr. Die Stecknadel oder Ausgeklappt lassen unter Einstellungen > Desktopleiste (auch in Walker) hält die Leiste offen; Panels schweben daneben. |
| Laschen | Laschen verbindet drei Tabs mit einem dünnen Streifen. Das Wetter bleibt sichtbar. |
| Inseln | Inseln gibt jeder Gruppe eine eigene Fläche. Ein Panel erweitert seine Insel und schiebt Nachbargruppen beiseite. |
| Dynamisch | Dynamisch beginnt mit drei Inseln: Logo, Uhr sowie Netzwerk/Akku, dazu eine Medieninsel zwischen Logo und Uhr, während etwas läuft. Darüberfahren erweitert eine; ein Panel wächst direkt aus ihr. |
| Tropfen | Tropfen zeigt nur die Uhrzeit in einer Fläche in der Mitte des Rands. Ein Klick lässt daraus sein Dashboard wachsen; ein Rechtsklick öffnet direkt die Schnelleinstellungen. Mit automatischem Ausblenden bleibt nichts auf dem Bildschirm, bis ein Tropfen aus dem Rand fällt und zur Fläche anschwillt. |

Unter Einstellungen > Desktopleiste > Verhalten und in Walkers Desktopleistenmenü ist **Symbole einklappen** standardmäßig aktiviert. In Vollständig, aufgeklapptem Zentriert, Laschen und Inseln sind die rechten Statussymbole zunächst eingeklappt. Der Pfeil blendet sie ein oder aus. Benachrichtigungsglocke und Akku bleiben sichtbar, wenn verfügbar. Bei ausgeschalteter Einstellung bleiben alle verfügbaren Statussymbole sichtbar und der Pfeil entfällt.

Beim Überfahren der Uhr in Dynamisch erscheinen das vollständige Datum, im 12-Stunden-Format AM/PM und das verfügbare Wetter entlang der Leiste. Die Uhrzeit bleibt mittig.

Beim Überfahren der sichtbaren Uhrpille in Tropfen öffnet sich eine Karte mit Uhrzeit, vollständigem Datum, lokaler Woche, Punkten für Termine und verfügbarem Wetter. Beim Verlassen schließt sie nach einer kurzen Verzögerung. Ein Klick auf die Pille oder Karte öffnet das Dashboard, ein Rechtsklick die Schnellsteuerung und ein Klick auf das Wetter die Vorhersage im Dashboard.

Bei einer oberen oder unteren Leiste im Layout Tropfen öffnen sich die Karussells für Designs und Hintergrundbilder als kompakter Streifen aus der Uhrpille, mit Filtern im Kopf, einer Vorschauzeile und dem ausgewählten Namen darunter. Beim automatischen Ausblenden erscheint zuerst die Pille und zieht sich nach dem Schließen zurück. Andere Layouts, seitliche Leisten und Bildschirme ohne Leiste verwenden die Desktop-Einblendung.

**Leistenmomente** ist unter Einstellungen > Desktopleiste > Verhalten und Walker > Einstellungen > Desktop > Desktopleiste standardmäßig eingeschaltet. In allen Layouts zeigt es kurz Benachrichtigungs- und Bildschirmfotovorschauen, Änderungen von Lautstärke, Mikrofon und Helligkeit (über die Tasten oder die Regler der Panels), Titelwechsel, Wechsel der Audioausgabe, Bluetooth-Verbindungen und -Trennungen sowie Tastaturwechsel. Momente ersetzen den Uhrtext in der Bildschirmmitte; Voll und Laschen lassen Nachbarn unverändert und kürzen langen Text. Zentriert vergrößert im eingeklappten Zustand nur die Uhrfläche, Inseln die Uhrinsel und Tropfen seine zentrierte Zeitfläche. Musiktitel ersetzen eine sichtbare Medienleiste, sonst die Uhr; Dynamisch behält seine Medieninsel und sein Inselverhalten. Kritische Vorschauen bleiben bis zum Schließen ihres Popups und treten nur zurück, solange ein gerade geänderter Pegel erscheint; ein Klick öffnet die Mitteilungen. Unter dem Zeiger bleibt der aktuelle Moment erhalten. Neue Momente warten beim Darüberfahren oder bei geöffnetem Panel, außer Pegeln, die neben dem offenen Panel erscheinen (in Tropfen warten sie, weil die Fläche zum Panel wird). Wartende Momente verfallen nach sechs Sekunden. Focus zeigt keine Momente. Seitliche Leisten zeigen nur Symbole und Pegel. Bei ausgeschalteten Leistenmomenten oder aktivem Focus erscheinen separate Lautstärke-, Mikrofon- und Helligkeitsanzeigen.

**Inselstil** (Einstellungen > Desktopleiste > Anordnung oder Walker > Einstellungen > Desktop > Desktopleiste > Inselstil) legt fest, wie Inseln, Dynamisch und Tropfen auf den Bildschirmrand treffen: Schwebend hält die Pillen einen halben Außenabstand vom Rand entfernt; Angedockt setzt sie direkt an den Rand, auf der Randseite eckig und mit geraden Seiten, und ihre Panels wachsen ebenfalls aus dem Rand. **Seitenstil** legt fest, wie Laschen und Zentriert auf den Rand treffen: 45°-Schrägen oder gerade Seiten (mit geraden Seiten entfällt bei Laschen auch der dünne Streifen zwischen den Laschen).

## Das Dashboard von Tropfen

Ein Klick auf die Uhrzeit-Fläche von Tropfen lässt die Fläche selbst zu einem Dashboard wachsen. Ziehe eine Seite zur Seite (rechts vorwärts, links zurück, beides im Kreis) oder nutze die Pfeiltasten oder horizontales Scrollen. Esc oder ein Klick daneben schließt es. Nichts darin öffnet ein anderes Panel: Details öffnen sich an Ort und Stelle mit einem Zurück-Pfeil.

Die Seitenleiste in der Karte führt direkt zu jeder verfügbaren Seite; die ausgewählte Kapsel nutzt die Akzentfarbe. Unter den Seiten zeigt dieselbe Leiste die platzierten Plugin-Elemente außer dem Wetter, das die erste Seite schon zeigt (bei eigener Anordnung in der festgelegten Bereichsreihenfolge, sonst in Platzierungsreihenfolge), mit ihren eigenen Symbolen und Kurzinfos. Ein Klick auf ein Element mit Panel öffnet es hier; Zurück führt wieder zum Dashboard. Bei Leisten oben oder unten liegen die Reihen links/rechts, bei seitlichen Leisten darüber/darunter. Lücken lassen Klicks durch. Lange Reihen lassen sich scrollen; die Kapseln gleiten nach dem Öffnen heraus und beim Schließen zurück, bei reduzierter Bewegung sofort.

| Seite | Inhalt |
| :--- | :--- |
| Kalender und Wetter | Das Wetter neben dem Monat. Ein Klick aufs Wetter zeigt die ganze Vorhersage und eine Ortssuche; ein Klick auf einen Tag zeigt seine Termine und ein Feld für eine Erinnerung an diesem Tag. |
| Medien | Das Cover, umgeben von Balken im Takt der Musik, der Song, sein Text, die Steuerung und ein Fortschrittsbalken. Nur während etwas läuft. Ein Livestream, etwa ein Radiosender, zeigt Live statt des Fortschrittsbalkens, Stopp statt Pause und keinen Text. |
| OBS | Aufnahme- und Streamstatus mit Pause, Stopp und Live gehen, einer Kapitelmarke, dem Aufnahmeordner und OBS selbst. Solange OBS offen ist. |
| Schnelleinstellungen | Die Seite Allgemein der Steuerzentrale: WiFi, Bluetooth, Ton und Mikrofon öffnen sich direkt hier, Schnellaktionen, Lautstärke und Helligkeit. |
| Bildschirm | Das Bildschirm-Panel der Leiste: Helligkeit, Ihre Bildschirme, Nachtlicht und Energieprofil. |
| Streaming | Das Streaming-Panel der Leiste, um diesen PC mit Moonlight-Geräten zu teilen. Erscheint, sobald die Freigabe eingerichtet ist. |
| Assistent | Der Assistenten-Chat der Steuerzentrale, sobald ein Assistent eingerichtet ist. |
| Plugins | Die Seite Plugins der Steuerzentrale: installierte Plugins und ihre Einstellungen. |
| Leistung, KI-Nutzung und Benachrichtigungen | Die Panels Hardware und KI-Nutzung der Leiste, direkt hier; die Benachrichtigungsliste. |

In jedem Layout zeigt die Uhr neben sich, was gerade passiert, dort, wo der Aufnahmepunkt sitzt: eine Kalendermarke, wenn ein Termin in weniger als zehn Minuten beginnt (Klick öffnet die Pläne dieses Tages), und einen Ring, während ein Timer, eine Fokusphase oder die Stoppuhr läuft (Klick öffnet die Uhr auf dieser Seite). Eine neue Benachrichtigung lässt die Glocke der Leiste zweimal klingeln; wo die Glocke ausgeblendet ist (Zentriert im eingeklappten Zustand, Dynamisch in Ruhe), gleitet stattdessen eine Glocke neben der Uhr heraus. Ein Laptop-Akku ersetzt die Uhrzeit bei den niedrigen und kritischen Warnstufen (Standard 10 % und 5 %) kurz durch seinen Prozentwert in Rot; wo die Arbeitsflächen ausgeblendet sind, gilt das auch für die Nummer der Arbeitsfläche, zu der du wechselst.

Um die Uhrzeit zeigt die Fläche von Tropfen, was gerade passiert, und macht nur dort Platz, wo nötig. Vor der Uhrzeit: ein roter Punkt während einer Aufnahme, eine Kalendermarke, wenn ein Termin in weniger als zehn Minuten beginnt, ein Ring, während ein Timer, eine Fokusphase oder die Stoppuhr läuft (Klick öffnet die Uhr), ein drehender Pfeil, während die Leiste nach Updates sucht, und das Update-Zeichen, solange deren Benachrichtigung zu sehen ist (Klick startet die Systemaktualisierung), und eine Note, während Musik läuft (Klick öffnet Medien). Danach: eine Glocke, die bei einer neuen Benachrichtigung zweimal klingelt (Klick öffnet die Liste). Ein Wechsel der Arbeitsfläche ersetzt die Uhrzeit kurz durch ihre Nummer; ein Laptop-Akku tut das in Rot bei den niedrigen und kritischen Warnstufen (Standard 10 % und 5 %). Ziehe die Note nach rechts, um die Fläche in eine Zeile Songtext zu verwandeln; ziehen in eine Richtung, Pause oder Stopp macht es rückgängig.

**Online-Songtexte** (Einstellungen > Desktopleiste > Verhalten oder Walker > Einstellungen > Desktop > Desktopleiste > Online-Songtexte) ist standardmäßig aus. Eingeschaltet suchen das Medien-Panel in jedem Layout, Tropfen und die Songtextzeile der Leiste den laufenden Song bei LRCLIB (lrclib.net) und senden dafür Titel, Künstler, Album und Länge. Songtexte, die ein Player selbst sendet, haben immer Vorrang.

## Arbeitsflächen

Unter Einstellungen > Fenster > Arbeitsflächen (auch Walker > Einstellungen > Desktop > Fenster > Arbeitsflächen) stehen **Monitore**, **Anzahl der Arbeitsflächen** (5–10, Standard 10) und **Immer anzeigen** (2 bis zur Anzahl, Standard 5). **Gemeinsame Nummern** gibt jedem Monitor eigene Arbeitsflächen 1…N: SUPER+k wechselt alle Monitore gemeinsam; SUPER+Umschalt+k verschiebt das Fenster auf seinem Monitor, und alle Monitore wechseln mit zu dieser Nummer. **Auf Monitore aufteilen** verteilt N gleichmäßig, den Hauptmonitor zuerst und mit dem ersten Rest; weitere Monitore folgen von links nach rechts, dann nach Name. SUPER+k fokussiert den zuständigen Monitor. Tasten über N bleiben ohne Wirkung. Die Mindestanzeige gilt relativ zum Bereich jedes Monitors; höhere Markierungen erscheinen bis zur aktuellen oder höchsten belegten Arbeitsfläche und verschwinden wieder. Anschließen, Entfernen oder Ändern des Hauptmonitors berechnet die Zuordnung neu; Fenster bleiben auf ihrem Monitor bei der nächsten gültigen Nummer. Bei einem Monitor verhalten sich beide Modi gleich.

Ein Rechtsklick auf eine Markierung bietet Punkte, Glyphe, Zahlen oder Runen mit Live-Beispielen. Runen ist Standard und stellt 1 bis 10 durch die ersten zehn Runen des älteren Futhark dar (ᚠ ᚢ ᚦ ᚨ ᚱ ᚲ ᚷ ᚹ ᚺ ᚾ). Die aktive Markierung zeigt das Zeichen in der Akzentfarbe ohne gefüllten Hintergrund. Alle vier Optionen passen an jedem Leistenrand ohne Scrollen in das Menü.

**SUPER + 1–9/0** wechselt die Arbeitsfläche; **SUPER + Shift + 1–9/0** verschiebt ein Fenster. **SUPER + Tab** öffnet die Übersicht. Klicke eine Vorschau oder verwende Pfeile und Enter; 1–9/0 wechselt direkt. Nur belegte nummerierte Arbeitsflächen erscheinen, ihre Vorschauen bleiben im Arbeitsspeicher. Escape oder ein Klick außerhalb schließt die Übersicht.

**SUPER + S** schaltet die spezielle Arbeitsfläche um, unabhängig von der Übersicht. **SUPER + Shift + Space** schaltet das automatische Ausblenden der Leiste ein oder aus; wurde die Leiste im Kontrollzentrum ausgeblendet, holt es sie zuerst zurück. Benachrichtigungen funktionieren weiter.

Mausgesten für Hintergrundbilder und Themen auf leerem Desktop stehen unter **Lernen > Mausgesten**. Verwende im Zweifel die Tastenkürzel der Karussells.

Audio/Mikro öffnet ein gemeinsames Panel mit getrennten Bereichen für Audioausgabe und Mikrofon. Streaming steht direkt vor OBS. Ein Schalter im Kopfbereich startet die Freigabe, darunter folgen Details, und Einrichtungs- oder Diagnoseaktionen liegen im Menü „…“. Symbolschaltflächen zeigen ihren Hintergrund beim Darüberfahren; Panels aktualisieren sich beim Öffnen selbst, ein Aktualisierungssymbol dreht sich nur während des Ladens, und Tooltips erscheinen am Mauszeiger. Schalter und eingebettete Aktionsschaltflächen verwenden gemeinsame kompakte Größen.

**Musikvisualisierer** öffnet cava in den Theme-Farben. Klicke mit der rechten Maustaste auf den Equalizer oder die Musiknote in Drop und wähle **Musikvisualisierer**. **q** oder **Esc** schließt ihn. Falls cava fehlt, installiert Eitr es zuerst.

**Automatisch ausblenden** unter Einstellungen > Desktopleiste zieht die Leiste nach einer kurzen Verzögerung ein, wenn du den Zeiger wegbewegst. Bewege ihn an den Bildschirmrand, um sie einzublenden. Das funktioniert an allen vier Rändern mit den Layouts Voll, Zentriert, Laschen, Inseln, Dynamisch und Tropfen; bei Tropfen fällt ein Tropfen in Leistenfarbe aus dem Rand und schwillt zur Uhrzeit-Fläche an. Eine neue Benachrichtigung holt die Leiste hervor, bis ihr Popup schließt. Offene Panels und Menüs sowie das Verschieben der Leiste halten sie sichtbar; danach blendet sie sich wieder aus.

Solange Automatisch ausblenden aktiv ist, reserviert die Leiste keinen Platz für Fenster: Sie gleitet über die Fenster, statt sie zu verschieben. Die Einstellung wird unabhängig von der Stecknadel des zentrierten Layouts gespeichert und ist bei Neuinstallationen ausgeschaltet.

**Bewegung reduzieren** unter Einstellungen > Desktopleiste zeigt das Öffnen und Schließen von Panels, die Übersicht, Benachrichtigungsübergänge und dekorative Leistenanimationen sofort. Die Option ist standardmäßig aus und wird in `bar-settings.json` gespeichert. Zeitgeber für Datenaktualisierung, Benachrichtigungen und automatisches Ausblenden behalten ihr normales Verhalten.

Ein Rechtsklick auf den Equalizer zeigt eine Vorschau von **Balken** (zehn Balken, Standard), **Linie** (eine sanfte Welle), **Gespiegelt** (symmetrische Balken um die Mittellinie) und **Punkte** (sieben Punkte, die sich zur Musik bewegen). Wähle Schmal, Mittel (Standard) oder Breit für weniger oder mehr Balken bei gleicher Höhe. Die gleichen Optionen findest du unter Einstellungen > Desktopleiste > Aussehen. Beide Einstellungen werden in `bar-settings.json` gespeichert. Drop behält die Musiknote. Der Equalizer bleibt bei der Wiedergabe gleich groß und dreht sich an den Seitenrändern. Zeige darauf für den Songtitel, klicke für Details oder ziehe ihn nach links für den Songtext. Ziehe die Textzeile in eine beliebige Richtung, um zurückzukehren. Bewegung reduzieren hält die Vorschau an, die Live-Pegel bleiben aktiv. Während die Wiedergabe pausiert, zeichnet er nichts, behält aber seinen Platz, damit die Bedienelemente daneben nicht springen.

Die zentrierte Leiste schließt mit geraden Bildschirmkanten und denselben sanft abgerundeten 45°-Schrägen wie die Tabs auf beiden Seiten an den Bildschirmrand an. Die Schrägen drehen sich an allen vier Rändern mit und ignorieren die Eckeneinstellung; die abgesetzten Panels folgen dieser Einstellung weiterhin.

## Anwendungsdock

Berühren Sie den Bildschirmrand gegenüber der Leiste, um das Dock einzublenden. Es entfaltet sich aus diesem Rand, mit geraden Seiten, die auf den Rand treffen, über den Fenstern, ohne deren Größe zu ändern, und verschwindet 350 ms nach Verlassen durch den Zeiger mit einer 320-ms-Animation (sofort bei reduzierter Bewegung). Es erscheint auf dem Hauptbildschirm oder auf allen Bildschirmen, wenn die Leiste überall angezeigt wird. Über einem Vollbildfenster wird es nie eingeblendet.

Offene Anwendungen werden nach Klasse in der Hyprland-Fensterreihenfolge gruppiert. Die Symbolplätze sind 36 px groß, mit 6 px Abstand; verwendet wird das Anwendungssymbol oder ein Ersatzzeichen; Eitrs eigene Aufgaben- und Menüterminals teilen sich ein Eitr-Logo. Punkte darunter zählen die Fenster (bis zu drei) und werden blasser, wenn keines auf dem aktuellen Arbeitsbereich dieses Bildschirms liegt.

Beim Darüberfahren über angeheftete geschlossene Anwendungen erscheint deren Name; bei Anwendungen mit geöffneten Fenstern öffnet sich daneben eine Karte mit einer Live-Vorschau pro Fenster und seinem Titel darunter. Ein Klick auf eine Vorschau fokussiert das Fenster, ein Mittelklick schließt es. Vorschauen erfassen nur, solange die Karte geöffnet ist; Symbole nahe dem Zeiger wachsen, das nächste am stärksten, und das Dock wird länger, damit sie darin bleiben, außer wenn **Bewegung reduzieren** aktiv ist. Ein Klick auf ein Dock-Symbol aktiviert das zuletzt verwendete Fenster und wechselt bei Bedarf den Arbeitsbereich; ein weiterer Klick springt zum nächsten Fenster der Anwendung.

Ein Mittelklick auf ein Dock-Symbol schließt das zuletzt verwendete Fenster. Lange Listen lassen sich entlang des Docks scrollen. Dock und Vorschaukarte folgen Unschärfe/Themenfarbe, der Eckeneinstellung und **Bewegung reduzieren**, und die Karte bleibt innerhalb des Bildschirms.

**Dock** unter **Einstellungen > Desktopleiste** schaltet es ein oder aus. **Dock-Vorschauen** auf demselben Tab schaltet Live-Fenstervorschauen ein oder aus (standardmäßig ein; ausgeschaltet zeigt die Karte nur Fenstertitel). Die Einstellungen `dock` und `dockPreviews` in `bar-settings.json` sind standardmäßig `"yes"`. Es gibt kein Tastenkürzel für das Dock.

[Fenstermodus](handbook:windowed) — SUPER + Ctrl + M minimiert das Fenster. Klicke auf das Dock-Symbol oder die Vorschau, um zur ursprünglichen Arbeitsfläche zurückzukehren. Das Dock bleibt aktiv, solange eine Arbeitsfläche den Fenstermodus nutzt. Es lässt sich unabhängig von der Leiste automatisch ausblenden.

Angeheftete Anwendungen bleiben auch ohne Fenster vollständig sichtbar und zeigen dann keine Punkte. Ein Klick startet sie in einem eigenen Anwendungs-Scope. Ein Rechtsklick bietet Im Dock behalten / Aus Dock entfernen, Neues Fenster (bei vorhandenem Desktop-Eintrag) und Schließen oder Alle Fenster schließen. Escape oder ein Klick außerhalb schließt das Menü. Anwendungen ohne Desktop-Eintrag lassen sich nicht anheften.

Ziehen Sie Symbole entlang des Docks, um angeheftete Anwendungen zu sortieren. Ziehen Sie eine laufende Anwendung in den angehefteten Bereich, um sie dort zu behalten, oder eine angeheftete Anwendung aus diesem Bereich, um sie zu lösen. Andere Symbole machen mit einer kurzen Animation Platz (sofort bei reduzierter Bewegung); nicht angeheftete Anwendungen behalten die Hyprland-Fensterreihenfolge. Eine dünne Trennlinie erscheint nur, wenn beide Bereiche Anwendungen enthalten. Während Menüs und Ziehvorgängen bleibt das Dock sichtbar.

Die IDs der Desktop-Einträge werden geordnet und atomar in der lokalen Datei `quickshell/desktop-bar/dock-pins.json` unter `$XDG_CONFIG_HOME` (normalerweise `~/.config`) gespeichert. Neue Installationen haben keine angehefteten Anwendungen. Fenster werden anhand von Desktop-IDs, StartupWMClass und Anwendungsklassen zugeordnet.

Die Unschärfestärke gilt auch für Terminals. Wählen Sie Sanft, Mittel (Standard) oder Stark unter Desktop-Leiste in Walker oder in den Einstellungen (SUPER + ,). Siehe [Terminal und Editoren](handbook:terminal) für die globale Einschränkung und persönliche Einstellungen.

Einstellungen > Desktop-Leiste enthält Arbeitsbereichsmarkierungen (Punkte, Symbol, Zahlen und Runen). Fenster behält Fenstereffekte und Abstände.
