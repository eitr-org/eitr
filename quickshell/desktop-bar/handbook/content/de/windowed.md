# Fenstermodus

![Fenstermodus](assets/windowed.png)

**Einstellungen > Desktop > Fenster > Fensterlayout > Fenstermodus**

Wähle die Nummern der Arbeitsflächen, die gekachelt bleiben sollen. Kacheln oder Scrollen beendet den Fenstermodus auf allen Arbeitsflächen. Ist er nur auf einzelnen Arbeitsflächen aktiv, stehen deren Nummern unter der Layoutauswahl. Öffne in Walker „Optionen für den Fenstermodus“ für dieselben Einstellungen.

SUPER + Ctrl + Shift + W schaltet die aktuelle Arbeitsfläche um. Focus hat vorübergehend Vorrang.

Ziehe ein Fenster an der Titelleiste. Mit SUPER und der linken Maustaste verschiebst du es, mit der rechten änderst du die Größe, auch ohne Titelleiste. Wähle Mac links oder Windows rechts. Vom Rand aus schließen, minimieren und maximieren die Schaltflächen das Fenster. Ein Doppelklick maximiert es oder stellt es wieder her. Ein maximiertes Fenster füllt den Bildschirm, und ein Klick auf ein anderes Fenster holt dieses trotzdem nach vorn. Anwendungen mit eigenem Rahmen, etwa Chrome, erhalten keine zusätzliche Leiste und zeigen dieselben Schaltflächen auf derselben Seite in ihrem eigenen Rahmen. Beim Kacheln und Scrollen zeigen sie keine Schaltflächen.

SUPER + Ctrl + M minimiert das Fenster. Klicke auf das Dock-Symbol oder die Vorschau, um zur ursprünglichen Arbeitsfläche zurückzukehren. Das Dock bleibt aktiv, solange eine Arbeitsfläche den Fenstermodus nutzt. Es lässt sich unabhängig von der Leiste automatisch ausblenden.

Passt das Plugin nicht zum laufenden Hyprland, kehren die Titelleisten beim nächsten Eitr-Update zurück. Die Einstellungen liegen in `$XDG_CONFIG_HOME/eitr/windowed.json`. Diese Befehle aktivieren Arbeitsfläche 2, prüfen ihren Status, aktivieren den gesamten Desktop oder stellen die Kachelung wieder her.

```sh
eitr windowed on --workspace 2
eitr windowed status --workspace 2
eitr windowed on --desktop
eitr windowed off --desktop
```
