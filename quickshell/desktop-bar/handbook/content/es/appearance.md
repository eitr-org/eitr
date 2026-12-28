# Temas, fondos de pantalla y estilo

Configuración (**SUPER + ,**) incluye los controles de Apariencia; **Más temas** abre el catálogo independiente de Eitr Store (**SUPER + Alt + S**).

Con Gota arriba o abajo, los carruseles de temas y fondos se despliegan desde la cápsula en una franja compacta con filtros en la cabecera, una fila de vistas previas y el nombre seleccionado debajo. Con la ocultación automática, la cápsula aparece primero y se retira al cerrar. Los demás diseños, las barras laterales y las pantallas sin barra usan la superposición del escritorio.

## Distribución de ventanas

Elige **Mosaico** (predeterminado, dwindle de Hyprland) o **Desplazamiento** en **Configuración > Ventanas > Distribución de ventanas** o **Walker > Configuración > Escritorio > Ventanas > Distribución de ventanas**. Desplazamiento organiza las ventanas en columnas sobre una cinta móvil. La selección se guarda localmente y persiste tras cambios de tema, recargas y reinicios; los cambios recargan la configuración del compositor sin reiniciar la sesión.

Desplazamiento muestra Dirección (Derecha, Izquierda, Abajo, Arriba), Anchura predeterminada de columna (Un tercio, Mitad, Dos tercios, Completa) y Ajuste del foco. Centrar centra la columna enfocada; Ajustar la muestra con el mínimo movimiento. Seguir el foco permite mover la cinta al cambiar el foco, incluidos los clics. Pantalla completa con una columna permite que una columna única ocupe la pantalla, sin activar la pantalla completa de la aplicación. Valores predeterminados: Derecha, Mitad, Ajustar y ambos interruptores activados. Las opciones se conservan al volver a Mosaico. El menú Distribución de ventanas de Walker ofrece cada una como submenú.

Solo en Desplazamiento: **SUPER + ALT + flechas** enfoca ventanas; **SUPER + ALT + SHIFT + Izquierda/Derecha** intercambia columnas; **SUPER + ALT + Equal/Minus** alterna entre un tercio, mitad, dos tercios y anchura completa. El ciclo redimensiona la columna enfocada; la anchura predeterminada se aplica a columnas nuevas. Consulta la [referencia de teclado](handbook:shortcuts).


## Eitr Store

Eitr y Eitr Light vienen incluidos. Cambia de tema antes de eliminar el tema actual de la tienda.

Puedes explorar Descubrir e Instalado mientras se buscan actualizaciones.

Abre Eitr Store desde el lanzador, SUPER + Alt + S, el menú Escritorio de Walker o Más temas en Configuración. Es una ventana independiente que se puede mover y redimensionar, con la paleta de Configuración y la cabecera EITR / STORE. Cerrar o pulsar Escape descarta selecciones y revisiones temporales.

Elige Descubrir o Instalados en la barra lateral y después Temas, Plugins, Pantallas de bloqueo o Fondos en las pestañas. Ctrl+1–4 cambia de categoría. La última sección y categoría se recuerdan en este PC. Actualizaciones muestra el estado de la comprobación en la barra lateral. Eitr Store comprueba todas las categorías compatibles antes de mostrar el resultado y avisa de los errores. Abre una fila con su flecha para ver los cambios y los nuevos permisos. Usa Actualizar selección para actualizar los elementos marcados. Cada actualización de un plugin requiere su propia revisión. El filtro agrupa Ordenar (Nombre A–Z (predeterminado) / Nombre Z–A / Fecha de creación), Origen (Todos / Oficial / Comunidad) y opciones por categoría: Apariencia para temas y Añade para plugins. Se requieren todas las funciones seleccionadas: elemento de barra, widget, mosaico del Centro de control, panel, filas de Walker, servicio en segundo plano o instalación de paquetes. Los metadatos desconocidos no coinciden. Un punto indica filtros activos. Esc o Borrar limpia la búsqueda. Arriba/Abajo elige sección; Derecha o Tab entra en la cuadrícula; Izquierda desde la primera columna vuelve. Ctrl+F enfoca la búsqueda. Ordenar, Origen y Apariencia son listas desplegables. Añade es una lista de casillas. La fecha de creación coloca primero los elementos más recientes. Los que no tienen fecha aparecen al final en orden alfabético.

Descubrir e Instalado cargan primero la categoría seleccionada. Empieza a escribir para buscar en todas las categorías. Si no se pudo cargar la vista previa de una tarjeta, vuelve a visitarla para reintentar.

Pulsa una tarjeta de la tienda, en Descubrir o Instalados, para ver detalles, imágenes, fuentes y su valoración; los artículos instalados se aplican desde ahí con Aplicar. Tus propias imágenes y los fondos de los temas se usan al pulsarlos. Selecciona temas o paquetes de fondos y revisa antes de confirmar la instalación. Eliminar siempre pide confirmación; no se pueden eliminar el tema ni el bloqueo actuales.

Los plugins tienen todos los permisos de tu cuenta. Cada instalación y actualización muestra fuente, commit fijado, autor, archivos, comandos, paquetes y advertencias. Revisa el código y, si quieres, el consejo de IA. Los commits comunitarios están fijados en el índice. La revisión caduca a los 15 minutos y al cerrar. Instalado > Añadir acepta direcciones Git HTTPS o SSH de temas y plugins. Las tarjetas instaladas abren ajustes, activación, actualización y eliminación; se pueden retirar paquetes del plugin que ya no se usan.

Los bloqueos siguen siendo paquetes oficiales firmados; instalar y eliminar exige contraseña de administrador. Eitr está integrado; los diseños usados en la sesión o el acceso no se eliminan. Tus bloqueos propios se conservan y regresan al reinstalar el diseño.

Fondos muestra imágenes incluidas, propias y tarjetas de paquetes. Pulsar un paquete usa su primera imagen; también están disponibles las imágenes individuales. Los paquetes comunitarios contienen solo imágenes JPEG, PNG o WebP verificadas. Aparecen en el selector y carrusel existentes; eliminar un paquete borra solo sus archivos. No incluye salvapantallas.


Repositorio de temas: `eitr-org/eitr-themes`.

Elige otro fondo antes de eliminar un paquete usado por una selección guardada.

### Valoraciones de la tienda

Abre los detalles de un artículo para ver su valoración. En los plugins instalados, usa el botón de detalles de la tarjeta. La media aparece a partir de tres votos. Para añadir o cambiar tu voto en un artículo instalado, elige de una a cinco estrellas. Para retirarlo, elige Eliminar valoración. La media pública se actualiza periódicamente.

Al votar se envían el artículo, el número de estrellas y un identificador aleatorio creado con el primer voto. El servidor guarda la valoración y un hash con clave de ese identificador. No guarda la dirección IP sin transformar. Los límites diarios usan un hash con clave separado de la IP y el día UTC. Esos contadores caducan después de dos días UTC. El equipo guarda el identificador y tus valoraciones localmente. Para restablecer el identificador, elimina `$XDG_STATE_HOME/eitr/store-voter-id` (normalmente `~/.local/state/eitr/store-voter-id`). Retira antes los votos que quieras eliminar. Los votos anteriores siguen contando.

## Elegir tema y fondo

Elige tema y fondo en Configuración > Apariencia > Tema y fondo de pantalla. Para los menús Oscuro/Claro de Walker, usa **Walker > Configuración > Escritorio > Apariencia > Tema** o **SUPER + Ctrl + Shift + N**. Un doble clic derecho en el escritorio vacío abre el carrusel. El Sol filtra temas claros y la Luna oscuros; pulsa otra vez el filtro activo para ver todos.

El + abre el catálogo separado con el mismo filtro. Ctrl+Tab recorre filtros, escribir busca, flechas/Tab mueven y Enter aplica. Backspace edita la búsqueda, incluso hasta dejarla vacía; Escape la borra antes de cerrar.

**SUPER + Ctrl + N** abre los fondos y **SUPER + Shift + N** pasa al siguiente. Una marca señala la elección activa en Walker. Los cambios no muestran notificaciones de éxito. Los monitores ultrawide, al menos el doble de anchos que de altos, usan la versión 21:9 para recortar menos; los demás usan la versión 4K 16:9.

Eitr tiene cuatro fondos: Fiordo de la aurora (predeterminado), Fiordo al atardecer, Rune Seal y Runestone. Se eligen con los mismos controles; la paleta no cambia. El cuarto fondo, Runestone, está animado: las auroras se desplazan lentamente tras el anillo de runas, se actualizan más despacio detrás de ventanas normales, se pausan detrás de aplicaciones a pantalla completa y permanecen fijas en el bloqueo.

La renderización por software (por ejemplo, en una VM sin aceleración 3D) usa el fondo estático seleccionado; ocurre lo mismo si no se puede detectar el renderizador. Graphite se ha retirado; las selecciones guardadas de Graphite cambian a Eitr y su fondo predeterminado.

Eitr y Eitr Light vienen incluidos y están disponibles sin conexión. Instala Afterglow, los temas de los reinos y otros temas oficiales desde Descubrir. Al actualizar se conservan los antiguos temas incluidos que usen tus ajustes, incluso sin conexión.

La tienda oficial ofrece diez paletas oscuras de los reinos: Alfheim, Asgard, Helheim, Jotunheim, Midgard, Muspelheim, Niflheim, Ragnarök, Svartalfheim y Vanaheim. Cada tema de los reinos tiene de dos a cinco fondos originales, con estilos variados de tinta, gouache, sombreado cel y pintura, en las dos proporciones. Las vistas previas de los temas incluidos, oficiales de la tienda y personalizados muestran el fondo predeterminado sobre una franja con la paleta de colores.

Eitr Light es la versión clara de Primordial Venom, con superficies verde pálido, texto verde oscuro, acentos amarillo verdoso de veneno y detalles de jade/esmeralda. Sus cuatro fondos estáticos son Fiordo al atardecer (predeterminado), The Gates of Yggdrasil, Rune Seal y Primordial Drop, cada uno con una composición panorámica propia. Selecciónalo en la categoría Clara; Eitr sigue siendo el predeterminado. Fondo del tema usa la imagen estática seleccionada en la pantalla de bloqueo.

Si Hyprpaper no puede mostrar el fondo seleccionado, la barra dibuja la misma imagen fija en cada pantalla afectada, incluidas las variantes ultrapanorámicas. Las opciones de fondo y tema siguen aplicándose en el modo Focus; la alternativa cambia sin la animación de revelado.

## Tus propios fondos, temas y pantallas de bloqueo

Tus imágenes, temas y pantallas de bloqueo se quedan en este equipo, en `~/.local/share/eitr/` (`wallpapers`, `themes` y `lockscreens`). Eitr nunca los sube ni los comparte, y las actualizaciones nunca los cambian. Aparecen junto a los distribuidos, marcados como **Tuyo**, y solo ellos se pueden eliminar: selecciona uno, pulsa **Supr** y después Enter para confirmar o Escape para conservarlo.

- **Walker > Configuración > Escritorio > Apariencia > Fondo de pantalla > Añadir mi fondo de pantalla** acepta un archivo de imagen o una dirección https. Las descargas se detienen en 50 MB y Eitr guarda una copia solo tras comprobar que el archivo es una imagen JPEG, PNG o WebP. La dirección de una página web sirve si la página ofrece una imagen principal; si no, copia la dirección de la propia imagen. La imagen se aplica al momento y aparece en la lista de fondos, en el carrusel y con SUPER + Mayús + N. Eliminar el fondo en uso cambia antes al primer fondo del tema. Elige si tu fondo aparece con todos los temas o solo con el tema actual.
- **Walker > Configuración > Escritorio > Apariencia > Tema > Crear tema** pide una imagen (el fondo actual, uno tuyo, uno del tema u otro archivo o dirección https), claro u oscuro (Automático sigue el brillo de la imagen) y un nombre. Tras el resumen, Eitr crea una paleta completa a partir de la imagen, manteniendo el texto bien legible sobre el fondo, y aplica el tema a la barra, el terminal, el lanzador, las apps y los iconos. Después aparece una lista de colores: elige Acento, Fondo, Texto o uno de los seis colores del terminal, escribe seis dígitos hexadecimales y el cambio se aplica al momento; Escape termina. **Ctrl + E** sobre uno de tus temas vuelve a abrir la lista. Eliminar el tema en uso vuelve antes al tema que usabas antes de crearlo.
- **Walker > Configuración > Escritorio > Pantalla de bloqueo > Crear pantalla de bloqueo** usa el diseño Theme Wallpaper o Material con tu imagen, un color de acento opcional y un saludo opcional bajo el reloj, y después muestra una vista previa. Se selecciona como cualquier diseño. La pantalla de inicio de sesión no puede leer tu carpeta personal: muestra el mismo diseño, con tu imagen en Theme Wallpaper y la imagen propia del diseño en Material. Eliminar la pantalla de bloqueo en uso selecciona antes su diseño.

## Cambiar la disposición de la barra

**Configuración > Barra del escritorio** elige disposición, posición y apariencia; consulta [Barra del escritorio](handbook:desktop-bar). **Configuración > Ventanas > Esquinas** elige Cuadradas, Redondeadas o Muy redondeadas. Espaciado de ventanas y Reducir movimiento están en la misma página Ventanas. Las aplicaciones externas pueden conservar su estilo interno.

<!-- eitr-figure: window-style -->

Espaciado de ventanas y Esquinas tal como los muestra **Configuración > Ventanas**, con tu elección actual marcada. Por defecto hay 6 px entre ventanas y 12 px en los bordes de la pantalla.

En **Configuración > Ventanas > Espaciado de ventanas** o **Walker > Configuración > Escritorio > Ventanas > Espaciado de ventanas** puedes elegir Ninguno, Pequeño, Mediano (predeterminado) o Grande. La selección local se conserva al cambiar el tema o recargar.

## Cambiar fuentes

Elige una fuente instalada en Configuración > Apariencia > Fuentes y cursor. JetBrainsMono Nerd Font es la predeterminada. La elección actualiza las apps compatibles; algunas mantienen su propia fuente. Para eliminar una familia, usa Walker > Configuración > Escritorio > Apariencia > Fuentes y revisa sus paquetes. No se puede eliminar la última familia utilizable.

## Cambiar el puntero

Abre Configuración > Apariencia > Fuentes y cursor. Familia del puntero elige Bibata Modern, Breeze o Vanilla DMZ. Color del puntero ofrece Automático, Oscuro o Claro; Automático sigue el tema sin cambiar la familia. Tamaño del puntero ajusta su tamaño. Las elecciones explícitas de color y tamaño se conservan al cambiar de tema. La página muestra el puntero elegido si sus archivos están disponibles.

## Elegir una pantalla de bloqueo

**Configuración > Pantalla de bloqueo** define el diseño del bloqueo y del inicio de sesión. Los cambios de tema conservan tus preferencias. El botón del ojo de una tarjeta muestra el diseño a pantalla completa sin elegirlo; Escape cierra la vista previa.

Los diseños disponibles son Clockwork Neo Orbital, Clockwork Tape, Eitr, Girl Coffee, Girl Pillow, Material Dark, Material Light, Nothing y Theme Wallpaper. Después aparecen tus propias pantallas de bloqueo; las vistas previas no bloquean la sesión. Elegir un diseño retirado pasa a Clockwork Tape. Las instalaciones nuevas empiezan con Eitr.

Eitr muestra la marca EITR en el color de acento de tu tema dentro del anillo dorado de runas de la pantalla de arranque, que avanza cada segundo, sobre un cielo estrellado con la Vía Láctea, alguna estrella fugaz de vez en cuando y la aurora del escritorio sobre negro puro (en una pantalla OLED esos píxeles quedan apagados).

El reloj muestra horas y minutos con los numerales nórdicos propios de Eitr y sigue la preferencia de 12 o 24 horas. Cada carácter que escribes talla una runa en el campo de contraseña (siempre las mismas runas, en orden, así que solo se ve la longitud); las flechas, Inicio y Fin mueven el cursor de bloque, y Retroceso o Supr desmoronan la runa de al lado.

La autenticación correcta desbloquea la sesión inmediatamente. Enviar la contraseña, un inicio de sesión fallido y cambiar de cuenta borran las runas al instante, sin desmoronarlas. Reducir movimiento mantiene todo quieto y omite los efectos de grabado y desmoronamiento. En una vista previa, Intro y Esc la cierran inmediatamente sin desbloquear nada.

Las ilustraciones se preparan para 4K (3840×2160, 16:9). Coffee y Pillow mantienen un anime tranquilo con ropa nórdica; Material y Clockwork usan adornos rúnicos discretos. Nothing conserva su diseño. QML y SVG siguen siendo escalables.

Compara los nueve diseños con `bash quickshell/lockscreen/scripts/gallery.sh`. No cambia tu bloqueo elegido; las acciones de autenticación y energía están desactivadas en la galería. Clockwork usa QML procedural; Coffee, Pillow, Material y Nothing conservan los diseños con licencia, ilustraciones nuevas y la fuente JetBrainsMono Nerd Font instalada. No hacen falta vídeos ni fuentes incluidos aparte.

**Fondo de pantalla del tema** usa el fondo actual con reloj arriba a la izquierda y controles de contraseña abajo a la derecha. Su vista previa en Walker muestra la imagen actual. Los cambios posteriores aparecen al bloquear o previsualizar de nuevo; Ctrl+P muestra todo el diseño sin bloquear. El inicio de sesión no puede leer tu carpeta personal: muestra una copia que Eitr guarda al elegir este diseño y cada vez que cambias el fondo. Si no está disponible, usa otro fondo del tema actual o el predeterminado Eitr.

En equipos con varias cuentas, la pantalla de inicio muestra el usuario seleccionado. Haz clic en la mitad izquierda o derecha del selector, o pulsa Ctrl+Left / Ctrl+Right, para elegir otra cuenta; Enter sigue enviando la contraseña y Escape conserva su comportamiento. Con una cuenta, el diseño de inicio no cambia.

Con varias pantallas, la pantalla de inicio de sesión aparece solo en la más grande; las demás quedan en negro.

La pantalla de bloqueo muestra el nombre real de la sesión bloqueada cuando está disponible y solo acepta la contraseña de esa cuenta. Cambiar de usuario (Ctrl+Alt+U) abre el inicio de SDDM y mantiene bloqueada la sesión original. Al volver a la sesión bloqueada, haz clic una vez en el campo de contraseña antes de escribir.

Todos los diseños ofrecen Reiniciar y Apagar en la pantalla de bloqueo y en la de inicio de sesión; en la pantalla de bloqueo el primer clic solo arma el botón y un segundo clic lo ejecuta. Cada diseño muestra la imagen de la cuenta cuando tiene una, y en la pantalla de inicio de sesión con varias cuentas su selector de usuario cambia entre ellas (Ctrl+Left / Ctrl+Right). El diseño Eitr muestra la imagen y el nombre arriba de su tarjeta de contraseña; mientras se comprueba la contraseña el campo lo indica, una contraseña incorrecta sacude el campo y cuenta los intentos, y cuando demasiados intentos bloquean la cuenta muestra en su lugar el motivo del sistema.

Solo aparece si hay varias cuentas elegibles y SDDM permite el cambio. Las vistas previas y la galería usan tres cuentas ficticias y nunca autentican.

Todos los diseños de bloqueo e inicio de sesión incluyen un botón de ojo dentro del campo de contraseña para mostrar u ocultar la contraseña escrita (volviendo a ocultarse al enviar, fallar o cambiar de cuenta), Ctrl+Backspace para borrar la palabra anterior y Ctrl+U para vaciar el campo. Cuando hay más de una distribución de teclado configurada, la distribución activa aparece junto al campo de contraseña; haz clic en ella o pulsa Ctrl+Alt+Space para cambiarla.

## Notas técnicas

El menú de arranque de Limine usa los colores del tema actual, el título EITR y una fuente mayor. Las instalaciones nuevas lo configuran; tras cambiar de tema se actualiza al apagar. Si no se puede leer tu tema, usa los colores predeterminados. Nunca se cambian las entradas de arranque y se guarda una copia de `limine.conf` antes de cada cambio. No se aplica el estilo con Secure Boot activo: modificar una configuración de Limine cuyo hash esté registrado impediría arrancar.

## Vistas previas y asignaciones de fondos

En Ajustes > Apariencia > Tema y fondo, pulsa una imagen para previsualizar su fotograma fijo en el escritorio. Aplicar la guarda; Cancelar vista previa, cambiar de página o cerrar restaura la elección guardada. La paleta no cambia. Walker > Ajustes > Escritorio > Apariencia > Fondo abre el carrusel en la imagen seleccionada. Las flechas previsualizan; Intro aplica; Escape o pulsar fuera cancela.

Sobre los fondos del carrusel, **Este tema** y **Todos los temas** alternan entre los fondos del tema actual y los de todos los temas instalados (también con Ctrl+Tab). Debajo de cada fondo aparece su nombre (con todos los temas, también el tema del que viene), y al escribir se buscan nombres y temas; tus propias imágenes van al final. Elegir uno cambia solo el fondo; los colores del tema se mantienen.

Fondo por pantalla en Configuración > Apariencia > Tema y fondo (o Walker > Configuración > Escritorio > Apariencia > Fondo por pantalla) está desactivado de forma predeterminada: elegir o previsualizar un fondo cambia todas las pantallas. Actívalo para cambiar solo la pantalla que usas al elegir la imagen. Las pantallas sin selección propia usan el fondo global.

Las asignaciones y el interruptor son locales. Desactivarlo restaura de inmediato el fondo global en todas las pantallas y conserva sus selecciones; al activarlo vuelven. El inicio de sesión y la reconexión restauran cada salida por separado. Cambiar de tema borra todas las selecciones por pantalla, conserva el interruptor y usa el fondo del tema nuevo. Elegir solo un fondo conserva las selecciones por pantalla. Se eliminan las asignaciones de archivos no disponibles. Runestone reanuda su animación al terminar la vista previa; el renderizado por software usa la misma imagen fija.


Hyprpaper usa la selección guardada de cada pantalla desde el primer fotograma al iniciar sesión. Las vistas previas temporales no modifican esa caché de inicio.