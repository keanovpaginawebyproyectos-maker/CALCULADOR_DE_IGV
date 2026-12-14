import customtkinter as ctk
from decimal import Decimal, InvalidOperation

from core.igv import calcular_igv_desde_base, calcular_igv_desde_total
from ui.theme import (
    AZUL_NOCHE, AZUL_NOCHE_2, AZUL, AZUL_HOVER,
    AZUL_CLARO, BLANCO, BLANCO_SUAVE, GRIS_BORDE
)

ctk.set_appearance_mode("dark")


class CalculadoraIGVApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Calculadora IGV · Perú 18%")
        self.geometry("480x740")
        self.minsize(440, 720)
        self.configure(fg_color=AZUL_NOCHE)

        self._modo = "base"  # "base" | "total"
        self._build_ui()
        self._centrar_ventana()
        self._actualizar_textos_modo()

    # ---------- Centrar ventana ----------
    def _centrar_ventana(self):
        self.update_idletasks()
        ancho = 480
        alto = 740
        pantalla_w = self.winfo_screenwidth()
        pantalla_h = self.winfo_screenheight()
        x = (pantalla_w - ancho) // 2
        y = (pantalla_h - alto) // 2
        self.geometry(f"{ancho}x{alto}+{x}+{y}")

    # ---------- UI ----------
    def _build_ui(self):
        # Título
        ctk.CTkLabel(
            self, text="Calculadora de IGV",
            font=ctk.CTkFont(size=26, weight="bold"), text_color=BLANCO
        ).pack(pady=(26, 2))

        ctk.CTkLabel(
            self, text="Perú · IGV 18% · Criterio SUNAT",
            font=ctk.CTkFont(size=13), text_color=AZUL_CLARO
        ).pack(pady=(0, 16))

        # Selector de modo
        self.seg_modo = ctk.CTkSegmentedButton(
            self, values=["Monto sin IGV (Base)", "Monto con IGV (Total)"],
            command=self._cambiar_modo,
            fg_color=AZUL_NOCHE_2, selected_color=AZUL,
            selected_hover_color=AZUL_HOVER, unselected_color=AZUL_NOCHE_2,
            unselected_hover_color=GRIS_BORDE, text_color=BLANCO,
            font=ctk.CTkFont(size=13, weight="bold"),
        )
        self.seg_modo.set("Monto sin IGV (Base)")
        self.seg_modo.pack(padx=30, pady=(0, 10), fill="x")

        # 📌 Explicación dinámica del modo
        self.frame_explica = ctk.CTkFrame(
            self, fg_color="#132B5C", corner_radius=10,
            border_width=1, border_color=AZUL,
        )
        self.frame_explica.pack(padx=30, pady=(0, 14), fill="x")

        self.lbl_explica = ctk.CTkLabel(
            self.frame_explica, text="",
            font=ctk.CTkFont(size=12), text_color=BLANCO_SUAVE,
            justify="left", wraplength=380,
        )
        self.lbl_explica.pack(padx=14, pady=10, anchor="w")

        # Entrada
        self.lbl_entrada = ctk.CTkLabel(
            self, text="Ingresa el monto (S/)",
            font=ctk.CTkFont(size=13, weight="bold"), text_color=BLANCO
        )
        self.lbl_entrada.pack(padx=30, anchor="w")

        self.entry = ctk.CTkEntry(
            self, placeholder_text="0.00", height=48,
            font=ctk.CTkFont(size=18, weight="bold"),
            fg_color=AZUL_NOCHE_2, border_color=GRIS_BORDE,
            border_width=2, text_color=BLANCO,
            placeholder_text_color=AZUL_CLARO,
        )
        self.entry.pack(padx=30, pady=(6, 4), fill="x")
        self.entry.bind("<Return>", lambda e: self._calcular())

        # Botón calcular
        ctk.CTkButton(
            self, text="Calcular", height=46,
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color=AZUL, hover_color=AZUL_HOVER, text_color=BLANCO,
            command=self._calcular,
        ).pack(padx=30, pady=(12, 16), fill="x")

        # Resultados
        self.frame_res = ctk.CTkFrame(
            self, fg_color=AZUL_NOCHE_2, corner_radius=14,
            border_width=1, border_color=GRIS_BORDE,
        )
        self.frame_res.pack(padx=30, pady=(0, 10), fill="x")

        self.lbl_base  = self._fila_res("Base imponible", "S/ 0.00", False)
        self.lbl_igv   = self._fila_res("IGV (18%)",      "S/ 0.00", False)
        self.lbl_total = self._fila_res("TOTAL",          "S/ 0.00", True)

        # 📌 Fórmula visible (explica cómo se calculó)
        self.lbl_formula = ctk.CTkLabel(
            self, text="", font=ctk.CTkFont(size=11),
            text_color=AZUL_CLARO, justify="left", wraplength=420,
        )
        self.lbl_formula.pack(padx=30, pady=(2, 6), anchor="w")

        # Mensaje de error
        self.lbl_err = ctk.CTkLabel(
            self, text="", font=ctk.CTkFont(size=12),
            text_color="#FF6B6B"
        )
        self.lbl_err.pack(pady=(0, 6))

        # Botón limpiar
        ctk.CTkButton(
            self, text="Limpiar", height=36,
            font=ctk.CTkFont(size=13),
            fg_color="transparent", hover_color=GRIS_BORDE,
            text_color=AZUL_CLARO, border_width=1, border_color=GRIS_BORDE,
            command=self._limpiar,
        ).pack(padx=30, pady=(0, 12), fill="x")

    def _fila_res(self, titulo: str, valor: str, destacado: bool):
        row = ctk.CTkFrame(self.frame_res, fg_color="transparent")
        row.pack(fill="x", padx=18, pady=10 if destacado else 8)

        ctk.CTkLabel(
            row, text=titulo,
            font=ctk.CTkFont(size=14, weight="bold" if destacado else "normal"),
            text_color=AZUL_CLARO if not destacado else BLANCO,
        ).pack(side="left")

        lbl_val = ctk.CTkLabel(
            row, text=valor,
            font=ctk.CTkFont(size=18 if destacado else 15, weight="bold"),
            text_color=BLANCO if destacado else BLANCO_SUAVE,
        )
        lbl_val.pack(side="right")
        return lbl_val

    # ---------- Textos dinámicos del modo ----------
    def _actualizar_textos_modo(self):
        if self._modo == "base":
            self.lbl_explica.configure(
                text=(
                    "📌 MODO BASE\n"
                    "Escribes el monto SIN IGV.\n"
                    "La app SUMA el 18% para obtener el IGV y el TOTAL.\n"
                    "Fórmula: IGV = Base × 0.18   |   Total = Base + IGV"
                )
            )
            self.lbl_entrada.configure(text="Ingresa el monto SIN IGV (S/)")
            self.entry.configure(placeholder_text="Ej: 100.00")
        else:
            self.lbl_explica.configure(
                text=(
                    "📌 MODO TOTAL\n"
                    "Escribes el monto CON IGV ya incluido.\n"
                    "La app EXTRAE la base y el IGV del total.\n"
                    "Fórmula: Base = Total ÷ 1.18   |   IGV = Total − Base"
                )
            )
            self.lbl_entrada.configure(text="Ingresa el monto CON IGV (S/)")
            self.entry.configure(placeholder_text="Ej: 118.00")

    # ---------- Lógica ----------
    def _cambiar_modo(self, valor: str):
        self._modo = "base" if "sin IGV" in valor else "total"
        self._actualizar_textos_modo()
        self._limpiar(keep_mode=True)

    def _calcular(self):
        self.lbl_err.configure(text="")
        self.lbl_formula.configure(text="")

        texto = self.entry.get().strip().replace(",", ".")
        if not texto:
            self.lbl_err.configure(text="⚠ Ingresa un monto.")
            return
        try:
            monto = Decimal(texto)
            if monto <= 0:
                self.lbl_err.configure(text="⚠ El monto debe ser mayor a 0.")
                return
        except InvalidOperation:
            self.lbl_err.configure(text="⚠ Monto inválido. Usa solo números.")
            return

        if self._modo == "base":
            r = calcular_igv_desde_base(monto)
            self.lbl_formula.configure(
                text=(
                    f"🧮 Cómo se calculó:\n"
                    f"   IGV    = {r['base']:.2f} × 0.18 = {r['igv']:.2f}\n"
                    f"   TOTAL  = {r['base']:.2f} + {r['igv']:.2f} = {r['total']:.2f}"
                )
            )
        else:
            r = calcular_igv_desde_total(monto)
            self.lbl_formula.configure(
                text=(
                    f"🧮 Cómo se calculó:\n"
                    f"   Base   = {r['total']:.2f} ÷ 1.18 = {r['base']:.2f}\n"
                    f"   IGV    = {r['total']:.2f} − {r['base']:.2f} = {r['igv']:.2f}"
                )
            )

        self.lbl_base.configure(text=f"S/ {r['base']:.2f}")
        self.lbl_igv.configure(text=f"S/ {r['igv']:.2f}")
        self.lbl_total.configure(text=f"S/ {r['total']:.2f}")

    def _limpiar(self, keep_mode: bool = False):
        self.entry.delete(0, "end")
        self.lbl_base.configure(text="S/ 0.00")
        self.lbl_igv.configure(text="S/ 0.00")
        self.lbl_total.configure(text="S/ 0.00")
        self.lbl_err.configure(text="")
        self.lbl_formula.configure(text="")