"""
app.py — Moderne Desktop-GUI (Dark Mode) für den Passwort-Stärke-Analyzer.

Start:  python app.py
Benötigt: pip install customtkinter
"""

from __future__ import annotations

import logging
import sys

import customtkinter as ctk

from analyzer import AnalysisResult, PasswordAnalyzer

# ---------------------------------------------------------------------------
# Logging: Konsole + Datei
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("password_analyzer.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger("password_analyzer.gui")

# ---------------------------------------------------------------------------
# Design-Tokens (ARKAI-Style: dunkel, mit violettem Akzent)
# ---------------------------------------------------------------------------
COLOR_BG = "#0d0d12"
COLOR_CARD = "#16161f"
COLOR_ACCENT = "#7F77DD"
COLOR_TEXT_DIM = "#8b8b9e"
COLOR_OK = "#22c55e"
COLOR_FAIL = "#ef4444"
FONT_FAMILY = "Segoe UI"


class PasswordApp(ctk.CTk):
    """Hauptfenster der Anwendung."""

    def __init__(self) -> None:
        super().__init__()

        self.analyzer = PasswordAnalyzer()
        self._show_password: bool = False

        # --- Fenster-Grundeinstellungen -----------------------------------
        ctk.set_appearance_mode("dark")
        self.title("🔐 Passwort-Stärke-Analyzer")
        self.geometry("560x720")
        self.minsize(440, 600)
        self.configure(fg_color=COLOR_BG)

        # Responsive: eine Spalte, die mitwächst
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(4, weight=1)  # Checks-Bereich wächst mit

        self._build_ui()
        logger.info("Anwendung gestartet.")

    # ------------------------------------------------------------------ #
    # UI-Aufbau                                                           #
    # ------------------------------------------------------------------ #
    def _build_ui(self) -> None:
        """Erzeugt alle Widgets."""

        # --- Titel ----------------------------------------------------------
        title = ctk.CTkLabel(
            self, text="Passwort-Stärke-Analyzer",
            font=(FONT_FAMILY, 24, "bold"), text_color="white",
        )
        title.grid(row=0, column=0, padx=24, pady=(24, 2), sticky="w")

        subtitle = ctk.CTkLabel(
            self, text="Live-Analyse · Entropie · Ampelsystem",
            font=(FONT_FAMILY, 13), text_color=COLOR_TEXT_DIM,
        )
        subtitle.grid(row=1, column=0, padx=24, pady=(0, 16), sticky="w")

        # --- Eingabezeile (Passwortfeld + Anzeigen-Button) -------------------
        entry_frame = ctk.CTkFrame(self, fg_color="transparent")
        entry_frame.grid(row=2, column=0, padx=24, sticky="ew")
        entry_frame.grid_columnconfigure(0, weight=1)

        self.entry = ctk.CTkEntry(
            entry_frame, placeholder_text="Passwort eingeben …",
            show="•", height=48, font=(FONT_FAMILY, 16),
            fg_color=COLOR_CARD, border_color=COLOR_ACCENT, border_width=1,
            corner_radius=12,
        )
        self.entry.grid(row=0, column=0, sticky="ew")
        # Live-Analyse: bei jedem Tastendruck neu bewerten
        self.entry.bind("<KeyRelease>", self._on_key)

        self.toggle_btn = ctk.CTkButton(
            entry_frame, text="👁", width=48, height=48, corner_radius=12,
            fg_color=COLOR_CARD, hover_color="#22222e",
            command=self._toggle_visibility,
        )
        self.toggle_btn.grid(row=0, column=1, padx=(8, 0))

        # --- Score-Karte (Prozent, Ampel, Balken, Entropie) -------------------
        card = ctk.CTkFrame(self, fg_color=COLOR_CARD, corner_radius=16)
        card.grid(row=3, column=0, padx=24, pady=16, sticky="ew")
        card.grid_columnconfigure(0, weight=1)

        top_row = ctk.CTkFrame(card, fg_color="transparent")
        top_row.grid(row=0, column=0, padx=20, pady=(18, 6), sticky="ew")
        top_row.grid_columnconfigure(0, weight=1)

        self.score_label = ctk.CTkLabel(
            top_row, text="0 %", font=(FONT_FAMILY, 40, "bold"),
            text_color="white",
        )
        self.score_label.grid(row=0, column=0, sticky="w")

        # Ampel-Badge (färbt sich rot/gelb/grün)
        self.level_badge = ctk.CTkLabel(
            top_row, text="—", font=(FONT_FAMILY, 14, "bold"),
            corner_radius=8, fg_color="#2a2a36", text_color="white",
            width=110, height=34,
        )
        self.level_badge.grid(row=0, column=1, sticky="e")

        self.progress = ctk.CTkProgressBar(
            card, height=14, corner_radius=7, progress_color=COLOR_FAIL,
            fg_color="#2a2a36",
        )
        self.progress.set(0)
        self.progress.grid(row=1, column=0, padx=20, pady=6, sticky="ew")

        self.entropy_label = ctk.CTkLabel(
            card, text="Entropie: 0.0 Bit  ·  Länge: 0 Zeichen",
            font=(FONT_FAMILY, 12), text_color=COLOR_TEXT_DIM,
        )
        self.entropy_label.grid(row=2, column=0, padx=20, pady=(2, 16), sticky="w")

        # --- Checkliste (scrollbar, responsive) --------------------------------
        self.checks_frame = ctk.CTkScrollableFrame(
            self, fg_color=COLOR_CARD, corner_radius=16,
            label_text="Prüfungen", label_font=(FONT_FAMILY, 13, "bold"),
            label_fg_color="transparent",
        )
        self.checks_frame.grid(row=4, column=0, padx=24, sticky="nsew")
        self.checks_frame.grid_columnconfigure(0, weight=1)
        self._check_labels: list[ctk.CTkLabel] = []

        # --- Vorschläge ---------------------------------------------------------
        self.suggestion_box = ctk.CTkTextbox(
            self, height=110, fg_color=COLOR_CARD, corner_radius=16,
            font=(FONT_FAMILY, 13), text_color="#d6d6e0", wrap="word",
            border_width=1, border_color="#26262f",
        )
        self.suggestion_box.grid(row=5, column=0, padx=24, pady=16, sticky="ew")
        self.suggestion_box.configure(state="disabled")

        # Initiale Anzeige
        self._render(self.analyzer.analyze(""))

    # ------------------------------------------------------------------ #
    # Events                                                              #
    # ------------------------------------------------------------------ #
    def _on_key(self, _event: object = None) -> None:
        """Live-Analyse bei jeder Eingabe. Das Passwort wird NIE geloggt."""
        result = self.analyzer.analyze(self.entry.get())
        self._render(result)

    def _toggle_visibility(self) -> None:
        """Blendet das Passwort ein/aus."""
        self._show_password = not self._show_password
        self.entry.configure(show="" if self._show_password else "•")
        self.toggle_btn.configure(text="🙈" if self._show_password else "👁")

    # ------------------------------------------------------------------ #
    # Rendering                                                           #
    # ------------------------------------------------------------------ #
    def _render(self, r: AnalysisResult) -> None:
        """Überträgt ein AnalysisResult auf alle Widgets."""

        # Score, Ampel & Balken
        self.score_label.configure(text=f"{r.score_percent} %")
        self.level_badge.configure(text=r.level.label, fg_color=r.level.color)
        self.progress.set(r.score_percent / 100)
        self.progress.configure(progress_color=r.level.color)

        # Entropie & Länge
        self.entropy_label.configure(
            text=f"Entropie: {r.entropy_bits:.1f} Bit  ·  "
                 f"Länge: {r.password_length} Zeichen"
        )

        # Checkliste neu aufbauen
        for lbl in self._check_labels:
            lbl.destroy()
        self._check_labels.clear()

        for i, check in enumerate(r.checks):
            icon = "✅" if check.passed else "❌"
            detail = f"   ({check.detail})" if check.detail else ""
            lbl = ctk.CTkLabel(
                self.checks_frame,
                text=f"{icon}  {check.name}{detail}",
                font=(FONT_FAMILY, 13), anchor="w",
                text_color=COLOR_OK if check.passed else COLOR_FAIL,
            )
            lbl.grid(row=i, column=0, sticky="ew", padx=8, pady=3)
            self._check_labels.append(lbl)

        # Vorschläge
        self.suggestion_box.configure(state="normal")
        self.suggestion_box.delete("1.0", "end")
        self.suggestion_box.insert("1.0", "💡 Verbesserungsvorschläge:\n")
        for s in r.suggestions:
            self.suggestion_box.insert("end", f"  •  {s}\n")
        self.suggestion_box.configure(state="disabled")


def main() -> None:
    """Einstiegspunkt der Anwendung."""
    app = PasswordApp()
    app.mainloop()


if __name__ == "__main__":
    main()
