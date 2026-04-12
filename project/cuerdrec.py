#!/usr/bin/env python3
"""
CuerdRec – Audio Recorder
Puerto a PySide6 / Qt 6 nativo.
El diálogo «Acerca de» sigue el mismo diseño que Debbie/Éclair.
"""

import os
import sys
import shutil
import threading
import time
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
import subprocess

# ── GStreamer (sin cambios: la lógica de audio es independiente del toolkit) ──
import gi
gi.require_version("Gst", "1.0")
gi.require_version("GstPbutils", "1.0")
from gi.repository import Gst, GstPbutils

Gst.init(None)

# ── Qt 6 ──────────────────────────────────────────────────────────────────────
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QTabWidget,
    QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QComboBox, QLineEdit, QCheckBox,
    QGroupBox, QScrollArea, QFrame,
    QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView,
    QSizePolicy, QStatusBar, QFileDialog, QMessageBox,
    QDialog, QDialogButtonBox,
)
from PySide6.QtCore import Qt, QSize, Signal, QObject, QTimer
from PySide6.QtGui import (
    QIcon, QPixmap, QAction, QActionGroup,
)

# ── Configuración y traducciones (sin cambios) ────────────────────────────────
from config import ConfigManager
from translations import Translator


# ═════════════════════════════════════════════════════════════════════════════
# Hoja de estilos QSS — misma filosofía que Debbie/Éclair
# ═════════════════════════════════════════════════════════════════════════════
STYLESHEET = """
QMainWindow, QWidget#centralWidget {
    background-color: palette(window);
}

/* ── Pestañas ── */
QTabWidget::pane {
    border: 1px solid palette(mid);
    border-radius: 4px;
}
QTabBar::tab {
    padding: 6px 16px;
}
QTabBar::tab:selected {
    background-color: palette(highlight);
    color: palette(highlighted-text);
    border-radius: 4px 4px 0 0;
}

/* ── Botón grabar (círculo grande) ── */
QPushButton#recordButton {
    border-radius: 28px;
    min-width:  56px;
    min-height: 56px;
    background-color: #e01b24;
    color: #ffffff;
    font-weight: bold;
    border: none;
}
QPushButton#recordButton:hover   { background-color: #ff2b2b; }
QPushButton#recordButton:pressed { background-color: #c01c28; }
QPushButton#recordButton:disabled {
    background-color: palette(mid);
    color: palette(dark);
}

/* ── Botones de control (pausa / stop) ── */
QPushButton#controlButton {
    border-radius: 24px;
    min-width:  48px;
    min-height: 48px;
    border: 1px solid palette(mid);
    background: transparent;
}
QPushButton#controlButton:hover   { background-color: rgba(128,128,128,30); }
QPushButton#controlButton:pressed { background-color: rgba(128,128,128,60); }
QPushButton#controlButton:disabled { color: palette(mid); }

/* ── GroupBox (equivale a Gtk.Frame con etiqueta) ── */
QGroupBox {
    font-weight: bold;
    border: 1px solid palette(mid);
    border-radius: 6px;
    margin-top: 8px;
    padding-top: 6px;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 6px;
    color: palette(window-text);
}

/* ── Tabla de grabaciones ── */
QTableWidget {
    border: 1px solid palette(mid);
    border-radius: 4px;
    gridline-color: palette(mid);
}
QTableWidget::item:selected {
    background-color: palette(highlight);
    color: palette(highlighted-text);
}

/* ── ScrollArea transparente ── */
QScrollArea                        { border: none; background: transparent; }
QScrollArea > QWidget > QWidget    { background: transparent; }

/* ── Barra de estado ── */
QStatusBar {
    border-top: 1px solid palette(mid);
    padding: 1px 4px;
}

/* ── Botón settings toggle ── */
QPushButton#settingsToggle {
    border-radius: 5px;
    padding: 4px 10px;
    border: 1px solid palette(mid);
}
QPushButton#settingsToggle:checked {
    background-color: palette(highlight);
    color: palette(highlighted-text);
    border: none;
}
"""


# ═════════════════════════════════════════════════════════════════════════════
# Señales hilo → UI  (reemplaza GLib.idle_add de la versión GTK3)
# ═════════════════════════════════════════════════════════════════════════════
class _WorkerSignals(QObject):
    """Señales emitidas desde hilos secundarios para actualizar la UI de forma segura."""
    device_changed = Signal(dict)   # monitor de dispositivos


# ═════════════════════════════════════════════════════════════════════════════
# AudioManager  (lógica de detección de dispositivos — sin cambios de lógica)
# ═════════════════════════════════════════════════════════════════════════════
class AudioManager:
    """Detecta y monitorea el sistema de audio disponible."""

    def __init__(self, signals: _WorkerSignals):
        self._signals      = signals
        self.audio_system  = self._detect_audio_system()
        self.current_device = self.get_best_input_device()
        self._monitor_thread: Optional[threading.Thread] = None

    # ── Detección del sistema ─────────────────────────────────────────────────
    def _detect_audio_system(self) -> str:
        for system, cmd in [
            ("pipewire",   ["pw-cli", "info"]),
            ("pulseaudio", ["pactl",  "info"]),
            ("alsa",       ["arecord", "-l"]),
        ]:
            try:
                subprocess.run(cmd, capture_output=True, timeout=2, check=False)
                return system
            except (subprocess.TimeoutExpired, FileNotFoundError):
                continue
        return "alsa"

    # ── Enumeración de dispositivos ───────────────────────────────────────────
    def get_input_devices(self) -> List[Dict[str, str]]:
        if self.audio_system == "pipewire":
            return self._get_pipewire_devices()
        elif self.audio_system == "pulseaudio":
            return self._get_pulse_devices()
        return self._get_alsa_devices()

    def _get_pipewire_devices(self):
        try:
            result = subprocess.run(["pw-cli", "ls", "Node"],
                                    capture_output=True, text=True, check=False)
            devices = [{"name": "default", "id": "default"}]
            for line in result.stdout.split("\n"):
                if "media.class = \"Audio/Source\"" in line or "input" in line.lower():
                    m = re.search(r'node\.description = "([^"]+)"', line)
                    if m:
                        devices.append({"name": m.group(1), "id": m.group(1)})
            return devices
        except Exception:
            return [{"name": "default", "id": "default"}]

    def _get_pulse_devices(self):
        try:
            result = subprocess.run(["pactl", "list", "sources"],
                                    capture_output=True, text=True, check=False)
            devices: List[Dict[str, str]] = [{"name": "default", "id": "default"}]
            current: Dict[str, str] = {}
            for line in result.stdout.split("\n"):
                if line.startswith("Source #"):
                    if current:
                        devices.append(current)
                    current = {}
                elif "Name:" in line:
                    current["id"] = line.split("Name:")[1].strip()
                elif "Description:" in line:
                    current["name"] = line.split("Description:")[1].strip()
            if current:
                devices.append(current)
            return devices
        except Exception:
            return [{"name": "default", "id": "default"}]

    def _get_alsa_devices(self):
        try:
            result = subprocess.run(["arecord", "-l"],
                                    capture_output=True, text=True, check=False)
            devices = [{"name": "default", "id": "default"}]
            for line in result.stdout.split("\n"):
                if "card" in line and "device" in line:
                    m = re.search(r"card (\d+): ([^,]+)", line)
                    if m:
                        card, name = m.groups()
                        devices.append({"name": name.strip(), "id": f"hw:{card},0"})
            return devices
        except Exception:
            return [{"name": "default", "id": "default"}]

    def get_best_input_device(self) -> Dict[str, str]:
        devices = self.get_input_devices()
        for d in devices:
            if d["id"] != "default" and "mic" in d["name"].lower():
                return d
        for d in devices:
            if d["id"] != "default":
                return d
        return devices[0] if devices else {"name": "default", "id": "default"}

    # ── Monitor de dispositivos ───────────────────────────────────────────────
    def start_monitoring(self):
        if self._monitor_thread is None or not self._monitor_thread.is_alive():
            self._monitor_thread = threading.Thread(
                target=self._monitor_loop, daemon=True
            )
            self._monitor_thread.start()

    def _monitor_loop(self):
        while True:
            time.sleep(5)
            new_device = self.get_best_input_device()
            if new_device != self.current_device:
                self.current_device = new_device
                # Seguro desde hilo: Qt hace la conexión cola automáticamente
                self._signals.device_changed.emit(new_device)

    # ── Cadena de fuente GStreamer ─────────────────────────────────────────────
    def get_gst_source(self, device_id: str) -> str:
        if self.audio_system in ("pipewire", "pulseaudio"):
            return (f'pulsesrc device="{device_id}"'
                    if device_id != "default" else "pulsesrc")
        return (f'alsasrc device="{device_id}"'
                if device_id != "default" else "alsasrc")


# ═════════════════════════════════════════════════════════════════════════════
# Ventana principal
# ═════════════════════════════════════════════════════════════════════════════
class AudioRecorderWindow(QMainWindow):

    FORMAT_MAP = {
        0: ("mp3",  "lamemp3enc", "id3v2mux"),
        1: ("m4a",  "avenc_aac",  "mp4mux"),
        2: ("ogg",  "vorbisenc",  "oggmux"),
        3: ("wav",  "wavenc",      None),
        4: ("flac", "flacenc",     None),
    }
    QUALITY_MAP     = {0: 96000, 1: 128000, 2: 192000, 3: 320000}
    SAMPLE_RATE_MAP = {0: 44100, 1:  48000, 2:  96000}
    CHANNELS_MAP    = {0: 1,     1:  2}

    def __init__(self):
        super().__init__()

        # ── Configuración e i18n ──────────────────────────────────────────────
        self.config      = ConfigManager()
        self.translator  = Translator(self.config.get_language())
        self._           = self.translator.get_text
        self.language_codes = list(self.translator.get_available_languages().keys())

        # ── Señales y gestor de audio ─────────────────────────────────────────
        self._signals = _WorkerSignals()
        self._signals.device_changed.connect(self._on_device_changed)

        self.audio_manager = AudioManager(self._signals)

        # ── Estado de grabación ───────────────────────────────────────────────
        self.pipeline:    Optional[Gst.Pipeline] = None
        self.recording:   bool = False
        self.paused:      bool = False
        self.output_file: Optional[Path] = None

        # ── Widgets referenciados en varios métodos ───────────────────────────
        self.option_combos: Dict[str, QComboBox] = {}
        self.stat_labels:   Dict[str, QLabel]    = {}

        # ── Ventana ───────────────────────────────────────────────────────────
        self.setWindowTitle(self._("app_title"))
        self.setMinimumSize(620, 540)
        self._set_app_icon()

        # ── QTimers (reemplazan GLib.idle_add + threading en GTK3) ────────────
        #   Bus de GStreamer: poll en hilo principal, sin GLib main loop
        self._bus_timer = QTimer(self)
        self._bus_timer.setInterval(100)
        self._bus_timer.timeout.connect(self._poll_gst_bus)

        #   Contador de tiempo de grabación (actualiza la UI cada 100 ms)
        self._time_timer = QTimer(self)
        self._time_timer.setInterval(100)
        self._time_timer.timeout.connect(self._tick_time)

        #   Tamaño de fichero (actualiza la UI cada segundo)
        self._size_timer = QTimer(self)
        self._size_timer.setInterval(1000)
        self._size_timer.timeout.connect(self._tick_file_size)

        # ── Construir UI ──────────────────────────────────────────────────────
        self._setup_ui()
        self._setup_menu()
        self._load_config_values()
        self._load_recordings()

        self.audio_manager.start_monitoring()

    # ─────────────────────────────────────────────────────────────────────────
    # Icono de la ventana
    # ─────────────────────────────────────────────────────────────────────────
    def _set_app_icon(self):
        for path in [
            "/usr/share/icons/cuerdrec.svg",
            "/usr/share/icons/hicolor/scalable/apps/cuerdrec.svg",
            os.path.join(os.path.dirname(__file__), "cuerdrec.svg"),
        ]:
            if os.path.exists(path):
                self.setWindowIcon(QIcon(path))
                return
        self.setWindowIcon(QIcon.fromTheme("audio-input-microphone"))

    # ─────────────────────────────────────────────────────────────────────────
    # Construcción de la UI
    # ─────────────────────────────────────────────────────────────────────────
    def _setup_ui(self):
        central = QWidget()
        central.setObjectName("centralWidget")
        self.setCentralWidget(central)

        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.tabs = QTabWidget()
        self.tabs.addTab(self._create_recorder_tab(), self._("recording_tab"))
        self.tabs.addTab(self._create_library_tab(),  self._("recordings"))
        layout.addWidget(self.tabs)

        self.setStatusBar(QStatusBar())

    # ─────────────────────────────────────────────────────────────────────────
    # Barra de menú  (reemplaza Gtk.MenuBar)
    # ─────────────────────────────────────────────────────────────────────────
    def _setup_menu(self):
        mb = self.menuBar()

        # ── Archivo ──────────────────────────────────────────────────────────
        file_menu = mb.addMenu(self._("file"))
        quit_act  = QAction(self._("quit"), self)
        quit_act.triggered.connect(self.close)
        file_menu.addAction(quit_act)

        # ── Ayuda ─────────────────────────────────────────────────────────────
        help_menu = mb.addMenu(self._("help"))

        # Submenú de idioma con radio buttons (QActionGroup exclusivo)
        lang_menu  = help_menu.addMenu(self._("language"))
        lang_group = QActionGroup(self)
        lang_group.setExclusive(True)
        current_lang = self.config.get_language()
        lang_names   = self.translator.get_available_languages()

        for i, code in enumerate(self.language_codes):
            act = QAction(lang_names[code], self, checkable=True)
            act.setChecked(code == current_lang)
            # captura por valor para evitar closure tardío
            act.triggered.connect(
                lambda checked=False, idx=i: self._on_language_changed(idx)
            )
            lang_group.addAction(act)
            lang_menu.addAction(act)

        help_menu.addSeparator()

        about_act = QAction(self._("about"), self)
        about_act.triggered.connect(self._show_about_dialog)
        help_menu.addAction(about_act)

    # ─────────────────────────────────────────────────────────────────────────
    # Cambio de idioma  (equivale a on_language_menu_changed en GTK3)
    # ─────────────────────────────────────────────────────────────────────────
    def _on_language_changed(self, lang_idx: int):
        new_lang     = self.language_codes[lang_idx]
        current_lang = self.config.get_language()
        if new_lang == current_lang:
            return
        self.config.set_language(new_lang)
        QMessageBox.information(
            self,
            self._("language_changed_title"),
            self._("restart_needed_message"),
        )
        self._save_config_values()
        # Reiniciar la aplicación para aplicar el idioma (igual que la versión GTK3)
        QApplication.instance().quit()
        subprocess.Popen([sys.executable] + sys.argv)

    # ─────────────────────────────────────────────────────────────────────────
    # Pestaña de Grabación  (reemplaza create_recorder_tab en GTK3)
    # ─────────────────────────────────────────────────────────────────────────
    def _create_recorder_tab(self) -> QWidget:
        widget = QWidget()
        outer  = QVBoxLayout(widget)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # ── Sección central ───────────────────────────────────────────────────
        center_widget = QWidget()
        center_layout = QVBoxLayout(center_widget)
        center_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        center_layout.setSpacing(14)
        center_layout.setContentsMargins(20, 24, 20, 16)

        # Estado de grabación
        self.status_label = QLabel(
            f'<span style="color:gray">{self._("ready_to_record")}</span>'
        )
        self.status_label.setTextFormat(Qt.TextFormat.RichText)
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        center_layout.addWidget(self.status_label)

        # Contador de tiempo
        self.time_label = QLabel('<b style="font-size:22pt">00:00:00</b>')
        self.time_label.setTextFormat(Qt.TextFormat.RichText)
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        center_layout.addWidget(self.time_label)

        # ── Panel de estadísticas  (Gtk.Frame → QGroupBox) ───────────────────
        stats_group = QGroupBox(self._("recording_info"))
        stats_group.setSizePolicy(
            QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed
        )
        stats_grid = QGridLayout(stats_group)
        stats_grid.setSpacing(6)
        stats_grid.setContentsMargins(10, 6, 10, 6)

        for row, (key, default_val) in enumerate([
            ("file_size_label", "0 KB"),
            ("bit_rate_label",  "128 kbps"),
            ("format_label",    "MP3"),
        ]):
            lbl = QLabel(self._(key))
            lbl.setAlignment(Qt.AlignmentFlag.AlignLeft)
            val = QLabel(default_val)
            val.setAlignment(Qt.AlignmentFlag.AlignLeft)
            stats_grid.addWidget(lbl, row, 0)
            stats_grid.addWidget(val, row, 1)
            self.stat_labels[key] = val

        center_layout.addWidget(stats_group, 0, Qt.AlignmentFlag.AlignHCenter)

        # ── Botones de control ────────────────────────────────────────────────
        btn_widget = QWidget()
        btn_layout = QHBoxLayout(btn_widget)
        btn_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        btn_layout.setSpacing(14)

        self.record_button = QPushButton(
            QIcon.fromTheme("media-record"), ""
        )
        self.record_button.setObjectName("recordButton")
        self.record_button.setIconSize(QSize(32, 32))
        self.record_button.setToolTip(self._("record"))
        self.record_button.clicked.connect(self._on_record_clicked)
        btn_layout.addWidget(self.record_button)

        self.pause_button = QPushButton(
            QIcon.fromTheme("media-playback-pause"), ""
        )
        self.pause_button.setObjectName("controlButton")
        self.pause_button.setIconSize(QSize(24, 24))
        self.pause_button.setToolTip(self._("pause"))
        self.pause_button.setEnabled(False)
        self.pause_button.clicked.connect(self._on_pause_clicked)
        btn_layout.addWidget(self.pause_button)

        self.stop_button = QPushButton(
            QIcon.fromTheme("media-playback-stop"), ""
        )
        self.stop_button.setObjectName("controlButton")
        self.stop_button.setIconSize(QSize(24, 24))
        self.stop_button.setToolTip(self._("stop"))
        self.stop_button.setEnabled(False)
        self.stop_button.clicked.connect(self._on_stop_clicked)
        btn_layout.addWidget(self.stop_button)

        center_layout.addWidget(btn_widget)
        outer.addWidget(center_widget, stretch=1)

        # ── Sección inferior: toggle + ajustes (Gtk.Revealer → setVisible) ───
        bottom_widget = QWidget()
        bottom_layout = QVBoxLayout(bottom_widget)
        bottom_layout.setContentsMargins(10, 0, 10, 10)
        bottom_layout.setSpacing(6)

        toggle_row = QWidget()
        toggle_row_layout = QHBoxLayout(toggle_row)
        toggle_row_layout.setContentsMargins(0, 0, 0, 0)
        toggle_row_layout.addStretch()

        self.settings_toggle = QPushButton(self._("recording_settings"))
        self.settings_toggle.setObjectName("settingsToggle")
        self.settings_toggle.setCheckable(True)
        self.settings_toggle.setChecked(False)
        self.settings_toggle.clicked.connect(
            lambda checked: self.options_widget.setVisible(checked)
        )
        toggle_row_layout.addWidget(self.settings_toggle)
        bottom_layout.addWidget(toggle_row)

        self.options_widget = self._create_recording_options_widget()
        self.options_widget.setVisible(False)
        bottom_layout.addWidget(self.options_widget)

        outer.addWidget(bottom_widget, stretch=0)
        return widget

    # ─────────────────────────────────────────────────────────────────────────
    # Grid de opciones de grabación  (reemplaza create_recording_options_grid)
    # ─────────────────────────────────────────────────────────────────────────
    def _create_recording_options_widget(self) -> QWidget:
        frame = QFrame()
        frame.setFrameShape(QFrame.Shape.StyledPanel)
        outer = QGridLayout(frame)
        outer.setSpacing(10)
        outer.setContentsMargins(8, 8, 8, 8)

        # ── Audio Settings ────────────────────────────────────────────────────
        audio_group = QGroupBox(self._("audio_settings"))
        audio_grid  = QGridLayout(audio_group)
        audio_grid.setSpacing(6)
        audio_grid.setContentsMargins(10, 6, 10, 8)

        audio_grid.addWidget(QLabel(self._("input_device")), 0, 0)
        device_combo = QComboBox()
        device_combo.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed
        )
        self.option_combos["device"] = device_combo
        audio_grid.addWidget(device_combo, 0, 1)

        audio_grid.addWidget(QLabel(self._("channels")), 1, 0)
        ch_combo = QComboBox()
        ch_combo.addItems([self._("mono"), self._("stereo")])
        ch_combo.setCurrentIndex(1)
        self.option_combos["channels"] = ch_combo
        audio_grid.addWidget(ch_combo, 1, 1)

        audio_grid.addWidget(QLabel(self._("sample_rate")), 2, 0)
        sr_combo = QComboBox()
        sr_combo.addItems(["44.1 kHz", "48 kHz", "96 kHz"])
        sr_combo.setCurrentIndex(0)
        self.option_combos["sample_rate"] = sr_combo
        audio_grid.addWidget(sr_combo, 2, 1)

        outer.addWidget(audio_group, 0, 0)

        # ── Quality Settings ──────────────────────────────────────────────────
        qual_group = QGroupBox(self._("quality_settings"))
        qual_grid  = QGridLayout(qual_group)
        qual_grid.setSpacing(6)
        qual_grid.setContentsMargins(10, 6, 10, 8)

        qual_grid.addWidget(QLabel(self._("format")), 0, 0)
        fmt_combo = QComboBox()
        fmt_combo.addItems(["MP3", "M4A", "OGG", "WAV", "FLAC"])
        fmt_combo.setCurrentIndex(0)
        self.option_combos["format"] = fmt_combo
        qual_grid.addWidget(fmt_combo, 0, 1)

        qual_grid.addWidget(QLabel(self._("quality")), 1, 0)
        quality_combo = QComboBox()
        quality_combo.addItems([
            f'{self._("low")} (96 kbps)',
            f'{self._("medium")} (128 kbps)',
            f'{self._("high")} (192 kbps)',
            f'{self._("high")} (320 kbps)',
        ])
        quality_combo.setCurrentIndex(1)
        self.option_combos["quality"] = quality_combo
        qual_grid.addWidget(quality_combo, 1, 1)

        fmt_combo.currentIndexChanged.connect(self._on_format_quality_changed)
        quality_combo.currentIndexChanged.connect(self._on_format_quality_changed)

        outer.addWidget(qual_group, 0, 1)

        # ── Save Settings ─────────────────────────────────────────────────────
        save_group = QGroupBox(self._("save_settings"))
        save_grid  = QGridLayout(save_group)
        save_grid.setSpacing(6)
        save_grid.setContentsMargins(10, 6, 10, 8)

        save_grid.addWidget(QLabel(self._("location")), 0, 0)
        loc_widget = QWidget()
        loc_layout = QHBoxLayout(loc_widget)
        loc_layout.setContentsMargins(0, 0, 0, 0)
        loc_layout.setSpacing(4)
        self.location_entry = QLineEdit(str(Path.home() / "Music"))
        self.location_entry.setReadOnly(True)
        loc_layout.addWidget(self.location_entry)
        browse_btn = QPushButton("…")
        browse_btn.setFixedWidth(32)
        browse_btn.setToolTip(self._("select"))
        browse_btn.clicked.connect(self._on_browse_location)
        loc_layout.addWidget(browse_btn)
        save_grid.addWidget(loc_widget, 0, 1)

        save_grid.addWidget(QLabel(self._("prefix")), 1, 0)
        self.prefix_entry = QLineEdit("recording")
        self.prefix_entry.setPlaceholderText("recording")
        save_grid.addWidget(self.prefix_entry, 1, 1)

        self.auto_timestamp_check = QCheckBox(self._("add_timestamp"))
        self.auto_timestamp_check.setChecked(True)
        save_grid.addWidget(self.auto_timestamp_check, 2, 0, 1, 2)

        outer.addWidget(save_group, 1, 0)

        # ── Advanced (placeholder) ────────────────────────────────────────────
        adv_group  = QGroupBox(self._("advanced"))
        adv_layout = QVBoxLayout(adv_group)
        adv_lbl = QLabel(self._("advanced_info"))
        adv_lbl.setEnabled(False)
        adv_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        adv_layout.addWidget(adv_lbl)
        outer.addWidget(adv_group, 1, 1)

        return frame

    # ─────────────────────────────────────────────────────────────────────────
    # Pestaña de Biblioteca  (reemplaza create_library_tab en GTK3)
    # La Gtk.TreeView/ListStore se reemplaza por QTableWidget con checkboxes.
    # ─────────────────────────────────────────────────────────────────────────
    def _create_library_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(8)

        # ── Barra de búsqueda ─────────────────────────────────────────────────
        search_widget = QWidget()
        search_layout = QHBoxLayout(search_widget)
        search_layout.setContentsMargins(0, 0, 0, 0)
        search_layout.setSpacing(4)

        search_icon = QLabel()
        search_icon.setPixmap(
            QIcon.fromTheme("system-search").pixmap(QSize(16, 16))
        )
        search_layout.addWidget(search_icon)

        self.search_entry = QLineEdit()
        self.search_entry.setPlaceholderText(self._("search_placeholder"))
        self.search_entry.textChanged.connect(self._on_search_changed)
        search_layout.addWidget(self.search_entry)

        clear_btn = QPushButton(QIcon.fromTheme("edit-clear"), "")
        clear_btn.setFixedSize(QSize(28, 28))
        clear_btn.clicked.connect(self.search_entry.clear)
        search_layout.addWidget(clear_btn)

        layout.addWidget(search_widget)

        # ── Tabla de grabaciones ──────────────────────────────────────────────
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels([
            "", self._("filename"), self._("size"), self._("duration")
        ])
        hh = self.table.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(0, 36)
        hh.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        hh.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(2, 100)
        hh.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(3, 80)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.itemDoubleClicked.connect(self._on_row_double_clicked)
        self.table.itemChanged.connect(self._on_table_item_changed)
        layout.addWidget(self.table)

        # ── Botones de acción ─────────────────────────────────────────────────
        action_widget = QWidget()
        action_layout = QHBoxLayout(action_widget)
        action_layout.setContentsMargins(0, 0, 0, 0)
        action_layout.setSpacing(6)

        self.select_all_button = QPushButton(self._("select_all"))
        self.select_all_button.clicked.connect(self._on_select_all_clicked)
        action_layout.addWidget(self.select_all_button)

        self.play_button = QPushButton(
            QIcon.fromTheme("media-playback-start"), self._("play")
        )
        self.play_button.setEnabled(False)
        self.play_button.clicked.connect(self._on_play_clicked)
        action_layout.addWidget(self.play_button)

        self.delete_button = QPushButton(
            QIcon.fromTheme("user-trash"), self._("delete")
        )
        self.delete_button.setEnabled(False)
        self.delete_button.clicked.connect(self._on_delete_clicked)
        action_layout.addWidget(self.delete_button)

        self.open_folder_button = QPushButton(
            QIcon.fromTheme("folder"), self._("open_folder")
        )
        self.open_folder_button.clicked.connect(self._on_open_folder_clicked)
        action_layout.addWidget(self.open_folder_button)

        action_layout.addStretch()

        export_btn = QPushButton(
            QIcon.fromTheme("document-save-as"), self._("export")
        )
        export_btn.setToolTip(self._("export_tooltip"))
        export_btn.clicked.connect(self._on_export_clicked)
        action_layout.addWidget(export_btn)

        layout.addWidget(action_widget)
        return widget

    # ─────────────────────────────────────────────────────────────────────────
    # Carga y guardado de configuración
    # ─────────────────────────────────────────────────────────────────────────
    def _load_config_values(self):
        saved_location = self.config.get_option("save_location")
        if saved_location and Path(saved_location).exists():
            self.location_entry.setText(saved_location)
        else:
            self.location_entry.setText(str(Path.home() / "Music"))

        self.prefix_entry.setText(
            self.config.get_option("filename_prefix", "recording")
        )
        self.auto_timestamp_check.setChecked(
            self.config.get_option("add_timestamp", True)
        )

        # Restaurar dispositivo de entrada por nombre
        saved_device_name = self.config.get_option("input_device_name")
        device_combo = self.option_combos.get("device")
        if device_combo:
            devices = self.audio_manager.get_input_devices()
            device_combo.blockSignals(True)
            device_combo.clear()
            for d in devices:
                device_combo.addItem(d["name"])
            if saved_device_name:
                idx = next(
                    (i for i, d in enumerate(devices)
                     if d["name"] == saved_device_name), 0
                )
                device_combo.setCurrentIndex(idx)
            device_combo.blockSignals(False)

        # Orden: channels → sample_rate → format → quality (igual que GTK3)
        self.option_combos["channels"].setCurrentIndex(
            self.config.get_option("channels_idx", 1)
        )
        self.option_combos["sample_rate"].setCurrentIndex(
            self.config.get_option("sample_rate_idx", 0)
        )
        self.option_combos["format"].setCurrentIndex(
            self.config.get_option("format_idx", 0)
        )
        self.option_combos["quality"].setCurrentIndex(
            self.config.get_option("quality_idx", 1)
        )
        self._refresh_stats_panel()

    def _save_config_values(self):
        self.config.set_option("save_location",    self.location_entry.text())
        self.config.set_option("filename_prefix",  self.prefix_entry.text())
        self.config.set_option("add_timestamp",    self.auto_timestamp_check.isChecked())
        self.config.set_option("format_idx",       self.option_combos["format"].currentIndex())
        self.config.set_option("quality_idx",      self.option_combos["quality"].currentIndex())
        self.config.set_option("sample_rate_idx",  self.option_combos["sample_rate"].currentIndex())
        self.config.set_option("channels_idx",     self.option_combos["channels"].currentIndex())

        device_idx = self.option_combos["device"].currentIndex()
        devices    = self.audio_manager.get_input_devices()
        if 0 <= device_idx < len(devices):
            self.config.set_option("input_device_name", devices[device_idx]["name"])

        self.config._save_config()

    # ─────────────────────────────────────────────────────────────────────────
    # Evento de cierre  (reemplaza on_delete_event)
    # ─────────────────────────────────────────────────────────────────────────
    def closeEvent(self, event):
        if self.recording:
            self._stop_recording_pipeline()
            time.sleep(0.3)
        self._save_config_values()
        event.accept()

    # ─────────────────────────────────────────────────────────────────────────
    # Selector de carpeta
    # ─────────────────────────────────────────────────────────────────────────
    def _on_browse_location(self):
        folder = QFileDialog.getExistingDirectory(
            self,
            self._("choose_location_title"),
            self.location_entry.text(),
        )
        if folder:
            self.location_entry.setText(folder)

    # ─────────────────────────────────────────────────────────────────────────
    # Helpers de estadísticas
    # ─────────────────────────────────────────────────────────────────────────
    def _on_format_quality_changed(self, _index: int):
        if not self.recording:
            self._refresh_stats_panel()

    def _refresh_stats_panel(self):
        fmt_idx  = self.option_combos["format"].currentIndex()
        qual_idx = self.option_combos["quality"].currentIndex()
        if fmt_idx < 0 or qual_idx < 0:
            return
        ext     = self.FORMAT_MAP[fmt_idx][0]
        bitrate = self.QUALITY_MAP[qual_idx]
        self._update_stats(ext, bitrate)

    def _update_stats(self, format_ext: str, bitrate: int):
        if "bit_rate_label" in self.stat_labels:
            self.stat_labels["bit_rate_label"].setText(f"{int(bitrate / 1000)} kbps")
        if "format_label" in self.stat_labels:
            self.stat_labels["format_label"].setText(format_ext.upper())

    # ─────────────────────────────────────────────────────────────────────────
    # Pipeline GStreamer
    # ─────────────────────────────────────────────────────────────────────────
    def _get_save_path(self) -> Path:
        base_path = Path(self.location_entry.text())
        prefix    = self.prefix_entry.text() or "recording"
        fmt_idx   = self.option_combos["format"].currentIndex()
        ext       = self.FORMAT_MAP[fmt_idx][0]

        if self.auto_timestamp_check.isChecked():
            ts       = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{prefix}_{ts}.{ext}"
        else:
            i = 1
            while True:
                filename = f"{prefix}_{i:03d}.{ext}"
                if not (base_path / filename).exists():
                    break
                i += 1
        return base_path / filename

    def _build_pipeline(self) -> Gst.Pipeline:
        pipeline = Gst.Pipeline()

        device_idx  = self.option_combos["device"].currentIndex()
        devices     = self.audio_manager.get_input_devices()
        device      = devices[device_idx] if device_idx < len(devices) else devices[0]

        fmt_idx      = self.option_combos["format"].currentIndex()
        qual_idx     = self.option_combos["quality"].currentIndex()
        sr_idx       = self.option_combos["sample_rate"].currentIndex()
        ch_idx       = self.option_combos["channels"].currentIndex()

        ext, enc_name, mux_name = self.FORMAT_MAP[fmt_idx]
        bitrate     = self.QUALITY_MAP[qual_idx]
        sample_rate = self.SAMPLE_RATE_MAP[sr_idx]
        channels    = self.CHANNELS_MAP[ch_idx]

        src = Gst.parse_launch(self.audio_manager.get_gst_source(device["id"]))
        src.set_name("src")

        conv     = Gst.ElementFactory.make("audioconvert",  "conv")
        resample = Gst.ElementFactory.make("audioresample",  "resample")
        caps     = Gst.Caps.from_string(
            f"audio/x-raw,rate={sample_rate},channels={channels}"
        )
        flt = Gst.ElementFactory.make("capsfilter", "filter")
        flt.set_property("caps", caps)

        encoder = Gst.ElementFactory.make(enc_name, "enc")
        if not encoder:
            raise ValueError(
                f"No se pudo crear el encoder '{enc_name}'. "
                "Comprueba los plugins de GStreamer."
            )

        if ext == "mp3":
            encoder.set_property("bitrate", int(bitrate / 1000))
        elif ext in ("m4a", "ogg"):
            encoder.set_property("bitrate", bitrate)

        muxer = Gst.ElementFactory.make(mux_name, "mux") if mux_name else None

        sink = Gst.ElementFactory.make("filesink", "sink")
        sink.set_property("location", str(self.output_file))

        elements = [src, conv, resample, flt, encoder]
        if muxer:
            elements.append(muxer)
        elements.append(sink)

        for elem in elements:
            pipeline.add(elem)

        for i in range(len(elements) - 1):
            if not elements[i].link(elements[i + 1]):
                raise Exception(
                    f"Error al enlazar "
                    f"{elements[i].get_name()} → {elements[i+1].get_name()}"
                )
        return pipeline

    # ── Poll del bus GStreamer (reemplaza bus.add_signal_watch + GLib loop) ───
    def _poll_gst_bus(self):
        if not self.pipeline:
            return
        bus = self.pipeline.get_bus()
        while True:
            msg = bus.pop_filtered(
                Gst.MessageType.ERROR
                | Gst.MessageType.EOS
                | Gst.MessageType.STATE_CHANGED
            )
            if msg is None:
                break
            self._on_bus_message(bus, msg)

    def _on_bus_message(self, bus, message):
        t = message.type

        if t == Gst.MessageType.ERROR:
            err, debug = message.parse_error()
            print(f"GStreamer Error: {err}", debug)
            self._reset_recording_state()
            self.status_label.setText(
                f'<span style="color:red">Error: {err}</span>'
            )
            self.recording = False
            if self.pipeline:
                self.pipeline.set_state(Gst.State.NULL)
            self._stop_recording_timers()

        elif t == Gst.MessageType.EOS:
            if self.pipeline:
                self.pipeline.set_state(Gst.State.NULL)
            self.recording = False
            self._reset_recording_state()
            self.status_label.setText(
                f'<span style="color:green">✓ {self._("stopped")}</span>'
            )
            self.time_label.setText('<b style="font-size:22pt">00:00:00</b>')
            self._load_recordings()
            self._stop_recording_timers()

        elif t == Gst.MessageType.STATE_CHANGED:
            if message.src == self.pipeline:
                _, new_state, _ = message.parse_state_changed()
                if new_state == Gst.State.PLAYING:
                    self.status_label.setText(
                        f'<span style="color:red">● {self._("recording")}</span>'
                    )
                elif new_state == Gst.State.PAUSED:
                    self.status_label.setText(
                        f'<span style="color:orange">⏸ {self._("paused")}</span>'
                    )

    # ─────────────────────────────────────────────────────────────────────────
    # Controles de grabación
    # ─────────────────────────────────────────────────────────────────────────
    def _on_record_clicked(self):
        if self.recording:
            return
        self.output_file = self._get_save_path()
        if not self.output_file.parent.exists():
            try:
                self.output_file.parent.mkdir(parents=True, exist_ok=True)
            except Exception as e:
                self.status_label.setText(
                    f'<span style="color:red">Error: {e}</span>'
                )
                return
        try:
            self.pipeline = self._build_pipeline()
            self.pipeline.set_state(Gst.State.PLAYING)
            self.recording = True
            self.paused    = False

            self.record_button.setEnabled(False)
            self.pause_button.setEnabled(True)
            self.stop_button.setEnabled(True)

            fmt_idx  = self.option_combos["format"].currentIndex()
            qual_idx = self.option_combos["quality"].currentIndex()
            self._update_stats(self.FORMAT_MAP[fmt_idx][0], self.QUALITY_MAP[qual_idx])

            # Arrancar los tres timers
            self._bus_timer.start()
            self._time_timer.start()
            self._size_timer.start()

        except Exception as e:
            print(f"Pipeline Error: {e}")
            self._reset_recording_state()
            self.status_label.setText(
                f'<span style="color:red">Error: {e}</span>'
            )

    def _on_pause_clicked(self):
        if not (self.recording and self.pipeline):
            return
        self.paused = not self.paused
        if self.paused:
            self.pipeline.set_state(Gst.State.PAUSED)
            self.pause_button.setIcon(QIcon.fromTheme("media-playback-start"))
            self.pause_button.setToolTip(self._("resume"))
        else:
            self.pipeline.set_state(Gst.State.PLAYING)
            self.pause_button.setIcon(QIcon.fromTheme("media-playback-pause"))
            self.pause_button.setToolTip(self._("pause"))

    def _on_stop_clicked(self):
        if self.recording and self.pipeline:
            self._stop_recording_pipeline()
            self.stop_button.setEnabled(False)
            self.status_label.setText(
                f'<span style="color:gray">{self._("finalizing")}</span>'
            )

    def _stop_recording_pipeline(self):
        if self.pipeline:
            self.pipeline.send_event(Gst.Event.new_eos())

    def _stop_recording_timers(self):
        self._bus_timer.stop()
        self._time_timer.stop()
        self._size_timer.stop()

    def _reset_recording_state(self):
        self.record_button.setEnabled(True)
        self.pause_button.setEnabled(False)
        self.stop_button.setEnabled(False)
        self.pause_button.setIcon(QIcon.fromTheme("media-playback-pause"))
        if "file_size_label" in self.stat_labels:
            self.stat_labels["file_size_label"].setText("0 KB")
        self._stop_recording_timers()

    # ─────────────────────────────────────────────────────────────────────────
    # Callbacks de los QTimers (reemplazan los hilos update_time / update_file_size)
    # ─────────────────────────────────────────────────────────────────────────
    def _tick_time(self):
        """Actualiza el contador de tiempo desde el hilo principal via QTimer."""
        if self.pipeline and not self.paused:
            try:
                ok, pos = self.pipeline.query_position(Gst.Format.TIME)
                if ok:
                    secs = pos / Gst.SECOND
                    h, r = divmod(int(secs), 3600)
                    m, s = divmod(r, 60)
                    self.time_label.setText(
                        f'<b style="font-size:22pt">{h:02}:{m:02}:{s:02}</b>'
                    )
            except Exception:
                pass

    def _tick_file_size(self):
        """Actualiza el tamaño del fichero desde el hilo principal via QTimer."""
        if self.output_file and self.output_file.exists():
            try:
                size = self.output_file.stat().st_size
                if "file_size_label" in self.stat_labels:
                    self.stat_labels["file_size_label"].setText(
                        self._format_bytes(size)
                    )
            except Exception:
                pass

    @staticmethod
    def _format_bytes(size: float) -> str:
        for unit in ("B", "KB", "MB", "GB"):
            if size < 1024.0:
                return f"{size:.2f} {unit}"
            size /= 1024.0
        return f"{size:.2f} TB"

    # ─────────────────────────────────────────────────────────────────────────
    # Acciones de la biblioteca
    # ─────────────────────────────────────────────────────────────────────────
    def _on_search_changed(self, text: str):
        text = text.lower()
        for row in range(self.table.rowCount()):
            item = self.table.item(row, 1)
            self.table.setRowHidden(
                row, bool(text) and not (item and text in item.text().lower())
            )

    def _on_table_item_changed(self, item: QTableWidgetItem):
        if item.column() == 0:
            self._update_action_buttons()

    def _on_row_double_clicked(self, item: QTableWidgetItem):
        row  = item.row()
        name = self.table.item(row, 1)
        if name:
            fp = Path(self.location_entry.text()) / name.text()
            if fp.exists():
                subprocess.Popen(["xdg-open", str(fp)])

    def _on_select_all_clicked(self):
        all_checked = all(
            self.table.item(r, 0) is not None
            and self.table.item(r, 0).checkState() == Qt.CheckState.Checked
            for r in range(self.table.rowCount())
        )
        new_state = (
            Qt.CheckState.Unchecked if all_checked else Qt.CheckState.Checked
        )
        self.table.blockSignals(True)
        for r in range(self.table.rowCount()):
            chk = self.table.item(r, 0)
            if chk:
                chk.setCheckState(new_state)
        self.table.blockSignals(False)
        self._update_action_buttons()

    def _on_play_clicked(self):
        for r in range(self.table.rowCount()):
            chk = self.table.item(r, 0)
            if chk and chk.checkState() == Qt.CheckState.Checked:
                name = self.table.item(r, 1)
                if name:
                    fp = Path(self.location_entry.text()) / name.text()
                    if fp.exists():
                        subprocess.Popen(["xdg-open", str(fp)])

    def _on_delete_clicked(self):
        selected_rows = [
            r for r in range(self.table.rowCount())
            if self.table.item(r, 0)
            and self.table.item(r, 0).checkState() == Qt.CheckState.Checked
        ]
        if not selected_rows:
            return

        reply = QMessageBox.question(
            self,
            self._("delete"),
            self._("delete_confirm").format(len(selected_rows))
            + "\n"
            + self._("delete_warning"),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            for r in sorted(selected_rows, reverse=True):
                name = self.table.item(r, 1)
                if name:
                    fp = Path(self.location_entry.text()) / name.text()
                    try:
                        if fp.exists():
                            fp.unlink()
                    except Exception as e:
                        print(f"Delete error: {e}")
                self.table.removeRow(r)
            self._update_action_buttons()

    def _on_open_folder_clicked(self):
        folder = Path(self.location_entry.text())
        if folder.exists():
            subprocess.Popen(["xdg-open", str(folder)])

    def _on_export_clicked(self):
        folder = QFileDialog.getExistingDirectory(
            self, self._("choose_location_title")
        )
        if not folder:
            return
        export_path = Path(folder)
        count = 0
        for r in range(self.table.rowCount()):
            chk = self.table.item(r, 0)
            if chk and chk.checkState() == Qt.CheckState.Checked:
                name = self.table.item(r, 1)
                if name:
                    source = Path(self.location_entry.text()) / name.text()
                    dest   = export_path / name.text()
                    try:
                        shutil.copy2(source, dest)
                        count += 1
                    except Exception as e:
                        print(f"Export error: {e}")
        if count > 0:
            QMessageBox.information(
                self, "OK", self._("exported_files").format(count)
            )

    def _update_action_buttons(self):
        selected = any(
            self.table.item(r, 0)
            and self.table.item(r, 0).checkState() == Qt.CheckState.Checked
            for r in range(self.table.rowCount())
        )
        self.play_button.setEnabled(selected)
        self.delete_button.setEnabled(selected)

    # ─────────────────────────────────────────────────────────────────────────
    # Carga de grabaciones  (reemplaza load_recordings)
    # ─────────────────────────────────────────────────────────────────────────
    def _load_recordings(self):
        self.table.blockSignals(True)
        self.table.setRowCount(0)

        folder = Path(self.location_entry.text())
        if not folder.exists():
            self.table.blockSignals(False)
            return

        audio_files = sorted(
            [f for f in folder.iterdir()
             if f.is_file() and f.suffix.lower()
             in (".mp3", ".m4a", ".ogg", ".wav", ".flac")],
            key=lambda f: f.stat().st_mtime,
            reverse=True,
        )

        for fp in audio_files:
            try:
                size     = self._format_bytes(fp.stat().st_size)
                duration = self._get_audio_duration(fp)
                row      = self.table.rowCount()
                self.table.insertRow(row)

                # Columna 0 — checkbox de selección
                chk = QTableWidgetItem()
                chk.setCheckState(Qt.CheckState.Unchecked)
                chk.setFlags(
                    Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsEnabled
                )
                self.table.setItem(row, 0, chk)

                # Columnas 1–3
                for col, text in enumerate([fp.name, size, duration], start=1):
                    item = QTableWidgetItem(text)
                    item.setFlags(
                        Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable
                    )
                    self.table.setItem(row, col, item)
            except Exception:
                pass

        self.table.blockSignals(False)
        self._update_action_buttons()

    def _get_audio_duration(self, filepath: Path) -> str:
        try:
            discoverer = GstPbutils.Discoverer()
            info = discoverer.discover_uri(f"file://{filepath}")
            dur  = info.get_duration()
            if dur != Gst.CLOCK_TIME_NONE:
                secs = dur / Gst.SECOND
                m, s = divmod(int(secs), 60)
                return f"{m:02d}:{s:02d}"
        except Exception as e:
            print(f"Discovery error for {filepath}: {e}")
        return "00:00"

    # ─────────────────────────────────────────────────────────────────────────
    # Cambio de dispositivo de audio desde el hilo monitor
    # ─────────────────────────────────────────────────────────────────────────
    def _on_device_changed(self, device: dict):
        combo = self.option_combos.get("device")
        if not combo:
            return
        devices      = self.audio_manager.get_input_devices()
        current_text = combo.currentText()
        combo.blockSignals(True)
        combo.clear()
        found_idx = 0
        for i, d in enumerate(devices):
            combo.addItem(d["name"])
            if d["name"] == current_text:
                found_idx = i
        combo.setCurrentIndex(found_idx)
        combo.blockSignals(False)

    # ─────────────────────────────────────────────────────────────────────────
    # Diálogo «Acerca de»  —  diseño Debbie / Éclair
    # ─────────────────────────────────────────────────────────────────────────
    def _show_about_dialog(self):
        """Diálogo Acerca de con el mismo diseño que Debbie/Éclair."""
        dlg = QDialog(self)
        dlg.setWindowTitle(f"{self._('about')} CuerdRec")
        dlg.setModal(True)
        dlg.setMinimumWidth(340)

        layout = QVBoxLayout(dlg)
        layout.setContentsMargins(24, 24, 24, 16)
        layout.setSpacing(8)

        # ── Icono 96×96 ───────────────────────────────────────────────────────
        icon_paths = [
            "/usr/share/icons/cuerdrec.svg",
            "/usr/share/icons/hicolor/scalable/apps/cuerdrec.svg",
            os.path.join(os.path.dirname(__file__), "cuerdrec.svg"),
        ]
        for path in icon_paths:
            if os.path.exists(path):
                pix_lbl = QLabel()
                pix = QPixmap(path).scaled(
                    96, 96,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
                pix_lbl.setPixmap(pix)
                pix_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
                layout.addWidget(pix_lbl)
                break
        else:
            fallback = QLabel()
            pm = QIcon.fromTheme("audio-input-microphone").pixmap(QSize(96, 96))
            fallback.setPixmap(pm)
            fallback.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(fallback)

        # ── Nombre del programa ───────────────────────────────────────────────
        name_lbl = QLabel("<b style='font-size:16pt'>CuerdRec</b>")
        name_lbl.setTextFormat(Qt.TextFormat.RichText)
        name_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(name_lbl)

        # ── Versión ───────────────────────────────────────────────────────────
        ver_lbl = QLabel("3.0.1a")
        ver_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(ver_lbl)

        # ── Descripción ───────────────────────────────────────────────────────
        desc_lbl = QLabel(self._("app_description"))
        desc_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc_lbl.setWordWrap(True)
        layout.addWidget(desc_lbl)

        # ── Sitio web ─────────────────────────────────────────────────────────
        website = "https://cuerdos.github.io"
        url_lbl = QLabel(f'<a href="{website}">{self._("website_label")}</a>')
        url_lbl.setTextFormat(Qt.TextFormat.RichText)
        url_lbl.setOpenExternalLinks(True)
        url_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(url_lbl)

        # ── Copyright ─────────────────────────────────────────────────────────
        copy_lbl = QLabel("🄯 2026 CuerdOS — GPL-3.0")
        copy_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(copy_lbl)

        layout.addSpacing(8)

        # ── Botón OK ──────────────────────────────────────────────────────────
        ok_btn = QPushButton("OK")
        ok_btn.clicked.connect(dlg.accept)
        layout.addWidget(ok_btn)

        dlg.exec()


# ═════════════════════════════════════════════════════════════════════════════
# Punto de entrada  (reemplaza CuerdRecApplication(Gtk.Application))
# ═════════════════════════════════════════════════════════════════════════════
def main():
    app = QApplication(sys.argv)
    app.setApplicationName("CuerdRec")
    app.setApplicationVersion("3.0.1a")
    app.setOrganizationName("CuerdOS")
    app.setDesktopFileName("cuerdrec")   # app_id de Wayland

    app.setStyleSheet(STYLESHEET)

    window = AudioRecorderWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
