import os
import sys
import tempfile
import webbrowser

from PySide6.QtCore import QDateTime, QRegularExpression, Qt, QTimer
from PySide6.QtGui import QAction, QFont, QIcon, QKeySequence, QTextCharFormat, QTextCursor
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

# ============================================================
# --- LOGICA PERCORSO (Iniziale Blindata OneDrive) ---
# ============================================================


def ottieni_percorso_iniziale():
    p = "/mnt/c/Users/aless/OneDrive/Desktop/IFV/Documenti"
    if os.path.exists(p):
        return p
    home = os.path.expanduser("~")
    doc_linux = os.path.join(home, "Documents")
    os.makedirs(doc_linux, exist_ok=True)
    return doc_linux


# ============================================================
# --- FINESTRA IMPOSTAZIONI ---
# ============================================================


class ImpostazioniDialog(QDialog):

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Impostazioni ⚙️")
        self.setFixedSize(420, 260)
        self.setModal(True)
        
        # Imposta l'icona anche nella finestra delle impostazioni se presente
        if os.path.exists("BlocchinoIcona.ico"):
            self.setWindowIcon(QIcon("BlocchinoIcona.ico"))

        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        titolo = QLabel("Configurazione Blocchino")
        titolo.setFont(QFont("Segoe UI", 13, QFont.Bold))
        titolo.setAlignment(Qt.AlignCenter)
        layout.addWidget(titolo)

        self.lbl_percorso = QLabel(
            f"<b>Percorso attuale:</b><br>{parent.cartella_safe[0]}", self
        )
        self.lbl_percorso.setWordWrap(True)
        self.lbl_percorso.setStyleSheet(
            "color: #0066cc; background-color: #f0f4f8; padding: 10px; border-radius: 6px;"
        )
        layout.addWidget(self.lbl_percorso)

        btn_cambia = QPushButton("📁 Cambia Cartella", self)
        btn_cambia.setCursor(Qt.PointingHandCursor)
        btn_cambia.clicked.connect(lambda: self.cambia_percorso(parent))
        layout.addWidget(btn_cambia)

        btn_chiudi = QPushButton("Chiudi", self)
        btn_chiudi.setCursor(Qt.PointingHandCursor)
        btn_chiudi.clicked.connect(self.accept)
        layout.addWidget(btn_chiudi)

        self.setLayout(layout)

    def cambia_percorso(self, parent):
        nuova_cartella = QFileDialog.getExistingDirectory(
            self, "Seleziona cartella"
        )
        if nuova_cartella:
            parent.cartella_safe[0] = nuova_cartella
            parent.file_corrente[0] = os.path.join(
                parent.cartella_safe[0], "Blocchino_AutoSave.txt"
            )
            self.lbl_percorso.setText(
                f"<b>Percorso attuale:</b><br>{parent.cartella_safe[0]}"
            )
            parent.aggiorna_stato("📍 Percorso aggiornato con successo!")


# ============================================================
# --- TROVA E SOSTITUISCI ---
# ============================================================


class TrovaSostituisciDialog(QDialog):

    def __init__(self, editor_parent):
        super().__init__(editor_parent)
        self.text_area = editor_parent.text_area
        self.parent_window = editor_parent

        self.setWindowTitle("Trova e Sostituisci 🔍")
        self.setFixedSize(440, 200)

        # Imposta l'icona anche nel dialogo Trova/Sostituisci se presente
        if os.path.exists("BlocchinoIcona.ico"):
            self.setWindowIcon(QIcon("BlocchinoIcona.ico"))

        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(12)

        grid = QVBoxLayout()
        grid.setSpacing(8)

        # Layout orizzontale per Trova
        row1 = QHBoxLayout()
        lbl_trova = QLabel("Trova:")
        lbl_trova.setFixedWidth(100)
        self.entry_trova = QLineEdit()
        row1.addWidget(lbl_trova)
        row1.addWidget(self.entry_trova)
        grid.addLayout(row1)

        # Layout orizzontale per Sostituisci
        row2 = QHBoxLayout()
        lbl_sost = QLabel("Sostituisci con:")
        lbl_sost.setFixedWidth(100)
        self.entry_sostituisci = QLineEdit()
        row2.addWidget(lbl_sost)
        row2.addWidget(self.entry_sostituisci)
        grid.addLayout(row2)

        layout.addLayout(grid)

        # Pulsanti
        frame_btn = QHBoxLayout()
        btn_trova = QPushButton("🔍 Trova")
        btn_trova.setCursor(Qt.PointingHandCursor)
        btn_trova.clicked.connect(self.esegui_trova)
        
        btn_sostituisci = QPushButton("🔄 Sostituisci")
        btn_sostituisci.setCursor(Qt.PointingHandCursor)
        btn_sostituisci.clicked.connect(self.esegui_sostituisci)
        
        btn_sostituisci_tutto = QPushButton("⚡ Tutti")
        btn_sostituisci_tutto.setCursor(Qt.PointingHandCursor)
        btn_sostituisci_tutto.clicked.connect(self.esegui_sostituisci_tutto)

        frame_btn.addWidget(btn_trova)
        frame_btn.addWidget(btn_sostituisci)
        frame_btn.addWidget(btn_sostituisci_tutto)
        layout.addLayout(frame_btn)

        self.setLayout(layout)
        self.entry_trova.setFocus()

    def esegui_trova(self):
        parola = self.entry_trova.text()
        if not parola:
            self.parent_window.aggiorna_stato(
                "⚠️ Inserisci una parola da cercare!"
            )
            return

        extraSelections = []
        document = self.text_area.document()
        cursor = QTextCursor(document)
        cursor.beginEditBlock()

        highlight_format = QTextCharFormat()
        highlight_format.setBackground(Qt.yellow)
        highlight_format.setForeground(Qt.black)

        contatore = 0
        search_cursor = self.text_area.document().find(parola, 0)
        while not search_cursor.isNull():
            extra = QTextEdit.ExtraSelection()
            extra.cursor = search_cursor
            extra.format = highlight_format
            extraSelections.append(extra)
            contatore += 1
            search_cursor = self.text_area.document().find(
                parola, search_cursor
            )

        self.text_area.setExtraSelections(extraSelections)
        self.parent_window.aggiorna_stato(
            f"🔍 Trovati {contatore} riscontri per '{parola}'"
        )

    def esegui_sostituisci(self):
        parola = self.entry_trova.text()
        nuova_parola = self.entry_sostituisci.text()
        if not parola:
            return

        cursor = self.text_area.textCursor()
        if cursor.hasSelection() and cursor.selectedText() == parola:
            cursor.insertText(nuova_parola)
            self.parent_window.aggiorna_conteggio()
            self.parent_window.aggiorna_stato("✅ Sostituzione eseguita")
            self.esegui_trova()
        else:
            search_cursor = self.text_area.document().find(parola, 0)
            if not search_cursor.isNull():
                self.text_area.setTextCursor(search_cursor)
                self.esegui_sostituisci()
            else:
                self.parent_window.aggiorna_stato(
                    "⚠️ Nessun match trovato da sostituire!"
                )

    def esegui_sostituisci_tutto(self):
        parola = self.entry_trova.text()
        nuova_parola = self.entry_sostituisci.text()
        if not parola:
            return

        contenuto = self.text_area.toPlainText()
        contatore = contenuto.count(parola)

        if contatore > 0:
            nuovo_contenuto = contenuto.replace(parola, nuova_parola)
            self.text_area.setPlainText(nuovo_contenuto)
            self.parent_window.aggiorna_conteggio()
            self.parent_window.aggiorna_stato(
                f"⚡ Sostituite {contatore} occorrenze!"
            )
            self.text_area.setExtraSelections([])
        else:
            self.parent_window.aggiorna_stato("⚠️ Parola non trovata!")

    def closeEvent(self, event):
        self.text_area.setExtraSelections([])
        super().closeEvent(event)


# ============================================================
# --- FINESTRA PRINCIPALE (Blocchino) ---
# ============================================================


class Blocchino(QMainWindow):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Blocchino")
        self.resize(750, 620)

        # --- AGGIUNTA ICONA APPLICAZIONE ---
        icona_path = "BlocchinoIcona.ico"
        if os.path.exists(icona_path):
            self.setWindowIcon(QIcon(icona_path))
        # ------------------------------------

        self.font_size = 12
        self.cartella_safe = [ottieni_percorso_iniziale()]
        self.file_corrente = [
            os.path.join(self.cartella_safe[0], "Blocchino_AutoSave.txt")
        ]

        # Area di testo principale con font moderno
        self.text_area = QTextEdit(self)
        self.text_area.setFont(QFont("Segoe UI", self.font_size))
        self.setCentralWidget(self.text_area)

        # Barra di stato rifinita
        self.status_bar = self.statusBar()
        self.label_stato = QLabel(" Pronto")
        self.label_caratteri = QLabel("Caratteri: 0 ")
        self.status_bar.addWidget(self.label_stato, 1)
        self.status_bar.addPermanentWidget(self.label_caratteri)

        # Salvataggio automatico (Timer QTimer)
        self.auto_save_attivo = False
        self.timer_autosave = QTimer(self)
        self.timer_autosave.setInterval(30000)  # 30 secondi
        self.timer_autosave.timeout.connect(self.auto_save_sentinel)
        self.timer_autosave.start()

        self.crea_menu()
        self.text_area.textChanged.connect(self.aggiorna_conteggio)
        
        # Tema chiaro di default gradevole
        self.imposta_tema(True)

    def aggiorna_stato(self, messaggio):
        self.label_stato.setText(f" {messaggio}")
        QTimer.singleShot(
            5000, lambda: self.label_stato.setText(" Pronto")
        )

    def aggiorna_conteggio(self):
        contenuto = self.text_area.toPlainText()
        self.label_caratteri.setText(f"Caratteri: {len(contenuto)} ")

    def auto_save_sentinel(self):
        if self.auto_save_attivo and self.file_corrente[0]:
            try:
                contenuto = self.text_area.toPlainText()
                with open(self.file_corrente[0], "w", encoding="utf-8") as f:
                    f.write(contenuto)
                self.aggiorna_stato("✅ Backup automatico eseguito")
            except Exception:
                self.aggiorna_stato("❌ Errore Auto-Save")

    # ========================================================
    # --- FUNZIONI FILE ---
    # ========================================================

    def nuovo_file(self):
        if self.text_area.toPlainText().strip():
            risposta = QMessageBox.question(
                self,
                "Nuovo File",
                "Vuoi salvare prima?",
                QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel,
            )
            if risposta == QMessageBox.Yes:
                self.salva_file()
            elif risposta == QMessageBox.Cancel:
                return

        self.text_area.clear()
        self.file_corrente[0] = os.path.join(
            self.cartella_safe[0], "Blocchino_AutoSave.txt"
        )
        self.aggiorna_conteggio()
        self.aggiorna_stato("Nuovo documento creato")

    def apri_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Apri file",
            "",
            "Tutti i file supportati (*.txt *.html *.htm *.md);;File di testo (*.txt);;File Markdown (*.md);;File HTML (*.html *.htm);;Tutti i file (*.*)",
        )
        if path:
            try:
                with open(path, "r", encoding="utf-8") as f:
                    contenuto = f.read()
                self.text_area.setPlainText(contenuto)
                self.file_corrente[0] = path
                self.aggiorna_conteggio()

                estensione = os.path.splitext(path)[1].lower()
                if estensione in [".html", ".htm"]:
                    self.aggiorna_stato(
                        f"🌐 HTML aperto: {os.path.basename(path)}"
                    )
                elif estensione == ".md":
                    self.aggiorna_stato(
                        f"📝 Markdown aperto: {os.path.basename(path)}"
                    )
                else:
                    self.aggiorna_stato(f"Aperto: {os.path.basename(path)}")
            except Exception as e:
                QMessageBox.critical(
                    self,
                    "Errore apertura",
                    f"Impossibile aprire il file:\n\n{e}",
                )

    def salva_file(self):
        if (
            "Blocchino_AutoSave.txt" in self.file_corrente[0]
            or not self.file_corrente[0]
        ):
            path, _ = QFileDialog.getSaveFileName(
                self,
                "Salva file",
                "",
                "File di testo (*.txt);;File Markdown (*.md);;File HTML (*.html);;Tutti i file (*.*)",
            )
            if path:
                self.file_corrente[0] = path
            else:
                return

        try:
            with open(self.file_corrente[0], "w", encoding="utf-8") as f:
                f.write(self.text_area.toPlainText())

            estensione = os.path.splitext(self.file_corrente[0])[1].lower()
            if estensione in [".html", ".htm"]:
                self.aggiorna_stato("🌐 HTML salvato correttamente")
            elif estensione == ".md":
                self.aggiorna_stato("📝 Markdown salvato correttamente")
            else:
                self.aggiorna_stato("💾 Salvataggio completato")
        except Exception as e:
            QMessageBox.critical(
                self, "Errore salvataggio", f"Impossibile salvare il file:\n\n{e}"
            )

    def apri_html_nel_browser(self):
        contenuto = self.text_area.toPlainText()
        if not contenuto.strip():
            self.aggiorna_stato("⚠️ Il documento è vuoto!")
            return

        try:
            estensione = os.path.splitext(self.file_corrente[0])[1].lower()
            if estensione in [".html", ".htm"]:
                with open(self.file_corrente[0], "w", encoding="utf-8") as f:
                    f.write(contenuto)
                webbrowser.open("file://" + os.path.abspath(self.file_corrente[0]))
                self.aggiorna_stato("🌐 HTML aperto nel browser")
            else:
                file_temp = tempfile.NamedTemporaryFile(
                    mode="w", suffix=".html", delete=False, encoding="utf-8"
                )
                file_temp.write(contenuto)
                file_temp.close()
                webbrowser.open("file://" + os.path.abspath(file_temp.name))
                self.aggiorna_stato("🌐 Anteprima HTML aperta nel browser")
        except Exception as e:
            QMessageBox.critical(
                self, "Errore HTML", f"Impossibile aprire l'HTML:\n\n{e}"
            )

    def toggle_autosave(self, checked):
        self.auto_save_attivo = checked
        stato_str = "attivato" if checked else "disattivato"
        self.aggiorna_stato(f"🔄 Salvataggio automatico {stato_str}")

    def closeEvent(self, event):
        if self.text_area.toPlainText().strip():
            risposta = QMessageBox.question(
                self,
                "Esci",
                "Vuoi salvare prima di uscire?",
                QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel,
            )
            if risposta == QMessageBox.Yes:
                self.salva_file()
                event.accept()
            elif risposta == QMessageBox.No:
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()

    # ========================================================
    # --- ZOOM E FORMATTAZIONE ---
    # ========================================================

    def zoom_in(self):
        if self.font_size < 40:
            self.font_size += 2
            self.aggiorna_font_totale()

    def zoom_out(self):
        if self.font_size > 6:
            self.font_size -= 2
            self.aggiorna_font_totale()

    def reset_zoom(self):
        self.font_size = 12
        self.aggiorna_font_totale()

    def aggiorna_font_totale(self):
        font = self.text_area.font()
        font.setPointSize(self.font_size)
        self.text_area.setFont(font)

    def applica_stile_testo(self, tipo):
        fmt = self.text_area.currentCharFormat()
        if tipo == "bold":
            fmt.setFontWeight(
                QFont.Normal
                if fmt.fontWeight() == QFont.Bold
                else QFont.Bold
            )
        elif tipo == "italic":
            fmt.setFontItalic(not fmt.fontItalic())
        elif tipo == "underline":
            fmt.setFontUnderline(not fmt.fontUnderline())
        self.text_area.setCurrentCharFormat(fmt)
        self.aggiorna_stato("✨ Formattazione applicata")

    def testo_maiuscolo(self):
        cursor = self.text_area.textCursor()
        if cursor.hasSelection():
            txt = cursor.selectedText().upper()
            cursor.insertText(txt)
            self.aggiorna_conteggio()
        else:
            self.aggiorna_stato("⚠️ Seleziona testo!")

    def testo_minuscolo(self):
        cursor = self.text_area.textCursor()
        if cursor.hasSelection():
            txt = cursor.selectedText().lower()
            cursor.insertText(txt)
            self.aggiorna_conteggio()
        else:
            self.aggiorna_stato("⚠️ Seleziona testo!")

    # ========================================================
    # --- SUPPORTO E GUIDA ---
    # ========================================================

    def mostra_guida(self):
        guida_testo = (
            "Comandi Rapidi di Blocchino:\n"
            "---------------------------\n"
            "• Ctrl+N : Nuovo Documento\n"
            "• Ctrl+O : Apri File esistente\n"
            "• Ctrl+S : Salva Manuale\n"
            "• Ctrl+B : Grassetto <b>\n"
            "• Ctrl+I : Corsivo <i>\n"
            "• Ctrl+U : Sottolineato <u>\n"
            "• F4 o Ctrl+F : Trova e Sostituisci 🔍\n"
            "• Ctrl+Plus/Minus : Regola lo Zoom\n\n"
            "SUPPORTO FILE:\n"
            "Blocchino supporta file TXT, HTML, HTM e MD (Markdown).\n"
            "Puoi inoltre visualizzare i file HTML direttamente nel browser.\n\n"
            "SALVATAGGIO AUTOMATICO:\n"
            "Attiva 'Salvataggio automatico' nel menu File.\n"
            "Salva ogni 30 secondi nella tua cartella DOCUMENTI.\n"
            f"Percorso attuale: {self.cartella_safe[0]}\n\n"
            "Puoi cambiare il percorso in Modifica -> Impostazioni ⚙️!"
        )
        QMessageBox.information(self, "Guida all'uso", guida_testo)

    def vai_al_sito(self):
        webbrowser.open(
            "https://saffdds.github.io/bellum_iustum/aiuto_blocchino.html"
        )

    def informazioni_software(self):
        QMessageBox.information(
            self,
            "Informazioni",
            "Blocchino v4.0.0 a2\n"
            "Autore: Saffdds\n"
            "Stato:  Alpha\n"
            "Supporto: TXT + HTML + Markdown",
        )

    def apri_impostazioni_dialog(self):
        dialog = ImpostazioniDialog(self)
        dialog.exec()

    def apri_trova_dialog(self):
        self.dialog_trova = TrovaSostituisciDialog(self)
        self.dialog_trova.show()

    def imposta_tema(self, chiaro=True):
        if chiaro:
            # Tema chiaro pulito e moderno (stile carta/foglio)
            self.text_area.setStyleSheet(
                """
                QTextEdit {
                    background-color: #fbfbfb;
                    color: #222222;
                    border: none;
                    padding: 10px;
                }
                """
            )
            self.aggiorna_stato("☀️ Tema Chiaro applicato")
        else:
            # Tema scuro confortevole (stile IDE moderno)
            self.text_area.setStyleSheet(
                """
                QTextEdit {
                    background-color: #1e1e1e;
                    color: #d4d4d4;
                    border: none;
                    padding: 10px;
                }
                """
            )
            self.aggiorna_stato("🌙 Tema Scuro applicato")

    # ========================================================
    # --- COSTRUZIONE MENU ---
    # ========================================================

    def crea_menu(self):
        menu_bar = self.menuBar()

        # Menu File
        file_menu = menu_bar.addMenu("📁 File")

        act_nuovo = QAction("📄 Nuovo", self)
        act_nuovo.setShortcut(QKeySequence("Ctrl+N"))
        act_nuovo.triggered.connect(self.nuovo_file)
        file_menu.addAction(act_nuovo)

        act_apri = QAction("📂 Apri...", self)
        act_apri.setShortcut(QKeySequence("Ctrl+O"))
        act_apri.triggered.connect(self.apri_file)
        file_menu.addAction(act_apri)

        act_salva = QAction("💾 Salva", self)
        act_salva.setShortcut(QKeySequence("Ctrl+S"))
        act_salva.triggered.connect(self.salva_file)
        file_menu.addAction(act_salva)

        file_menu.addSeparator()

        act_html = QAction("🌐 Apri HTML nel browser", self)
        act_html.triggered.connect(self.apri_html_nel_browser)
        file_menu.addAction(act_html)

        file_menu.addSeparator()

        act_autosave = QAction("🔄 Salvataggio automatico", self)
        act_autosave.setCheckable(True)
        act_autosave.triggered.connect(self.toggle_autosave)
        file_menu.addAction(act_autosave)

        file_menu.addSeparator()

        act_esci = QAction("🚪 Esci", self)
        act_esci.setShortcut(QKeySequence("Escape"))
        act_esci.triggered.connect(self.close)
        file_menu.addAction(act_esci)

        # Menu Modifica
        edit_menu = menu_bar.addMenu("✏️ Modifica")

        act_taglia = QAction("✂️ Taglia", self)
        act_taglia.setShortcut(QKeySequence("Ctrl+X"))
        act_taglia.triggered.connect(self.text_area.cut)
        edit_menu.addAction(act_taglia)

        act_copia = QAction("📋 Copia", self)
        act_copia.setShortcut(QKeySequence("Ctrl+C"))
        act_copia.triggered.connect(self.text_area.copy)
        edit_menu.addAction(act_copia)

        act_incolla = QAction("📋 Incolla", self)
        act_incolla.setShortcut(QKeySequence("Ctrl+V"))
        act_incolla.triggered.connect(self.text_area.paste)
        edit_menu.addAction(act_incolla)

        edit_menu.addSeparator()

        act_trova = QAction("🔍 Trova e Sostituisci", self)
        act_trova.setShortcut(QKeySequence("F4"))
        act_trova.triggered.connect(self.apri_trova_dialog)
        edit_menu.addAction(act_trova)

        act_trova_c = QAction("🔎 Trova veloce", self)
        act_trova_c.setShortcut(QKeySequence("Ctrl+F"))
        act_trova_c.triggered.connect(self.apri_trova_dialog)
        edit_menu.addAction(act_trova_c)

        edit_menu.addSeparator()

        act_annulla = QAction("↩️ Annulla", self)
        act_annulla.setShortcut(QKeySequence("Ctrl+Z"))
        act_annulla.triggered.connect(self.text_area.undo)
        edit_menu.addAction(act_annulla)

        act_ripida = QAction("🔄 Ripristina", self)
        act_ripida.setShortcut(QKeySequence("Ctrl+Y"))
        act_ripida.triggered.connect(self.text_area.redo)
        edit_menu.addAction(act_ripida)

        edit_menu.addSeparator()

        act_impostazioni = QAction("⚙️ Impostazioni", self)
        act_impostazioni.triggered.connect(self.apri_impostazioni_dialog)
        edit_menu.addAction(act_impostazioni)

        # Menu Formato
        format_menu = menu_bar.addMenu("🎨 Formato")

        act_bold = QAction("<b>B</b> Grassetto", self)
        act_bold.setShortcut(QKeySequence("Ctrl+B"))
        act_bold.triggered.connect(lambda: self.applica_stile_testo("bold"))
        format_menu.addAction(act_bold)

        act_italic = QAction("<i>I</i> Corsivo", self)
        act_italic.setShortcut(QKeySequence("Ctrl+I"))
        act_italic.triggered.connect(lambda: self.applica_stile_testo("italic"))
        format_menu.addAction(act_italic)

        act_underline = QAction("<u>U</u> Sottolineato", self)
        act_underline.setShortcut(QKeySequence("Ctrl+U"))
        act_underline.triggered.connect(
            lambda: self.applica_stile_testo("underline")
        )
        format_menu.addAction(act_underline)

        format_menu.addSeparator()

        act_maiusc = QAction("🔠 MAIUSCOLO", self)
        act_maiusc.triggered.connect(self.testo_maiuscolo)
        format_menu.addAction(act_maiusc)

        act_minusc = QAction("🔡 minuscolo", self)
        act_minusc.triggered.connect(self.testo_minuscolo)
        format_menu.addAction(act_minusc)

        # Menu Visualizza
        view_menu = menu_bar.addMenu("👁️ Visualizza")

        act_chiaro = QAction("☀️ Tema Chiaro", self)
        act_chiaro.triggered.connect(lambda: self.imposta_tema(True))
        view_menu.addAction(act_chiaro)

        act_scuro = QAction("🌙 Tema Scuro", self)
        act_scuro.triggered.connect(lambda: self.imposta_tema(False))
        view_menu.addAction(act_scuro)

        view_menu.addSeparator()

        act_zoomin = QAction("➕ Zoom In", self)
        act_zoomin.setShortcut(QKeySequence("Ctrl+="))
        act_zoomin.triggered.connect(self.zoom_in)
        view_menu.addAction(act_zoomin)

        act_zoomout = QAction("➖ Zoom Out", self)
        act_zoomout.setShortcut(QKeySequence("Ctrl+-"))
        act_zoomout.triggered.connect(self.zoom_out)
        view_menu.addAction(act_zoomout)

        act_zoomreset = QAction("🔄 Reset Zoom", self)
        act_zoomreset.setShortcut(QKeySequence("Ctrl+0"))
        act_zoomreset.triggered.connect(self.reset_zoom)
        view_menu.addAction(act_zoomreset)

        # Menu Aiuto
        help_menu = menu_bar.addMenu("❓ Aiuto")

        act_guida = QAction("📖 Guida all'uso", self)
        act_guida.triggered.connect(self.mostra_guida)
        help_menu.addAction(act_guida)

        act_sito = QAction("🌐 Sito di Supporto", self)
        act_sito.triggered.connect(self.vai_al_sito)
        help_menu.addAction(act_sito)

        help_menu.addSeparator()

        act_info = QAction("ℹ️ Informazioni", self)
        act_info.triggered.connect(self.informazioni_software)
        help_menu.addAction(act_info)


# ============================================================
# --- AVVIO APPLICAZIONE ---
# ============================================================

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    
    # Imposta anche l'icona globale a livello di applicazione (utile per la barra delle applicazioni di Windows)
    if os.path.exists("BlocchinoIcona.ico"):
        app.setWindowIcon(QIcon("BlocchinoIcona.ico"))

    editor = Blocchino()
    editor.show()
    sys.exit(app.exec())