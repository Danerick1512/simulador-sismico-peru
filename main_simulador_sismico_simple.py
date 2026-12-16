import tkinter as tk
from tkinter import messagebox
from math import hypot, exp


class Simulador:
    def __init__(self, raiz):
        self.raiz, self.tarea = raiz, None
        raiz.title("Simulador sísmico educativo - Perú")
        raiz.resizable(False, False)
        tk.Label(raiz, text="SIMULADOR DE SISMOS",
                 font=("Arial", 14, "bold")).pack(pady=12)

        panel = tk.Frame(raiz)
        panel.pack(pady=6)
        self.campos = []
        for i, (titulo, valor) in enumerate([
            ("Magnitud", " "), ("Profundidad (km)", " "),
            ("Distancia (km)", " ")
        ]):
            tk.Label(panel, text=titulo).grid(row=0, column=i, padx=6)
            entrada = tk.Entry(panel, width=12, justify="center")
            entrada.insert(0, valor)
            entrada.grid(row=1, column=i, padx=6, pady=4)
            self.campos.append(entrada)

        tk.Button(panel, text="Simular", command=self.iniciar).grid(
            row=1, column=3, padx=8)
        tk.Button(panel, text="Prevención", command=self.prevencion).grid(
            row=1, column=4, padx=2)

        self.lienzo = tk.Canvas(raiz, width=610, height=245, bg="white")
        self.lienzo.pack(padx=12, pady=10)
        self.lienzo.create_text(305, 115, text="Ingresa los valores y pulsa Simular.")
        self.resultado = tk.Label(raiz, text="Esperando", font=("Arial", 10))
        self.resultado.pack(pady=5)

    def iniciar(self):
        try:
            m, h, d = (float(e.get()) for e in self.campos)
            if not (3 <= m <= 9 and 1 <= h <= 150 and 1 <= d <= 130):
                raise ValueError
        except ValueError:
            messagebox.showerror("Datos inválidos",
                "Magnitud: 3 a 9; profundidad: 1 a 150 km; distancia: 10 a 130 km.")
            return

        if self.tarea is not None:
            self.raiz.after_cancel(self.tarea)
            self.tarea = None

  
        self.t = 0.0
        self.animar()

    def animar(self):
        c = self.lienzo
        c.delete("all")
        c.create_text(305, 22, text="Avance de las ondas hasta una vivienda")
        c.create_oval(77, 117, 91, 131, fill="black")
        c.create_text(84, 148, text="Sismo")

        for y, nombre, color, llegada in [
            (85, "P", "royalblue", self.tp),
            (175, "S", "darkorange", self.ts)
        ]:
            c.create_line(110, y, 475, y, fill="#aaaaaa", width=2)
            x = 110 + 365 * min(self.t / llegada, 1)
            c.create_oval(x - 8, y - 8, x + 8, y + 8, fill=color, outline="")
            c.create_text(145, y - 18, text=f"Onda {nombre}", fill=color)

        color_casa = "#ffd9d9" if self.t >= self.ts else (
            "#fff3c6" if self.t >= self.tp else "#eeeeee")
        c.create_rectangle(495, 106, 551, 163, fill=color_casa, outline="black")
        c.create_polygon(487, 107, 523, 77, 559, 107, fill="#777777")
        c.create_text(523, 185, text="Vivienda")
        c.create_text(305, 220, text=(
            "Llegó onda S" if self.t >= self.ts else
            "Llegó onda P" if self.t >= self.tp else "Ondas en camino"))

        self.resultado.config(text=(
            f"Tiempo: {self.t:.1f} s   |   P: {self.tp:.1f} s   |   "
            f"S: {self.ts:.1f} s   |   Índice relativo: {self.indice:.2f}"))
        if self.t < self.ts + 2:
            self.t += 0.5
            self.tarea = self.raiz.after(55, self.animar)
        else:
            self.tarea = None

    @staticmethod
    def prevencion():
        messagebox.showinfo("Prevención según INDECI",
            "ANTES: Conoce zonas seguras al rededor de tu domicilio "
            "y prepara tu mochila de emergencia.\n\n"
            "DURANTE: Mantén la calma y protégete en una zona segura. "
            "Si el movimiento es muy fuerte, agáchate, cúbrete y sujétate.\n\n"
            "DESPUÉS: Evacúa hacia el punto de reunión indicado cerca de tu domicilio.\n\n"
            "Fuente: www.gob.pe/indeci")


if __name__ == "__main__":
    ventana = tk.Tk()
    Simulador(ventana)
    ventana.mainloop()
