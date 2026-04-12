import json
import locale
import os
from pathlib import Path

class ConfigManager:
    """Gestiona la configuración de la aplicación, incluyendo el idioma."""
    
    def __init__(self):
        self.config_dir = Path.home() / ".config" / "cuerdrec"
        self.config_dir.mkdir(parents=True, exist_ok=True)
        self.config_file = self.config_dir / "config.json"
        self._config = self._load_config()

    def _detect_system_language(self) -> str:
        """Detecta el idioma del sistema usando múltiples métodos."""
        supported = ["es", "en", "ko", "ja", "de", "it", "pt"]

        # Método 1: variables de entorno (más fiable en Linux/Wayland)
        for env_var in ("LANG", "LANGUAGE", "LC_ALL", "LC_MESSAGES"):
            val = os.environ.get(env_var, "")
            if val and val not in ("C", "POSIX"):
                lang_code = val.split(".")[0].split("_")[0].lower()
                if lang_code in supported:
                    return lang_code

        # Método 2: locale.getlocale() — reemplaza el deprecado getdefaultlocale()
        try:
            import locale as _locale
            loc = _locale.getlocale()[0]  # e.g. "es_MX" o "en_US"
            if loc and loc not in ("C", "POSIX"):
                lang_code = loc.split("_")[0].lower()
                if lang_code in supported:
                    return lang_code
        except Exception:
            pass

        return "en"

    def _load_config(self) -> dict:
        """Carga la configuración desde el archivo, o usa valores por defecto.

        El idioma SIEMPRE se detecta del sistema en cada arranque.
        Solo se respeta el idioma guardado si el usuario lo cambió
        explícitamente desde el menú (campo 'language_user_set': true).
        """
        system_lang = self._detect_system_language()

        default_config = {
            "language": system_lang,
            "language_user_set": False,
            "format": "mp3",
            "quality": "128k",
            "sample_rate": "44100",
            "channels": "stereo",
            "save_location": str(Path.home() / "Music"),
            "filename_prefix": "recording",
            "add_timestamp": True
        }

        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    saved = json.load(f)
                # Respetar idioma guardado SOLO si el usuario lo eligió manualmente
                if saved.get("language_user_set"):
                    default_config["language"] = saved.get("language", system_lang)
                    default_config["language_user_set"] = True
                # Restaurar el resto de opciones (formato, calidad, etc.)
                for key in ("format", "quality", "sample_rate", "channels",
                            "save_location", "filename_prefix", "add_timestamp",
                            "format_idx", "quality_idx", "sample_rate_idx",
                            "channels_idx", "input_device_name"):
                    if key in saved:
                        default_config[key] = saved[key]
                return default_config
            except (json.JSONDecodeError, IOError):
                print("Error loading config. Using defaults.")
                return default_config

        self._config = default_config
        self._save_config()
        return default_config

    def _save_config(self):
        """Guarda la configuración actual en el archivo."""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self._config, f, indent=4, ensure_ascii=False)
        except IOError as e:
            print(f"Error saving config: {e}")

    def get_language(self) -> str:
        """Obtiene el código de idioma actual."""
        return self._config.get("language", "en")

    def set_language(self, lang_code: str) -> bool:
        """Establece y guarda el nuevo idioma. Retorna True si cambió.
        Marca language_user_set=True para que se respete en próximos arranques.
        """
        if self._config.get("language") != lang_code:
            self._config["language"] = lang_code
            self._config["language_user_set"] = True
            self._save_config()
            return True
        return False
    
    def get_option(self, key: str, default=None):
        """Obtiene una opción de configuración."""
        return self._config.get(key, default)

    def set_option(self, key: str, value):
        """Establece y guarda una opción de configuración."""
        if self._config.get(key) != value:
            self._config[key] = value
            self._save_config()