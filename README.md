# Daemons
<p> Un Daemon o demonio es un proceso que se ejecuta en segundo plano y realiza diferentes tareas de manera automática, sin necesitar la intervención constante del usuario. Su función principal es mantenerse activo para supervisar, controlar o administrar determinadas actividades dentro de un sistema. Estos procesos pueden iniciar junto con una aplicación o permanecer funcionando mientras sean necesarios. Generalmente, se encargan de tareas como vigilar otros programas, administrar servicios, detectar errores y responder a determinadas instrucciones. Cuando ocurre algún problema, pueden ejecutar acciones para solucionarlo, dependiendo de cómo estén programados. Los daemons son utilizados en diferentes sistemas operativos y aplicaciones para mantener servicios funcionando continuamente. No cuentan necesariamente con una interfaz gráfica, ya que trabajan internamente. En programación, permiten realizar actividades mientras el usuario utiliza otras funciones del sistema. En nuestro programa, el Proceso B cumple esta función al supervisar el Proceso A y reiniciarlo cuando detecta una falla. por lo que un daemon permite automatizar tareas y mantener el funcionamiento de los servicios sin requerir atención constante. </p>

<p>Monitor y Supervisor de procesos desarrollado en Python, cuya finalidad es supervisar el funcionamiento de una aplicación y comprobar su capacidad de recuperación ante posibles fallas.</p>

### ¿como funciona el programa?
<p> El programa funciona mediante dos procesos principales desarrollados en Python: el Proceso A y el Proceso B. El Proceso A representa una aplicación que se mantiene ejecutándose y enviando mensajes para indicar que funciona correctamente. el Proceso B actúa como supervisor o daemon, encargado de vigilar constantemente el estado del Proceso A. Cuando el usuario inicia el programa, ambos procesos comienzan a trabajar de manera independiente. Si se simula una falla, el supervisor detecta que el Proceso A dejó de funcionar, lo detiene y crea uno nuevo para recuperar la aplicación. Cada vez que ocurre un reinicio, el programa actualiza su contador y registra los eventos en el historial. También permite consultar el estado de los procesos, observar las fallas y reinicios, así como detener el sistema cuando sea necesario. Todo esto se muestra mediante una interfaz gráfica que utiliza diferentes colores para identificar las acciones realizadas. </p>

### Funciones:

- Iniciar procesos: permite ejecutar el Proceso A y el Proceso B para comenzar el funcionamiento y la supervisión del sistema.
- Supervisar la aplicación: el Proceso B revisa constantemente que el Proceso A continúe funcionando correctamente.
- Simular fallas: permite provocar una falla en el Proceso A para comprobar la capacidad de recuperación del supervisor.
- Reiniciar procesos: cuando se detecta una falla, el supervisor crea un nuevo Proceso A y registra cuántas veces se ha reiniciado.
- Consultar el estado: muestra si los procesos están activos o detenidos, además de la cantidad de procesos ejecutados, fallas y reinicios.
- Registrar y controlar eventos: guarda las acciones realizadas en un historial, utilizando colores para distinguir los eventos correctos (verde), las fallas (rojo), las recuperaciones (azul) y las detenciones (amarillo).

### ¿como Trabaja el Daemon?
<p> El Daemon trabaja como un supervisor de los procesos, como se menciono antes supervisa que funcione correctamente y si se frena reinicia el programa automaticamente. </p>

*nota:quise implementarle una interfaz para que sea mas visual, y facil de usar para los usuarios, implemente colores a los mensajes del historial de eventos para ubicar facilmente donde esta el proceso, asi como unas pantallas donde se muestra el estado de los procesos A y B, para mejor comprension.*
