# Modo ventana

![Modo ventana](assets/windowed.png)

**Configuración > Escritorio > Ventanas > Distribución de ventanas > Modo ventana**

Selecciona los números de los espacios que deben seguir en mosaico. Elegir Mosaico o Desplazamiento desactiva el modo ventana en todos los espacios. Si solo algunos lo usan, sus números aparecen debajo del selector. En Walker, abre Opciones del modo ventana para ajustar los mismos controles.

SUPER + Ctrl + Shift + W cambia el modo del espacio numerado actual. Focus tiene prioridad temporal.

Arrastra un borde para cambiar el tamaño de una ventana flotante o en mosaico. Arrastra la barra de título para mover la ventana. Con SUPER, arrastra con el botón izquierdo para mover o con el derecho para redimensionar, incluso sin barra. Elige Mac a la izquierda o Windows a la derecha. Desde ese borde, los botones cierran, minimizan y maximizan. Haz doble clic para maximizar o restaurar. Una ventana maximizada ocupa la pantalla, y al hacer clic en otra ventana esta pasa al frente. Las aplicaciones con marco propio, como Chrome, reciben la misma barra de título y sus propios botones quedan ocultos en todas las distribuciones.

Arrastra al borde izquierdo, derecho o inferior para ocupar la mitad de la pantalla, o a una esquina para ocupar un cuarto. Suelta sobre la vista previa. En el borde superior, suelta en una zona de la barra de diseños. Si sueltas fuera, la ventana queda libre. Arrástrala de nuevo para recuperar su tamaño. Si una ventana acoplada ya ocupa esa mitad, ese lado se divide: la nueva ventana ocupa el cuarto superior o inferior, según dónde la sueltes, y la otra pasa al cuarto restante.

El asistente propone otras ventanas del mismo espacio de trabajo para cada zona libre. Haz clic en una o usa las flechas y Enter. Pulsa Esc o haz clic fuera para terminar. Esc también cancela el acoplamiento al arrastrar.

SUPER + Izquierda / Derecha / Abajo ocupa la mitad correspondiente. SUPER + Arriba maximiza o restaura. Los tres interruptores del acoplamiento al arrastrar, la barra superior y las sugerencias se activan de forma predeterminada. El acoplamiento requiere el complemento de barra de título compatible.

SUPER + Ctrl + M minimiza la ventana. Pulsa su icono del dock o elige la vista previa para volver al espacio original. El dock sigue activo mientras algún espacio use el modo ventana. Su ocultación automática es independiente de la barra.

Si el complemento no coincide con Hyprland en ejecución, las barras volverán en la próxima actualización de Eitr. Las preferencias se guardan en `$XDG_CONFIG_HOME/eitr/windowed.json`. Estos comandos activan el espacio 2, consultan su estado, activan todo el escritorio o vuelven al mosaico.

```sh
eitr windowed on --workspace 2
eitr windowed status --workspace 2
eitr windowed on --desktop
eitr windowed off --desktop
```
