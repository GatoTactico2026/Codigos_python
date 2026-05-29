"""Aplicacion GUI para resolver ecuaciones no lineales.

Este archivo implementa una interfaz en Tkinter que permite resolver
f(x) = 0 con cuatro metodos numericos:
1. Newton-Raphson
2. Secante
3. Biseccion
4. Regla Falsa

Flujo general de la app:
- El usuario captura la funcion, metodo, datos iniciales y error permitido.
- Se valida la entrada para evitar fallos por datos invalidos.
- Se ejecuta el metodo iterativo seleccionado.
- El proceso se detiene cuando el error porcentual <= tolerancia.
- Se imprime el historial de iteraciones y la raiz aproximada.
"""

import math
import tkinter as tk
from tkinter import messagebox, scrolledtext

SAFE_MATH = {name: getattr(math, name) for name in dir(math) if not name.startswith("__")}
SAFE_MATH.update({"abs": abs, "min": min, "max": max, "pow": pow})

EXAMPLES = {
    "Ejemplo 1: x^3 - x - 2": {
        "f": "x**3 - x - 2",
        "df": "3*x**2 - 1",
        "a": "1",
        "b": "2",
        "x0": "1.5",
        "x1": "2.0",
    },
    "Ejemplo 2: x^2 - 4": {
        "f": "x**2 - 4",
        "df": "2*x",
        "a": "1",
        "b": "3",
        "x0": "2.0",
        "x1": "3.0",
    },
    "Ejemplo 3: sin(x) - 0.5": {
        "f": "sin(x) - 0.5",
        "df": "cos(x)",
        "a": "0.5",
        "b": "2.0",
        "x0": "1.0",
        "x1": "1.5",
    },
    "Personalizada": {"f": "", "df": "", "a": "", "b": "", "x0": "", "x1": ""},
}

METHODS = ["Newton-Raphson", "Secante", "Bisección", "Regla Falsa"]


def safe_parse(expr: str):
    """Convierte una expresion de texto en una funcion evaluable f(x).

    Solo se habilitan funciones matematicas seguras definidas en SAFE_MATH.
    Tambien acepta '^' y lo transforma a '**' para comodidad del usuario.
    """
    expr = expr.replace("^", "**")
    if not expr.strip():
        raise ValueError("La función no puede estar vacía.")

    def f(x):
        local = {"x": x}
        return eval(expr, {"__builtins__": None}, {**SAFE_MATH, **local})

    # verify once
    f(1.0)
    return f


def numeric_derivative(f, x, h=1e-6):
    """Aproxima la derivada por diferencia centrada.

    Se usa cuando en Newton-Raphson no se proporciona f'(x).
    """
    return (f(x + h) - f(x - h)) / (2 * h)


def porcentaje_error(x_new, x_old):
    """Calcula el error relativo porcentual entre dos iteraciones."""
    if x_new == 0:
        return abs(x_new - x_old) * 100
    return abs((x_new - x_old) / x_new) * 100


class NonlinearSolverApp(tk.Tk):
    """Ventana principal de la aplicacion.

    Contiene la captura de datos, seleccion de metodo, validaciones y
    visualizacion del procedimiento iterativo en un area de texto.
    """

    def __init__(self):
        super().__init__()
        self.title("Resolver Ecuaciones No Lineales")
        self.geometry("620x560")
        self.resizable(False, False)

        self.example_var = tk.StringVar(value="Ejemplo 1: x^3 - x - 2")
        self.method_var = tk.StringVar(value=METHODS[0])

        self._build_interface()
        self._load_example()

    def _build_interface(self):
        """Construye los componentes visuales y organiza la interfaz."""
        frame_top = tk.Frame(self, padx=12, pady=12)
        frame_top.pack(fill=tk.X)

        tk.Label(frame_top, text="Ecuación f(x):", anchor="w").grid(row=0, column=0, sticky="w")
        self.entry_fx = tk.Entry(frame_top, width=46)
        self.entry_fx.grid(row=0, column=1, columnspan=3, sticky="w")

        tk.Label(frame_top, text="Derivada f'(x) (opcional):", anchor="w").grid(row=1, column=0, sticky="w", pady=(8, 0))
        self.entry_dfx = tk.Entry(frame_top, width=46)
        self.entry_dfx.grid(row=1, column=1, columnspan=3, sticky="w", pady=(8, 0))

        tk.Label(frame_top, text="Ejemplos:", anchor="w").grid(row=2, column=0, sticky="w", pady=(12, 0))
        self.example_menu = tk.OptionMenu(frame_top, self.example_var, *EXAMPLES.keys(), command=lambda _: self._load_example())
        self.example_menu.config(width=38)
        self.example_menu.grid(row=2, column=1, columnspan=3, sticky="w", pady=(12, 0))

        tk.Label(frame_top, text="Método:", anchor="w").grid(row=3, column=0, sticky="w", pady=(12, 0))
        self.method_menu = tk.OptionMenu(frame_top, self.method_var, *METHODS, command=lambda _: self._update_labels())
        self.method_menu.config(width=38)
        self.method_menu.grid(row=3, column=1, columnspan=3, sticky="w", pady=(12, 0))

        self.method_help_label = tk.Label(frame_top,
                                         text="Newton-Raphson: ingresa x0. Secante: ingresa x0 y x1. Bisección y Regla Falsa: ingresa a y b.",
                                         fg="#555", wraplength=520, justify="left")
        self.method_help_label.grid(row=4, column=0, columnspan=4, sticky="w", pady=(8, 0))

        tk.Label(frame_top, text="Valor a (o x0):", anchor="w").grid(row=5, column=0, sticky="w", pady=(12, 0))
        self.entry_a = tk.Entry(frame_top, width=18)
        self.entry_a.grid(row=5, column=1, sticky="w", pady=(12, 0))

        tk.Label(frame_top, text="Valor b (o x1):", anchor="w").grid(row=5, column=2, sticky="w", pady=(12, 0))
        self.entry_b = tk.Entry(frame_top, width=18)
        self.entry_b.grid(row=5, column=3, sticky="w", pady=(12, 0))

        tk.Label(frame_top, text="Error permitido (%):", anchor="w").grid(row=6, column=0, sticky="w", pady=(12, 0))
        self.entry_error = tk.Entry(frame_top, width=18)
        self.entry_error.grid(row=6, column=1, sticky="w", pady=(12, 0))
        self.entry_error.insert(0, "1")

        tk.Label(frame_top, text="Iteraciones máximas:", anchor="w").grid(row=6, column=2, sticky="w", pady=(12, 0))
        self.entry_max_iter = tk.Entry(frame_top, width=18)
        self.entry_max_iter.grid(row=6, column=3, sticky="w", pady=(12, 0))
        self.entry_max_iter.insert(0, "50")

        tk.Button(self, text="Calcular raíz", width=18, command=self.resolver).pack(pady=(8, 6))

        frame_info = tk.Frame(self, padx=12, pady=8)
        frame_info.pack(fill=tk.X)
        tk.Label(frame_info, text="Notas: use valores con cambio de signo para Bisección y Regla Falsa.", fg="#444").pack(anchor="w")
        tk.Label(frame_info, text="Para Newton-Raphson puede dejar la derivada vacía y se usará derivada numérica.", fg="#444").pack(anchor="w")

        tk.Label(self, text="Salida del cálculo:", anchor="w").pack(anchor="w", padx=12)
        self.text_output = scrolledtext.ScrolledText(self, width=74, height=14, wrap=tk.WORD)
        self.text_output.pack(padx=12, pady=(4, 12))
        self.text_output.configure(state=tk.DISABLED)

    def _update_labels(self):
        """Actualiza la ayuda visual segun el metodo seleccionado."""
        method = self.method_var.get()
        if method == "Newton-Raphson":
            hint = "Newton-Raphson: ingresa x0. La derivada es opcional."
        elif method == "Secante":
            hint = "Secante: ingresa dos aproximaciones iniciales x0 y x1."
        else:
            hint = "Bisección y Regla Falsa: ingresa un intervalo [a, b] con cambio de signo."
        self.method_help_label.configure(text=hint)

    def _load_example(self):
        """Carga datos precargados para demostrar tres casos de prueba."""
        selection = self.example_var.get()
        sample = EXAMPLES.get(selection, EXAMPLES["Personalizada"])
        self.entry_fx.delete(0, tk.END)
        self.entry_fx.insert(0, sample["f"])
        self.entry_dfx.delete(0, tk.END)
        self.entry_dfx.insert(0, sample["df"])
        self.entry_a.delete(0, tk.END)
        self.entry_a.insert(0, sample["a"])
        self.entry_b.delete(0, tk.END)
        self.entry_b.insert(0, sample["b"])
        self.entry_error.delete(0, tk.END)
        self.entry_error.insert(0, "1")
        self.entry_max_iter.delete(0, tk.END)
        self.entry_max_iter.insert(0, "50")
        self._update_labels()

    def _append_output(self, text: str):
        """Agrega una linea al area de salida sin permitir edicion manual."""
        self.text_output.configure(state=tk.NORMAL)
        self.text_output.insert(tk.END, text + "\n")
        self.text_output.see(tk.END)
        self.text_output.configure(state=tk.DISABLED)

    def resolver(self):
        """Valida datos de entrada y ejecuta el metodo numerico elegido."""
        self.text_output.configure(state=tk.NORMAL)
        self.text_output.delete(1.0, tk.END)
        self.text_output.configure(state=tk.DISABLED)

        try:
            f_expr = self.entry_fx.get().strip()
            d_expr = self.entry_dfx.get().strip()
            method = self.method_var.get()
            error_tol = float(self.entry_error.get())
            max_iter = int(self.entry_max_iter.get())

            if error_tol <= 0:
                raise ValueError("El porcentaje de error debe ser mayor que 0.")
            if max_iter <= 0:
                raise ValueError("Las iteraciones máximas deben ser un número positivo.")

            f = safe_parse(f_expr)
            df = None
            if d_expr:
                df = safe_parse(d_expr)

            a_raw = self.entry_a.get().strip()
            b_raw = self.entry_b.get().strip()
            if not a_raw:
                raise ValueError("Debe ingresar el valor x0 o a requerido para el método elegido.")

            x_a = float(a_raw)
            x_b = None
            if b_raw:
                x_b = float(b_raw)

            if method != "Newton-Raphson" and x_b is None:
                raise ValueError("Debe ingresar el segundo valor x1, b o el intervalo correspondiente.")

            self._append_output(f"Método: {method}")
            self._append_output(f"Función: f(x) = {f_expr}")
            if d_expr:
                self._append_output(f"Derivada: f'(x) = {d_expr}")
            self._append_output(f"Error permitido: {error_tol}%")
            self._append_output(f"Iteraciones máximas: {max_iter}")
            self._append_output("----------------------------------------")

            if method == "Newton-Raphson":
                result, steps = self._newton(f, df, x_a, error_tol, max_iter)
            elif method == "Secante":
                result, steps = self._secante(f, x_a, x_b, error_tol, max_iter)
            elif method == "Bisección":
                result, steps = self._biseccion(f, x_a, x_b, error_tol, max_iter)
            else:
                result, steps = self._regla_falsa(f, x_a, x_b, error_tol, max_iter)

            for line in steps:
                self._append_output(line)
            self._append_output("----------------------------------------")
            self._append_output(f"Raíz aproximada: {result:.10g}")

        except Exception as exc:
            # Muestra errores de validacion o de calculo sin cerrar la app.
            messagebox.showerror("Error", str(exc))

    def _newton(self, f, df, x0, tol, max_iter):
        """Metodo de Newton-Raphson.

        Formula: x_{n+1} = x_n - f(x_n)/f'(x_n)
        """
        steps = []
        x = x0
        for i in range(1, max_iter + 1):
            fx = f(x)
            dfx = df(x) if df else numeric_derivative(f, x)
            if dfx == 0:
                raise ZeroDivisionError("Derivada cero en el punto x = {:.6g}.".format(x))
            x_next = x - fx / dfx
            err = porcentaje_error(x_next, x)
            steps.append(f"Iteración {i}: x = {x_next:.10g}, f(x) = {fx:.10g}, error = {err:.6g}%")
            if err <= tol:
                return x_next, steps
            x = x_next
        raise RuntimeError("No se alcanzó la tolerancia en {} iteraciones.".format(max_iter))

    def _secante(self, f, x0, x1, tol, max_iter):
        """Metodo de la Secante con dos aproximaciones iniciales x0 y x1."""
        steps = []
        f0 = f(x0)
        f1 = f(x1)
        for i in range(1, max_iter + 1):
            denom = f1 - f0
            if denom == 0:
                raise ZeroDivisionError("División entre cero en la fórmula de la secante.")
            x2 = x1 - f1 * (x1 - x0) / denom
            err = porcentaje_error(x2, x1)
            steps.append(f"Iteración {i}: x2 = {x2:.10g}, f(x1) = {f1:.10g}, error = {err:.6g}%")
            if err <= tol:
                return x2, steps
            x0, x1 = x1, x2
            f0, f1 = f1, f(x1)
        raise RuntimeError("No se alcanzó la tolerancia en {} iteraciones.".format(max_iter))

    def _biseccion(self, f, a, b, tol, max_iter):
        """Metodo de Biseccion.

        Requiere intervalo [a, b] con cambio de signo en f(a) y f(b).
        """
        fa = f(a)
        fb = f(b)
        if fa * fb > 0:
            raise ValueError("El intervalo no encierra una raíz. f(a) y f(b) deben tener signos opuestos.")
        steps = []
        for i in range(1, max_iter + 1):
            c = (a + b) / 2
            fc = f(c)
            err = porcentaje_error(c, a if abs(b - c) > abs(c - a) else b)
            steps.append(f"Iteración {i}: c = {c:.10g}, f(c) = {fc:.10g}, error = {err:.6g}%")
            if err <= tol or fc == 0:
                return c, steps
            if fa * fc < 0:
                b = c
                fb = fc
            else:
                a = c
                fa = fc
        raise RuntimeError("No se alcanzó la tolerancia en {} iteraciones.".format(max_iter))

    def _regla_falsa(self, f, a, b, tol, max_iter):
        """Metodo de Regla Falsa (falsa posicion)."""
        fa = f(a)
        fb = f(b)
        if fa * fb > 0:
            raise ValueError("El intervalo no encierra una raíz. f(a) y f(b) deben tener signos opuestos.")
        steps = []
        for i in range(1, max_iter + 1):
            c = b - fb * (b - a) / (fb - fa)
            fc = f(c)
            err = porcentaje_error(c, a if abs(b - c) > abs(c - a) else b)
            steps.append(f"Iteración {i}: c = {c:.10g}, f(c) = {fc:.10g}, error = {err:.6g}%")
            if err <= tol or fc == 0:
                return c, steps
            if fa * fc < 0:
                b = c
                fb = fc
            else:
                a = c
                fa = fc
        raise RuntimeError("No se alcanzó la tolerancia en {} iteraciones.".format(max_iter))


if __name__ == "__main__":
    app = NonlinearSolverApp()
    app.mainloop()
