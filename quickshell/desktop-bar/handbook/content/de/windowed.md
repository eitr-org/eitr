# Fenstermodus

![Fenstermodus](assets/windowed.png)

**Einstellungen > Desktop > Fenster > Fensterlayout > Fenstermodus**

Wähle die Nummern der Arbeitsflächen, die gekachelt bleiben sollen. Kacheln oder Scrollen beendet den Fenstermodus auf allen Arbeitsflächen. Ist er nur auf einzelnen Arbeitsflächen aktiv, stehen deren Nummern unter der Layoutauswahl. Öffne in Walker „Optionen für den Fenstermodus“ für dieselben Einstellungen.

SUPER + Ctrl + Shift + W schaltet die aktuelle Arbeitsfläche um. Focus hat vorübergehend Vorrang.

Ziehe am Rand, um die Größe eines schwebenden oder gekachelten Fensters zu ändern. Ziehe ein Fenster an der Titelleiste. Mit SUPER und der linken Maustaste verschiebst du es, mit der rechten änderst du die Größe, auch ohne Titelleiste. Wähle Mac links oder Windows rechts. Vom Rand aus schließen, minimieren und maximieren die Schaltflächen das Fenster. Ein Doppelklick maximiert es oder stellt es wieder her. Ein maximiertes Fenster füllt den Bildschirm, und ein Klick auf ein anderes Fenster holt dieses trotzdem nach vorn. Anwendungen mit eigenem Rahmen, etwa Chrome, erhalten dieselbe Titelleiste, und ihre eigenen Schaltflächen bleiben in jedem Layout ausgeblendet.

Ziehe ein Fenster an den linken, rechten oder unteren Rand für eine Hälfte oder in eine Ecke für ein Viertel. Lass es über der Vorschau los. Am oberen Rand ziehst du es auf eine Zone der Layoutleiste. Anderswo kannst du es frei ablegen. Ziehe es wieder weg, um die vorherige Größe wiederherzustellen. Füllt dort schon ein angedocktes Fenster die Hälfte, wird diese Seite geteilt: Das neue Fenster nimmt das obere oder untere Viertel, je nachdem, wo du es loslässt, und das andere rückt ins verbleibende Viertel.

Die Andockhilfe schlägt für jede freie Zone andere Fenster dieser Arbeitsfläche vor. Klicke auf ein Fenster oder wähle es mit den Pfeiltasten und Enter. Esc oder ein Klick außerhalb beendet die Auswahl. Esc bricht auch das Andocken beim Ziehen ab.

SUPER + Links / Rechts / Unten füllt die jeweilige Hälfte. SUPER + Oben maximiert das Fenster oder stellt es wieder her. Die drei Schalter für Andocken beim Ziehen, Layoutleiste und Vorschläge sind standardmäßig an. Das Andocken erfordert das passende Titelleisten-Plugin.

SUPER + Ctrl + M minimiert das Fenster. Klicke auf das Dock-Symbol oder die Vorschau, um zur ursprünglichen Arbeitsfläche zurückzukehren. Das Dock bleibt aktiv, solange eine Arbeitsfläche den Fenstermodus nutzt. Es lässt sich unabhängig von der Leiste automatisch ausblenden.

Passt das Plugin nicht zum laufenden Hyprland, kehren die Titelleisten beim nächsten Eitr-Update zurück. Die Einstellungen liegen in `$XDG_CONFIG_HOME/eitr/windowed.json`. Diese Befehle aktivieren Arbeitsfläche 2, prüfen ihren Status, aktivieren den gesamten Desktop oder stellen die Kachelung wieder her.

```sh
eitr windowed on --workspace 2
eitr windowed status --workspace 2
eitr windowed on --desktop
eitr windowed off --desktop
```
