# Información, multimedia y notificaciones

Las tarjetas de notificación muestran la fecha y hora locales de llegada bajo el título, tanto en los avisos emergentes como en el historial. Las horas se conservan solo durante esta sesión.

## Consultar información del sistema

Abre Configuración > Acerca de para ver versión de Eitr, nombre en clave, canal, núcleo y licencia, además del procesador, la gráfica, la placa base, la memoria instalada y cada unidad conectada con su capacidad. La vista Sistema muestra tu perfil, el uso actual del hardware y la velocidad de red (descarga y subida). Para detalles del hardware, Uso de IA y Tiempo, pulsa sus iconos de la barra; Walker también los encuentra por nombre.

**Hardware** muestra CPU, GPU, RAM y almacenamiento de la unidad que contiene `/`; otros discos no se suman al total. Los datos de sensores o GPU que faltan aparecen como no disponibles. **Red** aparece al final: la conexión actual y la velocidad de descarga y subida de los adaptadores de red, que solo se leen mientras el panel está abierto. Un porcentaje se vuelve naranja desde el 75 % y rojo desde el 90 %; haz clic en una sección para ver su barra y sus detalles.

En Configuración > Acerca de, elija Emblema o Runas en «Logotipo de Acerca de» para cambiar la página Acerca de del terminal. La elección se guarda en este equipo y usa Emblema de forma predeterminada; ambos siguen el color de acento del tema actual.


**Uso de IA** detecta clientes instalados o configurados. Primero aparece el uso en caché; actualizar no inicia sesiones ni conversaciones. Muestra los límites de cada cuenta; los porcentajes indican la parte del límite ya consumida. Claude, Codex, Grok y Antigravity tienen límites de plan legibles (Antigravity por grupo de modelos: Gemini, Claude & GPT y Argon); los asistentes de pago por uso, como Copilot CLI, OpenCode, Pi o Gemini CLI con clave de API, no aparecen.

Cada proveedor detectado tiene su propia sección con plan, límites y errores. Haz clic en el título para plegar o desplegar solo esa sección. Al iniciar sesión todas empiezan plegadas y conservan su estado durante la sesión. Las listas largas se desplazan dentro de la pantalla.

**Tiempo** usa la ubicación predeterminada y permite búsquedas temporales de ciudades. La selección temporal termina al cerrar el panel. Escape borra la búsqueda antes de cerrar; las unidades de temperatura siguen la ubicación y se muestra otra unidad al lado.

## Calendario y multimedia

Haz clic en el reloj o la fecha para abrir el calendario. Mantiene seis filas de semanas y muestra el progreso del año bajo la cuadrícula. Navega con anterior/siguiente, Hoy, las flechas o T. Si la barra está oculta, busca Calendario en Walker. Haz clic en un día para ver sus recordatorios bajo la cuadrícula; el + junto al día abre sus planes en el mismo sitio, con un campo para añadir un recordatorio a una hora de ese día, y la flecha atrás vuelve al mes.

Haz clic en el ecualizador animado para abrir el panel Multimedia: la portada rodeada de barras que siguen la música, la canción, su letra, anterior/reproducir/siguiente y el desplazamiento por la pista cuando sea posible. Desplázate por la letra sincronizada para leer más adelante (durante la reproducción vuelve a la línea cantada tras tres segundos; en pausa se queda donde está) y haz clic en una línea para saltar a ese momento si el reproductor lo permite. La línea cantada aparece en cursiva con el color de acento. Los controles y la barra de progreso ocupan la parte inferior; mientras suena una canción, la parte reproducida brilla y vibra como una nota sostenida y lanza chispas desde el control deslizante. Se oculta si no hay un reproductor compatible y excluye las reuniones reconocidas. El ecualizador de la barra sigue el audio del sistema mediante un proceso cava privado solo durante la reproducción y mientras la franja está visible. Arrastra el ecualizador a la izquierda para cambiarlo por la línea que se está cantando; arrastra la línea hacia cualquier lado para recuperarlo; pausar o cambiar de canción la mantiene. Las letras en línea son un ajuste de la Barra del escritorio (consulta el capítulo Barra y espacios de trabajo).

Haz clic derecho en el ecualizador o en la nota musical de Drop para previsualizar los estilos, cambiar el tamaño del indicador o abrir el **Visualizador de música**. El clic izquierdo abre los detalles multimedia.

## Notificaciones

**SUPER + N** o la campana abre el centro de notificaciones. Se agrupan por aplicación. La tarjeta más reciente queda delante de la pila; expándela para ver las anteriores. Puedes descartar una tarjeta, borrar un grupo o borrarlas todas. Los avisos emergentes también se apilan por aplicación, con el más reciente delante; mantener el puntero encima pausa su caducidad.

La insignia de la campana muestra el número de notificaciones, hasta **99+**.

**SUPER + Alt + N** ejecuta la acción principal de la notificación más reciente (lo mismo que pulsarla) y **SUPER + Alt + Shift + N** la descarta. Una notificación repetida (misma aplicación, título y texto) sustituye a la anterior y muestra un contador como ×3 en lugar de apilar otra tarjeta.

Las notificaciones tienen un borde fino con el color de acento del tema. Las críticas usan el rojo del tema y las de baja prioridad son discretas, sin borde. No molestar oculta los avisos emergentes sin borrar el historial. Este permanece en memoria al recargar la configuración, pero no al reiniciar el proceso. No se guarda el contenido de las notificaciones en un registro.

Pulsar una notificación ejecuta su acción principal. Una sin acción abre la aplicación que la envió: su ventana o, en herdr, el terminal con herdr en el espacio de trabajo y la pestaña que nombra la notificación. Cada tarjeta muestra el icono propio de la aplicación si lo tiene; si no, la campana.

Cuando una notificación indica explícitamente un código de verificación, OTP o PIN, la tarjeta ofrece **Copiar código** para copiar los dígitos al portapapeles sin copiar números de pedido, puertos, precios, años ni teléfonos. Cuando el cuerpo contiene un enlace `http://` o `https://`, ofrece **Abrir enlace** para abrir el primer enlace en tu navegador; otros esquemas URI se ignoran.

Las ventanas emergentes aparecen en cada pantalla. Desactiva Ventanas emergentes en cada pantalla en Configuración > Notificaciones para mostrarlas solo en la pantalla principal. Usa la misma página para No molestar y Notificaciones de fallos.
