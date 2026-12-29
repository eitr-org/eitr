# Modo ventana

![Modo ventana](assets/windowed.png)

**Configuración > Escritorio > Ventanas > Distribución de ventanas > Modo ventana**

Selecciona los números de los espacios que deben seguir en mosaico. El botón de mosaico usa la distribución anterior. Elegir Mosaico o Desplazamiento desactiva el modo ventana en todos los espacios. Si solo algunos lo usan, sus números aparecen debajo del selector. En Walker, abre Opciones del modo ventana para ajustar los mismos controles.

SUPER + Ctrl + Shift + W cambia el modo del espacio numerado actual. Focus tiene prioridad temporal.

Arrastra la barra de título para mover la ventana. Con SUPER, arrastra con el botón izquierdo para mover o con el derecho para redimensionar, incluso sin barra. Elige Mac a la izquierda o Windows a la derecha. Desde ese borde, los botones cierran, minimizan, maximizan y colocan en mosaico. Haz doble clic para maximizar o restaurar. El mosaico quita la barra y mantiene esa ventana en mosaico hasta salir del modo ventana. Las aplicaciones con marco propio pueden no tener barra adicional.

SUPER + Ctrl + M minimiza la ventana. Pulsa su icono del dock o elige la vista previa para volver al espacio original. El dock sigue activo mientras algún espacio use el modo ventana. Su ocultación automática es independiente de la barra.

Si el complemento no coincide con Hyprland en ejecución, las barras volverán en la próxima actualización de Eitr. Las preferencias se guardan en `$XDG_CONFIG_HOME/eitr/windowed.json`. Estos comandos activan el espacio 2, consultan su estado, activan todo el escritorio o vuelven al mosaico.

```sh
eitr windowed on --workspace 2
eitr windowed status --workspace 2
eitr windowed on --desktop
eitr windowed off --desktop
```
