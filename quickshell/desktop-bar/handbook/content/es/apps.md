# Aplicaciones e instalación

Antes de instalar paquetes oficiales, el terminal indica que está buscando actualizaciones pendientes del sistema. Esta comprobación puede tardar un poco antes de pedirte la contraseña de administrador. Las instalaciones con Flatpak también muestran su etapa de preparación. Si hay actualizaciones pendientes, explica por qué: Arch solo instala apps en un sistema actualizado, e instalar ahora también actualizaría parte del sistema sin una instantánea de recuperación. Enter ejecuta Actualización del sistema con su instantánea y luego instala; Esc cancela sin cambiar nada.

**SUPER + Space** y Principal > Aplicaciones abren la misma lista. Enter inicia una aplicación. Delete está disponible en Aplicaciones y pide confirmar la desinstalación. La búsqueda global con **SUPER + F** abre aplicaciones sin ofrecer desinstalarlas. No hay un menú separado de aplicaciones fijadas.

Escribir en el menú principal busca aplicaciones instaladas y acciones de todos los submenús. Dentro de un submenú, como Sistema o Instalar, busca en él y todos sus descendientes. Las distribuciones de teclado y lo que hay bajo una cuenta en la nube (servicios, recursos, registros) solo se buscan dentro de su propio menú; las listas de cuentas en la nube siguen en la búsqueda. Las filas de submenú terminan en **>**; **Shift + Backspace** vuelve al menú superior.

Los menús dinámicos también buscan acciones secundarias ya cargadas, como las de un plugin instalado o una cuenta Git. La búsqueda reutiliza lo que cargó el menú; abre el selector de recursos o Visuales para buscar opciones que requieren otra lectura del proveedor.

## Elegir apps predeterminadas

Abre Configuración > Apps predeterminadas para elegir programas instalados para enlaces web, archivos, texto, imágenes, vídeo, música, correo y PDF. Terminal comparte la elección con Apariencia > Terminal. Los archivos de música se abren en Decibels salvo que elijas otro reproductor; GNOME Music, si está instalado, solo reproduce canciones de su propia biblioteca y no puede abrir un archivo.

## Instalar

Pulsa Delete en una entrada instalada de las listas de aplicaciones y herramientas de Instalar para desinstalarla tras confirmar. Aplicaciones web conserva su acción de eliminación. En las listas de paquetes (Pacman y Yay), Ctrl+D elimina el paquete instalado resaltado tras confirmar. Ctrl+F alterna entre los instalados y todos. Los paquetes de Eitr permanecen instalados. Nunca se eliminan dependencias necesarias del sistema de forma recursiva; pacman rechaza las eliminaciones que romperían otro paquete.

Los paquetes de lenguajes gestionados muestran el aviso completo de eliminación en un terminal antes de pedir confirmación: Enter continúa y Esc cancela. Eliminar Node incluye todas las versiones gestionadas por NVM y sus herramientas npm globales. Eliminar Python afecta a las versiones gestionadas por uv y al propio uv, no a Python del sistema.

Java elimina las versiones actuales de Java y Maven en SDKMAN; Rust elimina solo su cadena de herramientas estable. Rails y Laravel eliminan sus herramientas de framework y conservan Ruby, PHP y Composer. Se conservan tus proyectos, la configuración y las credenciales, pero algunas herramientas y entornos dependientes podrían dejar de funcionar.

La eliminación de asistentes nativos conserva las versiones en caché y la configuración.

Las aplicaciones presentes muestran **Instalado** bajo el nombre; elegirlas lo indica en vez de reinstalarlas. También se reconocen herramientas instaladas por sus propios gestores, como Java mediante SDKMAN o Node.js mediante NVM. Los paquetes que necesitan un entorno de ejecución, como Java para DBeaver, añaden uno pequeño solo si ningún paquete lo proporciona aún.

- **CLI de IA:** clientes opcionales de IA por línea de comandos.
- **Navegadores:** opciones compatibles de navegador.
- **Bases de datos:** herramientas opcionales como DBeaver, clientes de bases de datos y Valkey, el servidor compatible con Redis que Arch distribuye en su lugar.
- **Lenguajes de desarrollo:** herramientas opcionales; Java/Flutter no son dependencias obligatorias del escritorio.
- **Herramientas de JavaScript:** entornos de ejecución y herramientas opcionales de JavaScript.
- **Paquetes > Pacman** y **Paquetes > Yay (AUR):** busca paquetes oficiales de Arch o comunitarios de AUR, indicando origen y estado de instalación. La búsqueda está arriba, los paquetes debajo y los detalles de la selección al final. **Ctrl+B** alterna al archivo de compilación (PKGBUILD), **Ctrl+O** abre su página en el navegador, **Tab** selecciona varios y **Enter** instala. Los paquetes de AUR se compilan en este equipo a partir de ese archivo: revísalo primero. No son paquetes oficiales de Arch.

Las terminales de instalación, actualización y configuración muestran el banner de EITR con el tema actual. Las tareas correctas suelen cerrarse; los fallos quedan visibles. Informes como Limpieza permanecen abiertos para leerlos. Las terminales normales y Acerca de no muestran el banner.

Pulsa **Esc** para cerrar los terminales de tareas, cuentas, informes y Acerca de que esperan una tecla. Enter sigue sirviendo para respuestas y confirmaciones, como confirmar que has anotado la clave de recuperación y apagar el instalador.

Usa `eitr package install NAME` para un paquete oficial, `eitr package install --aur NAME` para AUR o `eitr package remove NAME` para eliminarlo. Se requiere una terminal. La revisión muestra el paquete y su origen: Enter confirma y Esc cancela. En AUR, Ctrl+B muestra el archivo de compilación (q vuelve) y Ctrl+O abre el repositorio. Los paquetes comunitarios de AUR no están revisados por Eitr ni Arch Linux. Los paquetes ya instalados terminan correctamente. Los errores permanecen hasta pulsar Esc. Los plugins pueden usar `kitty --class eitr-menu-terminal -e eitr package install --aur lowfi`.

## Herramientas

**Calculadora** en Aplicaciones, o la tecla de calculadora, abre la calculadora de Eitr con los colores del tema. Escribe o pulsa: `+ − × ÷`, `^` para potencias, `%` para porcentaje (`200×15%`), `√` y paréntesis. Un número antes de un paréntesis multiplica (`2(3+4)`). Enter muestra el resultado, Backspace borra un carácter, Escape limpia (dos veces cierra) y Ctrl+C o **Copiar** copia el resultado. Calcula la expresión sin ejecutarla como código.

**Dictado sin conexión** convierte voz a texto sin enviarla fuera del equipo. Mantén **SUPER + D**, habla y suelta: las palabras se escriben en el cursor, en el idioma hablado. También puedes pulsar **SUPER + D**, hablar y volver a pulsarlo. Al escuchar, el punto rojo a la izquierda del reloj se convierte en una pequeña onda que sigue tu voz para confirmar que la capta; al soltar, pulsa hasta escribir el texto.

El primer uso descarga una sola vez el modelo de voz (148 MB, comprobado con su checksum publicado) en `~/.local/share/eitr/whisper/`; después funciona sin conexión. Transcribir tarda un momento al soltar, más con procesadores antiguos. La grabación termina al soltar D, aunque hayas soltado SUPER antes, o después de 120 segundos; las palabras se transcriben como de costumbre.

**Principal > Herramientas > Recordatorios > Nuevo recordatorio** pide cuándo (un intervalo como `10m` o `1h30m`, o una hora como `18:30`) y el contenido; muestra entonces una notificación con botones para posponer o descartar. **Próximos recordatorios** lista los pendientes; elige uno para cancelarlo. Sobreviven a reinicios; los vencidos con el equipo apagado aparecen al iniciar sesión. En la terminal: `eitr remind 25m Take the tea out`; `eitr remind` solo los lista.

## Juegos

Abre **Juegos** con SUPER+Espacio o elige uno en **Principal > Juegos**. Las reglas aparecen la primera vez y en **Cómo jugar**. Esc cierra la tarjeta, vuelve a la cuadrícula y después cierra la ventana. Partidas, resultados y mejores tiempos se guardan en el equipo. Elige una partida en curso para continuar. Serpiente y Bloques vuelven en pausa. La barra lateral muestra estado, configuración y acciones. Confirma con Intro antes de sustituir una partida o cancela con Esc. Las jugadas, cartas, dados y resultados emiten sonidos breves al volumen del sistema. El botón de altavoz o M los desactiva, y se silencian con No molestar y el Modo de juego.

<!-- game-rules -->

## Juegos

Principal > Juegos muestra **GeForce NOW**, **RetroArch** y **Steam**. Elegir uno lo abre si está instalado, o lo instala si no. RetroArch viene de los paquetes oficiales de Arch con núcleos para NES, SNES, Game Boy y Game Boy Advance, Mega Drive/Genesis, PlayStation, Nintendo 64, Nintendo DS, PSP y Dreamcast. Añade tus juegos y, cuando una consola los requiera, sus archivos BIOS; Eitr no distribuye ninguno. GeForce NOW se instala con Flatpak.

**Acciones rápidas > Modo de juego** reduce interferencias del escritorio: desactiva animaciones, desenfoque y sombras, aplaza notificaciones emergentes (No molestar) y activa el perfil de rendimiento cuando existe. Desactivarlo restaura exactamente sus cambios. Steam incluye **GameMode** y **MangoHud**: añade `gamemoderun mangohud %command%` a las opciones de lanzamiento del juego en Steam para optimizar la CPU y mostrar la superposición de FPS.

El paquete de LocalSend incluye sus requisitos de ejecución; no necesitas Flutter SDK solo para usarlo. Las herramientas de desarrollo siguen siendo opcionales.

Consulta [Actualizaciones y limpieza](handbook:maintenance) para actualizar; instalar un paquete no equivale a la Actualización del sistema protegida por instantáneas.

Principal > Herramientas > Diversión contiene Visualizador de música y Lluvia de runas.

**Visualizador de música** abre cava con los colores del tema. Haz clic derecho en el ecualizador o en la nota musical de Drop y elige **Visualizador de música**. Pulsa **q** o **Esc** para cerrarlo. Si falta cava, Eitr lo instala primero.

**Lluvia de runas** llena la pantalla de runas del futhark antiguo que caen con los colores del tema y a veces forman ᛖᛁᛏᚱ. Cualquier tecla la cierra. En una terminal, `eitr matrix` la ejecuta allí mismo; `--speed slow|normal|fast` y `--seconds N` cambian su ritmo y duración.

Cuando un monitor conectado admite HDR, Eitr usa Wayland y HDR por defecto para los juegos Proton de Steam con `PROTON_ENABLE_WAYLAND=1`, `PROTON_ENABLE_HDR=1` y `DXVK_HDR=1`. Sin monitor HDR se mantienen los valores existentes. La detección de hardware actualiza la configuración de pantallas generada al listar o cambiar pantallas y antes de cargarla al iniciar sesión o recargar.

Inicia una nueva sesión de escritorio y reinicia Steam para heredar cambios; Steam ya abierto conserva su entorno. Activa HDR dentro del juego; los juegos a pantalla completa pueden cambiar el monitor automáticamente aunque el HDR del escritorio esté desactivado. Algunos juegos pierden la superposición de Steam en Wayland. Para excluir un juego, usa `PROTON_ENABLE_WAYLAND=0 %command%` en sus opciones de lanzamiento de Steam.

Para calibrar un juego, ajusta su brillo máximo o de pico al pico HDR que indican las especificaciones de tu monitor (un monitor DisplayHDR 400 llega a unos 400 nits) y luego ajusta el blanco de papel o el brillo general a tu gusto. Si las zonas claras pierden detalle, baja el pico; si la imagen se ve apagada, sube el blanco de papel.

Los navegadores usan HDR solo cuando el HDR del escritorio está activado para su monitor; nunca lo activan automáticamente. Los juegos HDR en pantalla completa siguen cambiando automáticamente cuando el HDR del escritorio está desactivado. La reproducción HDR en el navegador también depende de su compatibilidad y configuración.

## Recordatorios por voz

Mantén **SUPER + Shift + D**, habla y suelta, o escribe en Principal > Herramientas > Recordatorios > Dile al asistente…. Eitr transcribe localmente con el modelo sin conexión del dictado y consulta al asistente elegido en Desarrollo > IA > Asistente predeterminado. Solo la transcripción y el contexto de los recordatorios van a su proveedor; el audio queda local y se elimina tras transcribirlo.

El asistente funciona sin ventana por la vía de solo lectura de Eitr. Eitr valida su JSON y ejecuta las acciones; el asistente no recibe herramientas para cambiar nada. Con Ollama (Desarrollo > IA > Asistente predeterminado), la transcripción nunca sale de este PC.

Di «Recuérdame llamar mañana a las 15:00» o «Dentista el 30 de octubre a las 15:00, avisa 30 minutos antes». Las citas avisan una hora antes por defecto (o con el margen indicado) y a la hora del evento; los recordatorios simples solo a su hora. Si faltan datos o hay ambigüedad, se abre un terminal con opciones numeradas completas.

Escribe el número o tu propia respuesta, o díctalo con SUPER + D; Esc cancela. Una fecha sin hora abre el reloj con cualquier asistente. Una notificación muestra el resultado. También puedes pedir listar o cancelar recordatorios.

Nuevo recordatorio acepta `tomorrow 15:00`, días de la semana en inglés, `2026-10-30 09:00`, `Oct 30 15:00`, `9am`, `in 5 minutes` y `every 29th`. Pon entre comillas las fechas con espacios en la CLI. Cada aviso tiene su temporizador; cancelar los elimina todos. Los avisos perdidos aparecen al iniciar sesión. Una fecha sin hora, escrita o hablada, abre un reloj pequeño: escribe una hora de 24 horas en HH:MM; Retroceso borra el último dígito y las flechas ajustan horas o minutos; Enter confirma la hora y Esc cancela.

Los avisos de recordatorios suenan brevemente, salvo con No molestar. El calendario marca los días con eventos; pulsa un día para ver horas y títulos, actualizados al instante. Cada recordatorio de la lista tiene un botón de papelera: púlsalo dos veces para eliminar un recordatorio único, o elige Esta (solo la próxima ocurrencia) o Todas en uno repetido.

Esc, un clic en otro lugar o unos segundos sin actividad conservan el recordatorio.

Los recordatorios recurrentes aceptan `every day 08:00`, `every Monday 09:30`, `weekdays 07:00`, `every Monday and Thursday 09:30`, `every week`, `every month on the 15th` y `every year` (con hora). Use comillas: `eitr remind "every day 08:00" Stretch`. El asistente admite intervalos, fecha final o número de ocurrencias. Las fechas inexistentes usan el último día del mes. Se conservan la hora local y las alertas relativas. Solo la próxima ocurrencia tiene temporizadores; tras un apagado se muestra un aviso perdido y se omiten las ocurrencias pasadas, que cuentan para el límite.

La lista muestra la próxima hora y la regla. Cancele una ocurrencia o toda la serie: `eitr remind cancel ID occurrence` o `eitr remind cancel ID series`. El calendario marca los días y muestra ↻ sin cambiar de altura.

Las notificaciones de recordatorios, incluidos los avisos pendientes, ofrecen **Posponer 5 min**, **Posponer 10 min**, **Posponer 1 hora** y **Descartar** en la ventana emergente y el historial. Posponer programa un recordatorio independiente de una sola vez con el mismo texto a partir del clic; los recordatorios recurrentes conservan su horario. Descartar cierra el aviso. Las acciones están disponibles hasta 24 horas; después, la notificación caduca.

**Principal > Herramientas > Recordatorios > Fuentes de calendarios > Añadir calendario…** muestra un calendario de Google, Outlook u otro calendario iCal en el panel del calendario, de solo lectura y sin iniciar sesión. Elige el proveedor: Google y Outlook abren sus ajustes en el navegador. En Google, copia Configuración de mis calendarios > Integrar el calendario > Dirección secreta en formato iCal; en Outlook, publica un calendario en Configuración > Calendario > Calendarios compartidos y copia su vínculo ICS.

Pega la dirección (`https://` o `webcal://`) y ponle nombre al calendario. Cualquiera con esa dirección puede leer el calendario, así que Eitr la guarda en un archivo privado y nunca la muestra en menús, notificaciones ni registros; restablece la dirección secreta en el proveedor si se filtra. Los calendarios se actualizan al iniciar sesión, cada 15 minutos y al abrir el panel del calendario (como mucho una vez por minuto).

Los eventos desde la semana pasada hasta dentro de 60 días aparecen junto a los recordatorios con el nombre del calendario y sin papelera: cámbialos en Google u Outlook. Los eventos con hora avisan al empezar con el sonido de los recordatorios; los de todo el día no avisan. Se muestran las repeticiones diarias, semanales, mensuales (un día del mes o un día de la semana como el último viernes) y anuales; las reglas más raras muestran solo su primer evento.

En el menú Fuentes de calendarios, Enter actualiza un calendario al momento y Supr lo quita tras confirmar. La sincronización en ambos sentidos (crear o editar eventos del proveedor) no está disponible. La terminal permanece abierta mientras copias el enlace en el navegador; Enter en la revisión lo añade y Esc cancela.

## Reloj

Abre Reloj desde Aplicaciones (**SUPER + Space**), Walker (Principal > Herramientas > Reloj), Centro de control > Herramientas > Abrir Reloj o pulsando el anillo de un temporizador junto al reloj de la barra. Es un pequeño cronógrafo: una vuelta de la esfera es una hora, y el selector de abajo cambia entre Temporizadores, Cronómetro, Focus y Alarmas. Escape lo cierra (o antes sale de un temporizador que estés ajustando) y recuerda la última página vista en la sesión. El estado se guarda de forma atómica en `$XDG_STATE_HOME/eitr/clock.json` para que temporizadores, cronómetro y sesiones de concentración sobrevivan al reinicio de la barra; los temporizadores vencidos mientras la barra estaba cerrada aparecen finalizados y notifican una sola vez al iniciar.

- **Temporizadores:** Arrastra la aguja por la esfera para fijar una duración (cada vuelta extra suma una hora), o desplaza la rueda sobre la esfera, usa las flechas (un minuto) y Re Pág/Av Pág (diez minutos), o pulsa 1, 5, 10 o 25 min; añade un nombre opcional y pulsa Iniciar o Enter. Cada temporizador es entonces un anillo en la esfera, ordenado por tiempo restante; pulsa uno en la lista para verlo en el centro con pausa/reanudación, reinicio y eliminación. **Nuevo temporizador** ajusta otro. Al terminar suenan una vez (salvo en No molestar) y muestran una notificación crítica con **Reiniciar**.
- **Cronómetro:** Inicia, pausa, reanuda, marca vueltas y reinicia con precisión de décimas. La aguja da una vuelta por minuto y cada vuelta marcada deja un punto en el borde de la esfera; las vueltas se muestran con la más reciente primero y la diferencia respecto a la anterior.
- **Focus:** Alterna intervalos de trabajo y descanso con contador de rondas, pausa/reanudación, salto de descanso y avisos de cambio. Las duraciones siguen Configuración > Focus. El enfoque y el descanso son arcos en la esfera, y la aguja muestra en qué punto va la sesión.

- **Alarmas:** Añade una alarma con hora, nombre y sonido. Elige los días de repetición o déjalos sin marcar para que suene una sola vez y se desactive al sonar. Al guardarla, la alarma se activa; usa el interruptor de la lista para activarla o desactivarla. Al eliminarla, pulsa Enter para confirmar o Esc para cancelar. El sonido se reproduce en No molestar, en Focus y con la sesión bloqueada. Los controles aparecen en todas las pantallas al desbloquear. Pulsa Enter o Esc para detener la alarma, o Espacio o S para posponerla diez minutos. Si suena diez minutos, se detiene y deja un aviso de alarma perdida. Una alarma no despierta un PC suspendido.

## Plugins

Un plugin es un repositorio Git con scripts, entradas de Walker, piezas visuales opcionales (mosaicos, paneles, widgets de escritorio y elementos de la barra) y, opcionalmente, un servicio de usuario; un repositorio puede contener varios plugins. Un plugin se ejecuta como tú, con todos los permisos de tu cuenta: puede leer tus archivos, claves SSH y datos del navegador, enviarlos a cualquier lugar y mantenerse en ejecución.

Eitr no ha revisado su código; el código es de su autor, no de Eitr, y cada entrada de plugin lo indica, por ejemplo Plugin de Ada · no revisado por Eitr. Añade solo plugins de personas y repositorios en los que confíes.

Los plugins pueden declarar `packages`: hasta 32 nombres simples y únicos de paquetes de repositorios oficiales de Arch habilitados o `[eitr]`, nunca AUR, URL ni archivos locales. La revisión muestra los paquetes instalados y los que faltan; los desconocidos impiden instalar. Tras aprobar, Eitr solicita la contraseña de administrador mediante el diálogo del sistema polkit e instala solo los paquetes que faltan. Las actualizaciones que añaden paquetes también requieren revisión. Al eliminar el plugin, puedes quitar sus paquetes instalados y las dependencias que trajeron, listados primero por completo, solo mientras nada más los necesite ni los use de forma opcional; se conservan los instalados explícitamente o necesarios para otro plugin.

Principal > Instalar > Plugins > Añadir plugins pide una URL Git HTTPS o, para un repositorio privado, una SSH como `git@github.com:you/plugin.git` (usa tus claves SSH a través del agente). Añadir requiere dos confirmaciones, ambas con No por defecto. Primero, antes de descargar nada, una página de seguridad explica estos riesgos; pulsa Enter para descargar el plugin y revisarlo.

Después, la revisión empieza con el aviso de confianza y las advertencias (un servicio en segundo plano que se inicia en cada sesión, archivos binarios), seguidos del autor del manifiesto, repositorio, commit exacto, autor y fecha de Git, versión, número de archivos ejecutables y entradas. Pulsa Enter para instalar; Esc cancela en cualquiera de los dos pasos.

Nada del plugin se ejecuta antes de la aprobación. `eitr plugin add URL` hace las mismas dos preguntas (Enter continúa, Esc cancela) y se niega a funcionar sin terminal. Principal > Instalar > Plugins > Plugins instalados muestra sus acciones; escribir en Herramientas también las busca. El menú vacío muestra Ningún plugin instalado.

El catálogo instala y actualiza plugins dentro de la ventana. Las tarjetas Oficial y Comunidad abren detalles con imágenes, vídeos y componentes. Los vídeos empiezan silenciados y se detienen al cerrar. Instalar y Actualizar muestran fuente, commit completo, autor, archivos, comandos, avisos y cambios; la revisión opcional por IA aparece como texto.

Los plugins tienen todos los permisos de tu cuenta. Enter confirma y Escape cancela. Se instala exactamente el commit revisado; Comunidad usa el commit fijado en el índice. La revisión caduca en 15 minutos y se descarta al cerrar el catálogo. Instalados > Añadir desde una dirección Git acepta HTTPS o SSH para plugins y temas de datos, sin terminal.

La tarjeta al pie de la barra lateral de Eitr Store muestra si se están buscando actualizaciones, cuántas hay disponibles o cuándo se hizo la última comprobación. Ábrela para ver las actualizaciones de todas las categorías. Todas las filas empiezan seleccionadas. Expande una fila para ver las versiones, los commits recientes y los nuevos permisos, paquetes, servicios o hooks de los plugins. Usa **Actualizar selección** para las filas marcadas o «Actualizar» para un elemento. Cada plugin abre su propia revisión del commit antes de instalarse. Usa Arriba y Abajo para moverte, Espacio para cambiar la selección y Derecha o Enter para expandir una fila. Atrás o Escape vuelve a la vista anterior.

En la revisión de instalación, pulsa A para pedir a tu asistente predeterminado que revise una copia temporal del repositorio como texto, sin herramientas. Ollama y Claude pueden revisar plugins; si el asistente predeterminado no es compatible, la revisión indica su nombre. Claude envía el texto a su proveedor; Ollama lo mantiene en este equipo.

Desplaza el informe con PgUp/PgDn. La IA puede pasar por alto problemas: es un consejo, no una aprobación, y la advertencia sobre permisos completos sigue vigente. Enter instala y Esc cancela, incluso durante la comprobación. Los errores, las respuestas vacías y el límite de 180 segundos mantienen disponible la revisión normal.

Nada se instala automáticamente.

Actualización del sistema solo comprueba nuevos commits de plugins, incluso cuando los paquetes están al día, e indica la cantidad y dónde actualizar. No revisa ni actualiza plugins; los errores de red se ignoran en silencio. Usa **Actualizar plugins** en **Centro de control > Plugins**, junto a Añadir plugins, o **Plugins > Actualizar plugins**, o ejecuta `eitr plugin update`.

El botón y la fila «Actualizar plugins» solo aparecen cuando la última comprobación encontró una actualización. La marca ↑ en la fila y «Actualización disponible» en los detalles reflejan la última comprobación del commit aprobado. La acción separada conserva los diffs, avisos de riesgo y confirmaciones por plugin.

Cada actualización empieza con un resumen: commit anterior y nuevo, asuntos de los commits, archivos modificados con líneas añadidas y eliminadas, y señales de RIESGO para un servicio en segundo plano añadido, cambiado o eliminado, cualquier cambio del manifiesto, archivos ejecutables nuevos o modificados, archivos binarios y commits de un autor distinto al del commit aprobado.

Pulsa `d` para leer el diff completo en un paginador (`delta` si está instalado; si no, `less -R`), Enter para actualizar, o Esc para mantener la versión actual. Si el historial se reescribió y el commit aprobado ya no forma parte del nuevo, Eitr no actualiza automáticamente y explica por qué; elimina el plugin y añádelo de nuevo si sigues confiando en él.

Las actualizaciones no interactivas omiten plugins. Plugins > Plugins instalados > el plugin ofrece Actualización y Eliminar; eliminar pide confirmación y borra archivos, entradas y servicio. Si el plugin guardó datos en `~/.local/share/eitr/plugin-data/<id>/` (como modelos descargados), eliminarlo muestra su tamaño y pregunta si borrarlos también; Esc, o dejar apagado el interruptor de la Tienda, los conserva para una reinstalación posterior. Los mismos flujos están disponibles con `eitr plugin list`, `eitr plugin add URL`, `eitr plugin update [ID]` y `eitr plugin remove ID`.

Eitr incluye una lista de bloqueo de plugins dentro del paquete firmado `eitr-desktop`, así que la firma del paquete de pacman la protege. Cada entrada indica un repositorio, un commit o un id de plugin, con un motivo. Se rechaza añadir o actualizar un plugin bloqueado. Un plugin instalado que pasa a estar bloqueado se detiene: sus entradas salen de Plugins > Plugins instalados, no se puede iniciar, su servicio se detiene y se desactiva, y una sola notificación lo nombra junto con el motivo, con un botón Eliminar.

Plugins > Plugins instalados lo marca como bloqueado y, al seleccionarlo, lo elimina. Sus archivos nunca se borran automáticamente. Para denunciar un plugin dañino, abre `https://github.com/eitr-org/eitr/issues/new?template=malicious-plugin.yml`; nunca pegues contraseñas, tokens ni claves en la denuncia. Un perfil de organización también puede desactivar los plugins o permitir solo los repositorios de una lista (consulta Perfiles de organización).

Los plugins residen solo en `$XDG_DATA_HOME/eitr/plugins/<id>/` (por defecto `~/.local/share/eitr/plugins/`); las aprobaciones en `$XDG_STATE_HOME/eitr/plugins.json`. Los servicios usan `$XDG_CONFIG_HOME/systemd/user/eitr-plugin-<id>.service` con `NoNewPrivileges=yes`, así que no pueden obtener privilegios mediante programas como sudo. Nunca uses sudo. Las actualizaciones validan un candidato separado y conservan el commit aprobado si se rechazan o fallan. Un plugin puede modificar tus archivos mientras se ejecuta; eliminarlo no deshace esos cambios.

### Referencia del manifiesto

Versión 1: La raíz contiene `eitr-plugin.json`. Solo se aceptan estas claves: `id` (letras minúsculas y dígitos separados por guiones simples), `name`, `description` (hasta 72 caracteres), `author`, `version`, `rows` (1–20; 0–20 con `ui`) y los campos opcionales `service`, `schemaVersion`, `packages` y `hooks`. Cada entrada requiere `title`, `description` (ambos hasta 72 caracteres) y `run`; admite `icon` y `arguments` (lista de cadenas fijas) opcionales.

Un servicio solo acepta `run` y `arguments` opcional. Los comandos usan argv, nunca cadenas de shell. `run` debe indicar un ejecutable dentro del repositorio: se rechazan rutas absolutas, `..` y cualquier enlace simbólico dentro del plugin. Se rechazan claves JSON desconocidas o duplicadas. No se inicializan submódulos.

El ejemplo en `distro/plugins/example/` contiene manifiesto y `notify.sh`, una acción de notificación, un hook de tema y ningún servicio. Cópialo a tu repositorio Git, crea un commit y publica una URL Git HTTPS para probar la instalación completa. Se distribuye como documentación; no se instala automáticamente. Para widgets de escritorio y plugins visuales, la colección oficial en `https://github.com/eitr-org/eitr-plugins` incluye Visualizer, Notes y Hardware.

Declara `schemaVersion: 1` para manifiestos de scripts o `schemaVersion: 2` para la sección opcional `ui` descrita abajo. Los antiguos sin versión siguen como v1, con un aviso en la revisión; las versiones superiores a 2 requieren un Eitr más reciente. La guía para autores `distro/PLUGINS.md` (instalada como `PLUGINS.md`) define el contrato estable de la versión 1.

Los plugins pueden declarar hooks `theme-changed`, `wallpaper-changed`, `after-update` y `login`. La actualización del sistema espera a que terminen sus hooks antes de recargar la barra. Los demás eventos ejecutan sus hooks en segundo plano y el de inicio de sesión se ejecuta una vez por sesión de escritorio. Cada hook tiene un límite de 30 segundos. Los fallos se registran en `$XDG_STATE_HOME/eitr/plugin-hooks.log` y nunca hacen fallar la acción. La revisión enumera los hooks; añadirlos o cambiarlos genera indicadores RISK en las actualizaciones. La lista de bloqueo y las políticas de organización también se aplican a los hooks.

### Plugins visuales

El esquema versión 2 puede añadir mosaicos a **Centro de control > General > Plugins** y paneles abiertos desde ellos. Pueden seguir los colores, fuentes y esquinas de Eitr; los elementos de barra se colocan en la barra al instalar el plugin, y los widgets aparecen cuando los añades. La revisión enumera todos los archivos QML y su código completo antes de instalar.

Las actualizaciones muestran un diff desplazable y el QML candidato antes de aprobar; los cambios QML generan avisos RISK. QML no es un entorno aislado: se ejecuta dentro de la barra con todos tus permisos. Confía en el autor; el cargador no aísla bucles ni fallos nativos.

Tras instalar, actualizar o eliminar un plugin, la barra se recarga automáticamente cuando está inactiva. Espera a que cierres la Tienda.

Un error de carga sustituye el contenido por un aviso y se registra en `$XDG_STATE_HOME/eitr/plugin-ui.log`. Tras tres errores de carga o comunicados, se desactivan los componentes visuales del plugin, incluso tras actualizarlo. Elige **Reactivar** en Centro de control > Plugins, o ejecuta `eitr plugin enable-ui ID`. Antes del límite, cierra y vuelve a abrir General para reintentar.

Acciones, hooks y servicios son independientes. Plugins aparece después de las secciones existentes de General. Los paneles sustituyen los mosaicos con un título y una flecha para volver; Atrás o Escape vuelve a los mosaicos y otro Escape cierra el Centro de control. Los paneles altos se desplazan dentro de la subvista.

El ejemplo v2 incluye un mosaico Hello y un panel de estado. Los plugins v1 siguen siendo compatibles sin cambios. El esquema y la API limitada de estilo/datos están en `distro/PLUGINS.md`; la API es una interfaz compatible, no una barrera de seguridad.

Un plugin de esquema v2 puede solicitar `audio-spectrum`. La revisión indica que solo lee niveles del audio del sistema: no se graba ni se envía audio y el anfitrión nunca captura el micrófono. Añadir esta capacidad genera un aviso RISK. Todos los consumidores visibles comparten un proveedor del espectro de reproducción; los plugins solicitan de 8 a 128 barras y hasta 60 fotogramas por segundo.

Un plugin de esquema v2 también puede solicitar `hardware` (lee métricas de CPU, GPU, RAM, almacenamiento y red desde el propio servicio de Eitr solo mientras el widget está visible), lo que genera un aviso RISK en la revisión. Los widgets pueden guardar datos independientes por copia colocada (como color y texto en Notes o diseño Compact/Detailed en Hardware, eliminados al quitarla) y aceptar foco de teclado bajo demanda al hacer clic, soltándolo con Escape o al hacer clic fuera.

Se detiene cuando no hay consumidores visibles. Un comando `dataStream` declarado entrega líneas de texto mientras su componente está visible, con un límite de 60 líneas por segundo y 4096 bytes por línea. La revisión muestra el comando y los cambios generan avisos RISK. Los componentes ocultos detienen los flujos y los grupos de procesos hijos; los fallos se reintentan con espera progresiva.

Los detalles para autores están en `distro/PLUGINS.md`.

### Gestor de plugins y opciones de widgets

**Centro de control > Plugins** muestra cada plugin instalado con icono, autor, versión, descripción y estado. Expande Vista previa para ver su imagen. Activar/Desactivar conserva posiciones y detiene o restaura servicios, filas de Walker, hooks y elementos visuales; usa `eitr plugin enable ID` o `eitr plugin disable ID`. Añadir plugins, Actualizar y Eliminar abren los flujos revisados del terminal; eliminar pide confirmación. General conserva solo los bloques de plugins. Los fallos visuales tienen una acción independiente para reactivar.

Añade un widget a una pantalla tantas veces como quieras: cada copia tiene su propia pantalla, posición, tamaño, rotación y ajustes. Con varias pantallas, Añadir pregunta cuál y muestra primero la pantalla enfocada. Quitar oculta un elemento de barra y las actualizaciones lo mantienen oculto. Editar posición eleva temporalmente la copia sobre las ventanas: arrastra el título o el tirador de tamaño, después Listo o Esc. El movimiento es continuo; al soltar se ajusta al espacio del escritorio y se guarda. La tarjeta de cada copia en Plugins y su menú de clic derecho (en un widget detrás de ventanas, o en cualquiera durante la edición) ofrecen los mismos ajustes: Editar posición, Duplicar (una copia nueva arriba a la izquierda de la pantalla), tamaño (90% / 110%, manteniendo proporción y centro dentro de la pantalla), Ancho completo, Rotación (un control deslizante que se ajusta a cuartos de vuelta a menos de 3°, giros de 45° y Restablecer), Pantalla (al moverla conserva tamaño y ajustes), fondo Panel/Transparente, Mostrar sobre las ventanas, opciones del plugin y Quitar del escritorio.

Ancho completo usa el mayor tamaño proporcional que cabe. Los widgets sobre ventanas dejan pasar clics; sus opciones están en Plugins. Editar widgets en esa página o Walker hace todos interactivos hasta Listo o Esc (`plugin-widgets edit` / `done` por IPC). Los monitores desconectados conservan sus posiciones.

Los fondos transparentes no tienen color, borde ni desenfoque del anfitrión; los tiradores de edición siguen visibles. Los nuevos plugins v2 requieren icono PNG/SVG cuadrado (hasta 512 KiB, PNG de 64–1024 px); las vistas previas opcionales son PNG/JPEG de hasta 2 MiB y 3840 px por eje, y homepage usa HTTPS. Los plugins antiguos sin icono usan un símbolo genérico y una nota de revisión. La API ofrece `api.setMenu([{id, text, checked, group}])` y `api.menuTriggered(id)` para opciones como Wave/Bars. Consulta `distro/PLUGINS.md`.

Los autores eligen colores, imágenes, shaders y animaciones. Las ayudas de tema (`api.palette`, color0–15, roles con nombre, fuentes, tamaños, radio y `themeChanged`) son opcionales. Widgets y paneles usan `surface: "none"` por defecto; `"panel"` elige el fondo de Eitr. Una elección explícita guardada del widget prevalece; si no existe, se aplica la declaración.

El Centro de control conserva su marco exterior sin decorar el lienzo del plugin. `header: false` oculta la cabecera; Atrás/Escape siguen funcionando. Los mosaicos usan `look: "eitr"` por defecto; `"custom"` dibuja todo el espacio fijo, con activación y anillo de foco del host. La barra no añade tinte ni relleno al pasar el puntero.

Las imágenes QML relativas se resuelven en el directorio del plugin. Se mantienen límites, reloj centrado, revisiones, capacidades y gestión de fallos. El ejemplo muestra ambos estilos.

## Atajos y reglas de ventanas

En Configuración > Atajos, busca una acción o tecla, elige Editar y pulsa la combinación.
Escape cancela; Retroceso pide confirmar la desactivación. Los conflictos ofrecen Intercambiar
o Cancelar. Las filas modificadas muestran el valor predeterminado y Restablecer; Restablecer todo
restaura todos los valores. SUPER + M (bloqueo) y D / SUPER + D / SUPER + SHIFT + D (soltar dictado) están reservados.
Los atajos del ratón no cambian. Aprender > Atajos muestra las teclas efectivas; el manual muestra las predeterminadas.

Configuración > Reglas de ventanas añade reglas para ventanas abiertas o aplicaciones instaladas
con clase conocida. Elige una aplicación y configura flotante, espacio de trabajo (1–10,
`name:NAME` o `special:NAME`), tamaño (dos valores positivos en píxeles o porcentajes hasta 100%)
y opacidad (0.2–1.0). La clase y el título opcional coinciden exactamente. Edita o elimina
con confirmación. Las reglas personales siguen a las de Eitr; vuelve a abrir la aplicación para comprobar la posición inicial.

El selector de aplicaciones muestra los iconos de las entradas de escritorio, con un icono de ventana genérico como alternativa. La clase aparece debajo del nombre solo cuando es diferente.

Las opciones permanecen en este PC en `~/.config/eitr/keybinds.json` y `window-rules.json`
(o `$XDG_CONFIG_HOME/eitr`). Los ayudantes generan `hypr/keybinds.lua` y
`hypr/window-rules.lua` y recargan Hyprland tras cada cambio. Las actualizaciones los conservan.
Las proyecciones Lua ausentes o inválidas usan los valores predeterminados. Quitar todos los cambios elimina la proyección.

## Windows en Eitr

Eitr puede ejecutar una máquina virtual local de Windows dentro de un contenedor QEMU/KVM `dockur/windows` y mostrar el escritorio completo de Windows en una ventana de FreeRDP 3 con resolución dinámica, portapapeles compartido, sonido y una carpeta compartida (`~/Windows` — **Explorador de archivos > Este equipo > Windows en &lt;nombre del equipo&gt;**, `\\tsclient\Windows`). Windows puede abrir, cambiar y borrar todo lo que hay en esa carpeta, así que la configuración la muestra en la revisión con cuántos elementos contiene ya y rechaza un `~/Windows` que sea un enlace.

Inicia la configuración desde **Walker > Instalar > VM de Windows > Configurar Windows** o ejecuta `eitr-windows install`. Tras comprobar el equipo, el asistente descarga Windows de Microsoft (varios GB) y lo instala en segundo plano (normalmente de 20 a 40 minutos). Al terminar la configuración, la instalación se abre en el navegador. Para volver a verla, elige **Ver instalación** en la ventana de Windows o en **Configuración > VM de Windows**, que también muestran el progreso, o ejecuta `eitr-windows watch`; `eitr-windows status` lo muestra en una terminal. Windows aparece en `SUPER+Space` al empezar la instalación, y abrirlo antes de que termine muestra la instalación. **Eliminar Windows** quita la entrada.

Elige Windows en `SUPER+Space` para abrir la ventana de Windows. Muestra si Windows está en ejecución y la memoria, los núcleos de CPU y el disco que usa. Intro abre Windows, S lo detiene y Esc cierra la ventana. **Cambiar recursos** (R o `eitr-windows resources`) cambia la memoria, los núcleos y el disco tras una revisión; el disco solo puede crecer y después extiendes la unidad `C:` en Administración de discos de Windows. Un Windows en ejecución solo se reinicia si lo confirmas. **Reinstalar Windows** (`eitr-windows reinstall`) elimina Windows con las mismas advertencias que Eliminar y luego vuelve a iniciar la configuración. Walker > Instalar > VM de Windows ofrece las mismas acciones.

- Cuando Windows tiene el foco, los atajos de Eitr siguen funcionando. En el cliente SDL de FreeRDP, `Ctrl+Shift+G` envía todas las teclas a Windows, SUPER incluida, y al pulsarlo de nuevo las devuelve a Eitr; `Ctrl+Shift+Enter` alterna la pantalla completa y `Ctrl+Shift+D` desconecta.
- Las instalaciones nuevas usan la zona horaria de Eitr si se reconoce. En instalaciones existentes o si no se reconoce la zona, abre Configuración > Hora e idioma > Fecha y hora en Windows, desactiva la selección automática de zona horaria y elige la tuya.
- FreeRDP guarda el registro en `$XDG_STATE_HOME/eitr/windows-rdp.log` (por defecto, `~/.local/state/eitr/windows-rdp.log`).

### Aplicaciones de Windows

Programas individuales de Windows (como Microsoft Excel, Word o Mapa de caracteres) pueden ejecutarse como ventanas propias en el escritorio de Eitr mediante RDP RemoteApp en la misma VM, compartiendo portapapeles, sonido, resolución dinámica y `~/Windows`.

- **Activación:** las instalaciones nuevas activan RemoteApp automáticamente durante la configuración. En una instalación existente, abre **Configuración > VM de Windows** y elige **Activar aplicaciones de Windows** (o ejecuta `eitr-windows apps enable`), abre **Explorador de archivos > Este equipo > Windows en &lt;nombre del equipo&gt;**, haz doble clic en `Enable Windows Apps.cmd` y acepta el aviso de administrador. Guarda tu trabajo antes de continuar. El script desactiva el inicio de sesión automático y cierra tu sesión 15 segundos después de activar RemoteApp. Las aplicaciones solo se abren si nadie ha iniciado sesión en el escritorio de Windows.
- Si la aplicación se conecta pero no aparece ninguna ventana, cierra la sesión del escritorio de Windows (Inicio > cuenta > Cerrar sesión) e inténtalo de nuevo.
- Las aplicaciones de la Store como el nuevo Bloc de notas aparecen atenuadas en ventanas individuales. Los programas clásicos como Mapa de caracteres, PowerShell ISE y Edge funcionan.
- Las aplicaciones de Windows comparten una conexión. Al abrir otra aplicación, las ventanas abiertas permanecen en su sitio.
- **Detectar y mostrar aplicaciones:** con Windows en marcha, elige **Actualizar aplicaciones** en **Configuración > VM de Windows** (o ejecuta `eitr-windows apps refresh`) para buscar programas instalados y extraer iconos. Usa el interruptor de cada aplicación para añadir o quitar su entrada `Windows · <App>` en `SUPER+Space`. Ocultar una aplicación o eliminar Windows quita sus accesos; no se ofrecen acciones de desinstalación para estas filas.
- **Abrir aplicaciones y archivos:** abrir una aplicación de Windows inicia la VM si hace falta y la lanza directamente (`eitr-windows app <id> [file...]`). Los archivos de Linux dentro de `~/Windows` se traducen a `\\tsclient\Windows\...`; los archivos fuera de `~/Windows` se rechazan sin copiarse a escondidas. Las ventanas RemoteApp activas impiden que el temporizador de inactividad apague Windows.
- **Sesiones de escritorio y aplicaciones:** varias aplicaciones de Windows pueden ejecutarse juntas en una misma sesión RemoteApp, mientras que el escritorio completo de Windows y RemoteApp entran en conflicto para la misma cuenta. Cierra una sesión antes de abrir la otra o pasa `--close-desktop` / `--close-apps`.

### Requisitos y acceso a Docker

- **Virtualización:** la virtualización por hardware (`/dev/kvm`, Intel VT-x o AMD-V/SVM) debe estar activada en el firmware. La configuración se detiene si falta `/dev/kvm` o no tiene permisos.
- **Espacio en disco:** 64 GB para Windows más 10 GB de reserva libre (al menos 74 GB libres en `~/.local/share/eitr/windows/`).
- **Docker:** Eitr incluye `docker` y `docker-compose`, pero deja `docker.service` desactivado por defecto porque pertenecer al grupo `docker` equivale a tener acceso root. Antes de configurar Windows, instala Docker sin root (`dockerd-rootless-setuptool.sh install`) o activa `docker.service`, añade tu usuario al grupo `docker` y vuelve a iniciar sesión.
- **Cliente de pantalla:** FreeRDP 3 (`freerdp`) viene incluido en los paquetes de escritorio de Eitr. Las aplicaciones individuales de Windows usan preferentemente el cliente X11 de `eitr-freerdp-rail`. Si no está disponible, usan `xfreerdp3` de `freerdp`. Arrastra un borde para cambiar el tamaño de la ventana. Al maximizarla, queda espacio para la barra del escritorio en el monitor activo al abrir la aplicación. Las ventanas principales se organizan en mosaico como las de otras aplicaciones, mientras que los diálogos y las ventanas emergentes flotan.

### Licencia, uso de RAM y apagado por inactividad

- **Ediciones y licencia:** La configuración elige de forma predeterminada Windows 11 Pro sin activar (funciona sin límite de tiempo, con marca de agua y personalización bloqueada hasta que compres e introduzcas una clave); también se ofrece Windows 10 Pro, marcado sin soporte desde octubre de 2025. Usar Windows requiere una licencia válida según los términos de Microsoft; Eitr no proporciona ni elude ninguna licencia. Microsoft Office y otros programas comerciales necesitan su propia activación.
- **Memoria:** una VM de Windows ocupa varios GB de RAM mientras está en marcha. El asistente usa 6 GB por defecto y limita la RAM y los núcleos de CPU a la mitad del equipo; los equipos con menos de 16 GB de RAM muestran un aviso durante la configuración.
- **Detención automática por inactividad:** `eitr-windows-idle.timer` comprueba cada dos minutos y detiene el contenedor tras 15 minutos sin ninguna sesión RDP activa para no retener memoria sin uso.
- **Puertos locales y eliminación:** RDP (`3389`) escucha solo en `127.0.0.1`, igual que el visor web (`8006`), que solo está disponible desde el inicio de la instalación hasta que Windows se detiene por primera vez. Las credenciales y archivos Compose se guardan localmente con permisos `0600` y nunca aparecen en argumentos de procesos persistentes. Eliminar Windows (`eitr-windows remove`) pide dos avisos y una confirmación escrita; borra el contenedor y `~/.local/share/eitr/windows/`, pero conserva `~/Windows`.

### Límites

Windows funciona con gráficos virtuales y sin passthrough de GPU. Está pensado para aplicaciones de escritorio y ofimática, no para juegos 3D que requieran aceleración por GPU ni programas con antitrampas a nivel de kernel.
