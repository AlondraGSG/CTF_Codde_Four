
import multiprocessing
import tkinter as tk
from tkinter import messagebox
import time
import queue

# COLORES DE LA INTERFAZ
FONDO = "#181A1F"
PANEL = "#242830"
PANEL_INTERNO = "#20242B"
TEXTO = "#E5E7EB"
VERDE = "#22C55E"
ROJO = "#EF4444"
AMARILLO = "#F59E0B"
AZUL = "#60A5FA"
GRIS = "#64748B"

# PROCESO A: APLICACIÓN PRINCIPAL
def aplicacion_principal(eventos, numero_proceso):

    eventos.put((
        f"Proceso A: aplicación iniciada. "
        f"Número de proceso: {numero_proceso}.",
        VERDE
    ))

    while True:
        time.sleep(2)

        eventos.put((
            f"Proceso A: aplicación funcionando correctamente. "
            f"Proceso número {numero_proceso}.",
            VERDE
        ))

# PROCESO B: DEMONIO SUPERVISOR
def demonio_supervisor(
    comandos,
    eventos,
    estado,
    reinicios,
    supervisor_activo,
    contador_procesos,
    fallas,
    proceso_fallido,
    proceso_reanudado,
    ultimo_proceso_detenido
):

    aplicacion = None

    supervisor_activo.value = 1

    eventos.put((
        "Proceso B: supervisor iniciado correctamente.",
        VERDE
    ))

    def iniciar_aplicacion():

        nonlocal aplicacion

        contador_procesos.value += 1

        numero_actual = contador_procesos.value

        aplicacion = multiprocessing.Process(
            target=aplicacion_principal,
            args=(eventos, numero_actual)
        )

        aplicacion.start()

        estado.value = 1

        eventos.put((
            f"Proceso A: iniciado correctamente. "
            f"Número de proceso: {numero_actual}.",
            VERDE
        ))

    iniciar_aplicacion()

    while True:

        try:
            comando = comandos.get(timeout=0.2)

        except queue.Empty:
            comando = None

        # SIMULAR UNA FALLA
        if comando == "FALLAR":

            if aplicacion and aplicacion.is_alive():

                proceso_fallido.value = contador_procesos.value

                fallas.value += 1

                eventos.put((
                    f"ALERTA: falla simulada en el Proceso A. "
                    f"Proceso número {proceso_fallido.value}.",
                    ROJO
                ))

                aplicacion.terminate()
                aplicacion.join()

                estado.value = 2

        # DETENER EL SISTEMA
        elif comando == "DETENER":

            eventos.put((
                "Deteniendo el sistema...",
                AMARILLO
            ))

            if aplicacion and aplicacion.is_alive():

                aplicacion.terminate()
                aplicacion.join()

            ultimo_proceso_detenido.value = contador_procesos.value

            estado.value = 0
            supervisor_activo.value = 0

            eventos.put((
                f"Proceso A detenido. Último proceso registrado: "
                f"{ultimo_proceso_detenido.value}.",
                AMARILLO
            ))

            eventos.put((
                "Proceso B detenido.",
                AMARILLO
            ))

            eventos.put((
                f"RESUMEN FINAL | Procesos iniciados: "
                f"{contador_procesos.value} | "
                f"Reinicios: {reinicios.value} | "
                f"Fallas: {fallas.value} | "
                f"Último proceso detenido: "
                f"{ultimo_proceso_detenido.value}.",
                AMARILLO
            ))

            break

        # DETECTAR FALLAS Y REINICIAR
        if aplicacion and not aplicacion.is_alive():

            if estado.value != 0:

                eventos.put((
                    f"Proceso B: falla detectada en el proceso "
                    f"{proceso_fallido.value}.",
                    ROJO
                ))

                eventos.put((
                    "Proceso B: preparando reinicio de la aplicación...",
                    AZUL
                ))

                time.sleep(0.5)

                iniciar_aplicacion()

                reinicios.value += 1

                proceso_reanudado.value = contador_procesos.value

                eventos.put((
                    "PROCESO RECUPERADO CORRECTAMENTE\n"
                    f"Reinicios realizados: {reinicios.value}\n"
                    f"Fallas registradas: {fallas.value}\n"
                    f"Proceso en que ocurrió la falla: "
                    f"{proceso_fallido.value}\n"
                    f"Proceso que continuó la ejecución: "
                    f"{proceso_reanudado.value}\n"
                    f"Último proceso registrado al detener el sistema: "
                    f"{ultimo_proceso_detenido.value}",
                    AZUL
                ))

# INTERFAZ GRÁFICA
class MonitorAplicacion:

    def __init__(self, ventana):

        self.ventana = ventana

        self.ventana.title("Monitor de procesos")
        self.ventana.geometry("950x650")
        self.ventana.configure(bg=FONDO)
        self.ventana.resizable(False, False)

        # Comunicación entre procesos
        self.comandos = multiprocessing.Queue()
        self.eventos = multiprocessing.Queue()

        self.estado = multiprocessing.Value("i", 0)
        self.reinicios = multiprocessing.Value("i", 0)
        self.supervisor_activo = multiprocessing.Value("i", 0)

        # Contadores y registros
        self.contador_procesos = multiprocessing.Value("i", 0)
        self.fallas = multiprocessing.Value("i", 0)
        self.proceso_fallido = multiprocessing.Value("i", 0)
        self.proceso_reanudado = multiprocessing.Value("i", 0)
        self.ultimo_proceso_detenido = multiprocessing.Value("i", 0)

        self.supervisor = None

        self.crear_interfaz()

        self.ventana.protocol("WM_DELETE_WINDOW", self.salir)

        self.revisar_eventos()

    # CREAR INTERFAZ
    def crear_interfaz(self):

        titulo = tk.Label(
            self.ventana,
            text="MONITOR DE PROCESOS",
            font=("Arial", 22, "bold"),
            bg=FONDO,
            fg=TEXTO
        )

        titulo.pack(pady=15)

        # Panel de opciones
        panel_opciones = tk.Frame(
            self.ventana,
            bg=PANEL,
            padx=15,
            pady=12
        )

        panel_opciones.pack(fill="x", padx=20, pady=5)

        tk.Label(
            panel_opciones,
            text="OPCIONES DEL SISTEMA",
            font=("Arial", 12, "bold"),
            bg=PANEL,
            fg=TEXTO
        ).pack(anchor="w", pady=5)

        self.opcion = tk.Entry(
            panel_opciones,
            font=("Arial", 12),
            bg=PANEL_INTERNO,
            fg=TEXTO,
            insertbackground=TEXTO,
            relief="flat"
        )

        self.opcion.pack(fill="x", pady=5)

        tk.Label(
            panel_opciones,
            text=(
                "1. Iniciar proceso y supervisor\n"
                "2. Simular falla de aplicación\n"
                "3. Consultar estado del sistema"
            ),
            font=("Arial", 10),
            bg=PANEL,
            fg=TEXTO,
            justify="left"
        ).pack(anchor="w", pady=5)

        # Botones principales
        botones = tk.Frame(self.ventana, bg=FONDO)
        botones.pack(pady=10)

        self.crear_boton(
            botones, "EJECUTAR", self.ejecutar, AZUL
        ).pack(side="left", padx=7)

        self.crear_boton(
            botones, "DETENER", self.detener, ROJO
        ).pack(side="left", padx=7)

        self.crear_boton(
            botones, "ELIMINAR REGISTROS",
            self.eliminar_registros, GRIS
        ).pack(side="left", padx=7)

        self.crear_boton(
            botones, "SALIR", self.salir, ROJO
        ).pack(side="left", padx=7)

        # Paneles de estado
        paneles = tk.Frame(self.ventana, bg=FONDO)
        paneles.pack(fill="x", padx=20, pady=10)

        panel_a = tk.Frame(
            paneles,
            bg=PANEL,
            padx=15,
            pady=15
        )

        panel_a.pack(
            side="left",
            fill="both",
            expand=True,
            padx=5
        )

        panel_b = tk.Frame(
            paneles,
            bg=PANEL,
            padx=15,
            pady=15
        )

        panel_b.pack(
            side="left",
            fill="both",
            expand=True,
            padx=5
        )

        tk.Label(
            panel_a,
            text="PROCESO A",
            font=("Arial", 13, "bold"),
            bg=PANEL,
            fg=TEXTO
        ).pack()

        self.estado_a = tk.Label(
            panel_a,
            text="DETENIDO",
            font=("Arial", 16, "bold"),
            bg=PANEL,
            fg=ROJO
        )

        self.estado_a.pack(pady=10)

        tk.Label(
            panel_b,
            text="PROCESO B - SUPERVISOR",
            font=("Arial", 13, "bold"),
            bg=PANEL,
            fg=TEXTO
        ).pack()

        self.estado_b = tk.Label(
            panel_b,
            text="INACTIVO",
            font=("Arial", 16, "bold"),
            bg=PANEL,
            fg=GRIS
        )

        self.estado_b.pack(pady=10)

        # Mensaje de ejecución
        self.mensaje = tk.Label(
            self.ventana,
            text="Sistema preparado.",
            font=("Arial", 11),
            bg=FONDO,
            fg=AMARILLO
        )

        self.mensaje.pack(pady=5)

        # Contador numérico de procesos
        self.contador_label = tk.Label(
            self.ventana,
            text="PROCESOS EJECUTADOS: 0",
            font=("Arial", 10, "bold"),
            bg=FONDO,
            fg=AZUL
        )

        self.contador_label.pack(pady=3)

        # Historial
        tk.Label(
            self.ventana,
            text="HISTORIAL DE EVENTOS",
            font=("Arial", 12, "bold"),
            bg=FONDO,
            fg=TEXTO
        ).pack(anchor="w", padx=25, pady=5)

        self.historial = tk.Text(
            self.ventana,
            height=12,
            bg=PANEL_INTERNO,
            fg=TEXTO,
            font=("Consolas", 10),
            relief="flat",
            state="disabled"
        )

        # Etiquetas de colores para el historial
        self.historial.tag_configure("verde", foreground=VERDE)
        self.historial.tag_configure("rojo", foreground=ROJO)
        self.historial.tag_configure("azul", foreground=AZUL)
        self.historial.tag_configure("amarillo", foreground=AMARILLO)
        self.historial.tag_configure("normal", foreground=TEXTO)

        self.historial.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=(0, 15)
        )

    # BOTONES
    def crear_boton(self, padre, texto, funcion, color):

        return tk.Button(
            padre,
            text=texto,
            command=funcion,
            bg=color,
            fg="white",
            font=("Arial", 9, "bold"),
            relief="flat",
            padx=12,
            pady=8,
            cursor="hand2"
        )

    # EJECUTAR OPCIONES
    def ejecutar(self):

        opcion = self.opcion.get().strip()

        if opcion == "1":

            if self.supervisor and self.supervisor.is_alive():

                self.mensaje.config(
                    text="El sistema ya está funcionando.",
                    fg=AMARILLO
                )

                return

            self.reinicios.value = 0
            self.estado.value = 0
            self.supervisor_activo.value = 0

            self.contador_procesos.value = 0
            self.fallas.value = 0
            self.proceso_fallido.value = 0
            self.proceso_reanudado.value = 0
            self.ultimo_proceso_detenido.value = 0

            self.supervisor = multiprocessing.Process(
                target=demonio_supervisor,
                args=(
                    self.comandos,
                    self.eventos,
                    self.estado,
                    self.reinicios,
                    self.supervisor_activo,
                    self.contador_procesos,
                    self.fallas,
                    self.proceso_fallido,
                    self.proceso_reanudado,
                    self.ultimo_proceso_detenido
                )
            )

            self.supervisor.start()

            self.mensaje.config(
                text="Iniciando aplicación y supervisor...",
                fg=VERDE
            )

        elif opcion == "2":

            if self.supervisor and self.supervisor.is_alive():

                self.comandos.put("FALLAR")

                self.mensaje.config(
                    text="Simulando falla del Proceso A...",
                    fg=ROJO
                )

            else:

                self.mensaje.config(
                    text="Primero debes iniciar el sistema.",
                    fg=AMARILLO
                )

        elif opcion == "3":

            self.consultar_estado()

        else:

            self.mensaje.config(
                text="Introduce una opción válida (1, 2 o 3).",
                fg=AMARILLO
            )

        self.opcion.delete(0, tk.END)

    # CONSULTAR ESTADO
    def consultar_estado(self):

        if self.supervisor_activo.value == 1:
            estado_supervisor = "ACTIVO"
        else:
            estado_supervisor = "INACTIVO"

        if self.estado.value == 1:
            estado_aplicacion = "ACTIVO"

        elif self.estado.value == 2:
            estado_aplicacion = "EN RECUPERACIÓN"

        else:
            estado_aplicacion = "DETENIDO"

        mensaje = (
            f"Estado del Proceso A: {estado_aplicacion}\n"
            f"Estado del Proceso B: {estado_supervisor}\n"
            f"Procesos iniciados: {self.contador_procesos.value}\n"
            f"Reinicios realizados: {self.reinicios.value}\n"
            f"Fallas registradas: {self.fallas.value}\n"
            f"Último proceso detenido: "
            f"{self.ultimo_proceso_detenido.value}"
        )

        self.mensaje.config(
            text="Estado del sistema consultado.",
            fg=AZUL
        )

        self.agregar_registro(mensaje, AZUL)

    # DETENER SISTEMA
    def detener(self):

        if self.supervisor and self.supervisor.is_alive():

            self.comandos.put("DETENER")

            self.mensaje.config(
                text="Deteniendo los procesos...",
                fg=AMARILLO
            )

        else:

            self.mensaje.config(
                text="No hay procesos activos.",
                fg=AMARILLO
            )

    # ELIMINAR HISTORIAL
    def eliminar_registros(self):

        self.historial.config(state="normal")
        self.historial.delete("1.0", tk.END)
        self.historial.config(state="disabled")

        self.mensaje.config(
            text="Historial eliminado.",
            fg=AZUL
        )

    # AGREGAR REGISTROS
    def agregar_registro(self, texto, color=None):

        self.historial.config(state="normal")

        colores = {
            VERDE: "verde",
            ROJO: "rojo",
            AZUL: "azul",
            AMARILLO: "amarillo"
        }

        etiqueta = colores.get(color, "normal")

        self.historial.insert(
            tk.END,
            texto + "\n",
            etiqueta
        )

        self.historial.see(tk.END)

        self.historial.config(state="disabled")

    # REVISAR EVENTOS
    def revisar_eventos(self):

        try:

            while True:

                evento = self.eventos.get_nowait()

                if isinstance(evento, tuple):

                    texto, color = evento

                else:

                    texto = evento
                    color = None

                self.agregar_registro(texto, color)

        except queue.Empty:
            pass

        # Actualizar contador numérico
        self.contador_label.config(
            text=f"PROCESOS EJECUTADOS: "
                 f"{self.contador_procesos.value}"
        )

        # Actualizar panel del Proceso A
        if self.estado.value == 1:

            self.estado_a.config(
                text="ACTIVO",
                fg=VERDE
            )

        elif self.estado.value == 2:

            self.estado_a.config(
                text="EN RECUPERACIÓN",
                fg=AMARILLO
            )

        else:

            self.estado_a.config(
                text="DETENIDO",
                fg=ROJO
            )

        # Actualizar panel del supervisor
        if self.supervisor_activo.value == 1:

            self.estado_b.config(
                text="ACTIVO",
                fg=VERDE
            )

        else:

            self.estado_b.config(
                text="INACTIVO",
                fg=GRIS
            )

        self.ventana.after(300, self.revisar_eventos)

    # SALIR DEL PROGRAMA
    def salir(self):

        confirmar = messagebox.askyesno(
            "Salir",
            "¿Deseas cerrar el programa y detener los procesos?"
        )

        if not confirmar:
            return

        if self.supervisor and self.supervisor.is_alive():

            self.comandos.put("DETENER")

            self.supervisor.join(timeout=3)

            if self.supervisor.is_alive():

                self.supervisor.terminate()
                self.supervisor.join()

        self.ventana.destroy()


# FUNCIÓN PRINCIPAL
if __name__ == "__main__":

    multiprocessing.freeze_support()

    ventana = tk.Tk()

    aplicacion = MonitorAplicacion(ventana)

    ventana.mainloop()
