"""
Módulo de traducción para CuerdRec
Proporciona traducción entre inglés, español, coreano, portugués, italiano, alemán y japonés para la interfaz de usuario
"""

# Diccionario de traducciones
TRANSLATIONS = {
    "es": {
        # Ventana principal
        "app_title": "CuerdRec",
        "ready_to_record": "Listo para grabar",
        "recorded": "Grabado",
        "input_device": "Dispositivo de entrada",
        
        # Menú
        "file": "Archivo",
        "quit": "Salir",
        "help": "Ayuda",
        
        # Estados/Indicadores
        "recording": "Grabando",
        "paused": "Pausado",
        "stopped": "Detenido",
        
        # Pestañas
        "recording_tab": "Grabación",
        "options_tab": "Opciones",
        
        # Botones de control
        "record": "Grabar",
        "pause": "Pausar",
        "resume": "Reanudar",
        "stop": "Detener",
        "play": "Reproducir",
        "delete": "Eliminar",
        
        # Lista de grabaciones
        "recordings": "Grabaciones",
        "filename": "Nombre de archivo", # Usado en la tabla
        "name": "Nombre", # Mantengo por si es usado en otro lado (aunque filename es más específico)
        "size": "Tamaño",
        "duration": "Duración", # ¡Nueva clave necesaria!
        "select_all": "Seleccionar todas",
        "delete_selection": "Eliminar selección",
        "open_folder": "Abrir carpeta",
        
        # Presets
        "presets": "Preajustes",
        "preset_podcast": "Podcast",
        "preset_music": "Música",
        "preset_voice": "Voz",
        
        # Opciones - Títulos de grupo (Necesarias para la UI de opciones)
        "recording_info": "Info de Grabación",
        "recording_settings": "⚙ Ajustes de Grabación",
        "audio_settings": "Ajustes de Audio",
        "quality_settings": "Ajustes de Calidad",
        "save_settings": "Ajustes de Guardado",
        "advanced": "Avanzado",
        "advanced_info": "Más opciones próximamente...",
        
        # Opciones - Etiquetas (Necesarias para la UI de opciones y estadísticas)
        "output_folder": "Carpeta de salida:",
        "select": "Seleccionar...",
        "location": "Ubicación",
        "prefix": "Prefijo",
        "add_timestamp": "Añadir marca de tiempo",
        "file_size_label": "Tamaño de Archivo:", # Necesaria para la estadística
        "bit_rate_label": "Tasa de Bits:",      # Necesaria para la estadística
        "format_label": "Formato:",             # Necesaria para la estadística
        "audio_source": "Fuente de audio:",
        "format": "Formato:",
        "quality": "Calidad:",
        "bitrate": "Bitrate:",
        "sample_rate": "Muestreo:",
        "channels": "Canales:",
        
        # Option values
        "default": "predeterminado",
        "mic": "micrófono",
        "line-in": "línea de entrada",
        "high": "Alta",
        "medium": "Media",
        "low": "Baja",
        "stereo": "Stereo",
        "mono": "Mono",
        
        # Idioma
        "language": "Idioma:",
        "language_spanish": "Español",
        "language_english": "English",
        "language_korean": "한국어",
        "language_portuguese": "Português",
        "language_italian": "Italiano",
        "language_german": "Deutsch",
        "language_japanese": "日本語",
        "save_language": "Guardar configuración",
        "language_saved": "Configuración de idioma guardada",
        "restart_needed_message": "El idioma ha sido cambiado. La aplicación se cerrará para aplicar los cambios. Por favor, reinicie CuerdRec.", # ¡Nueva clave necesaria!
        
        # Diálogo Acerca de
        "about": "Acerca de",
        "version": "2.0", # ¡Nueva clave necesaria!
        "website_label": "Sitio Web", # ¡Nueva clave necesaria!
        "app_description": "Aplicación para grabar audio utilizando GStreamer",
        "copyright": "🄯 2026 CuerdOS",
        
        # Varios (Necesarias para la biblioteca y manejo de errores)
        "search_placeholder": "Buscar grabaciones...", # ¡Nueva clave necesaria!
        "choose_location_title": "Elegir ubicación de guardado", # ¡Nueva clave necesaria!
        "export": "Exportar", # ¡Nueva clave necesaria!
        "export_tooltip": "Exportar grabaciones seleccionadas", # ¡Nueva clave necesaria!
        "language_changed_title": "Idioma Cambiado", # ¡Nueva clave necesaria!
        "restart_needed_menu_msg": "Por favor, reinicie la aplicación.", # ¡Nueva clave necesaria!
        "exported_files": "Exportados {} archivo(s)", # ¡Nueva clave necesaria!
        "delete_confirm": "Eliminar {} grabación(es)?", # ¡Nueva clave necesaria!
        "delete_warning": "Esta acción no se puede deshacer.", # ¡Nueva clave necesaria!
    },
    
    "en": {
        # Main window
        "app_title": "CuerdRec",
        "ready_to_record": "Ready to record",
        "recorded": "Recorded",
        "input_device": "Input Device",
        
        # Menu
        "file": "File",
        "quit": "Quit",
        "help": "Help",

        # Status/Indicators
        "recording": "Recording",
        "paused": "Paused",
        "stopped": "Stopped",
        
        # Tabs
        "recording_tab": "Recording",
        "options_tab": "Options",
        
        # Control buttons
        "record": "Record",
        "pause": "Pause",
        "resume": "Resume",
        "stop": "Stop",
        "play": "Play",
        "delete": "Delete",

        # Recordings list
        "recordings": "Recordings",
        "filename": "Filename",
        "name": "Name",
        "size": "Size",
        "duration": "Duration",
        "select_all": "Select all",
        "delete_selection": "Delete selection",
        "open_folder": "Open folder",
        
        # Presets
        "presets": "Presets",
        "preset_podcast": "Podcast",
        "preset_music": "Music",
        "preset_voice": "Voice",
        
        # Opciones - Títulos de grupo
        "recording_info": "Recording Info",
        "recording_settings": "⚙ Recording Settings",
        "audio_settings": "Audio Settings",
        "quality_settings": "Quality Settings",
        "save_settings": "Save Settings",
        "advanced": "Advanced",
        "advanced_info": "More options coming soon...",
        
        # Opciones - Etiquetas
        "output_folder": "Output Folder:",
        "select": "Select...",
        "location": "Location",
        "prefix": "Prefix",
        "add_timestamp": "Add timestamp",
        "file_size_label": "File Size:",
        "bit_rate_label": "Bit Rate:",
        "format_label": "Format:",
        "audio_source": "Audio source:",
        "format": "Format:",
        "quality": "Quality:",
        "bitrate": "Bitrate:",
        "sample_rate": "Sample rate:",
        "channels": "Channels:",
        
        # Option values
        "default": "default",
        "mic": "microphone",
        "line-in": "line-in",
        "high": "High",
        "medium": "Medium",
        "low": "Low",
        "stereo": "Stereo",
        "mono": "Mono",
        
        # Language
        "language": "Language:",
        "language_spanish": "Español",
        "language_english": "English",
        "language_korean": "한국어",
        "language_portuguese": "Português",
        "language_italian": "Italiano",
        "language_german": "Deutsch",
        "language_japanese": "日本語",
        "save_language": "Save configuration",
        "language_saved": "Language configuration saved",
        "restart_needed_message": "The language has been changed. The application will close to apply the changes. Please restart CuerdRec.",
        
        # About dialog
        "about": "About",
        "version": "2.0",
        "website_label": "Website",
        "app_description": "Application for recording audio using GStreamer",
        "copyright": "🄯 2026 CuerdOS",

        # Varios
        "search_placeholder": "Search recordings...",
        "choose_location_title": "Choose Save Location",
        "export": "Export",
        "export_tooltip": "Export selected recordings",
        "language_changed_title": "Language Changed",
        "restart_needed_menu_msg": "Please restart the application.",
        "exported_files": "Exported {} file(s)",
        "delete_confirm": "Delete {} recording(s)?",
        "delete_warning": "This action cannot be undone.",
    },
    
    "ko": {
        "app_title": "CuerdRec", "ready_to_record": "녹음 준비 완료", "recorded": "녹음됨", "input_device": "입력 장치", "file": "파일", "quit": "종료", "help": "도움말", "recording": "녹음 중", "paused": "일시 중지됨", "stopped": "중지됨", "recording_tab": "녹음", "options_tab": "옵션", "record": "녹음", "pause": "일시 중지", "resume": "재개", "stop": "중지", "play": "재생", "delete": "삭제", "recordings": "녹음 목록", "filename": "파일 이름", "name": "이름", "size": "크기", "duration": "기간", "select_all": "모두 선택", "delete_selection": "선택 삭제", "open_folder": "폴더 열기", "presets": "사전 설정", "preset_podcast": "팟캐스트", "preset_music": "음악", "preset_voice": "음성", "recording_info": "녹음 정보", "recording_settings": "⚙ 녹음 설정", "audio_settings": "오디오 설정", "quality_settings": "품질 설정", "save_settings": "저장 설정", "advanced": "고급", "advanced_info": "더 많은 옵션이 곧 제공됩니다...", "output_folder": "출력 폴더:", "select": "선택...", "location": "위치", "prefix": "접두사", "add_timestamp": "타임스탬프 추가", "file_size_label": "파일 크기:", "bit_rate_label": "비트 전송률:", "format_label": "형식:", "audio_source": "오디오 소스:", "format": "형식:", "quality": "품질:", "bitrate": "비트 전송률:", "sample_rate": "샘플 속도:", "channels": "채널:", "default": "기본", "mic": "마이크", "line-in": "라인 입력", "high": "높음", "medium": "중간", "low": "낮음", "stereo": "스테레오", "mono": "모노", "language": "언어:", "language_spanish": "Español", "language_english": "English", "language_korean": "한국어", "language_portuguese": "Português", "language_italian": "Italiano", "language_german": "Deutsch", "language_japanese": "日本語", "save_language": "설정 저장", "language_saved": "언어 설정이 저장되었습니다", "restart_needed_message": "언어가 변경되었습니다. 변경 사항을 적용하려면 애플리케이션이 종료됩니다. CuerdRec을 다시 시작하십시오.", "about": "정보", "version": "2.0", "website_label": "웹사이트", "app_description": "GStreamer를 사용한 오디오 녹음 애플리케이션", "copyright": "🄯 2026 CuerdOS", "search_placeholder": "녹음 검색...", "choose_location_title": "저장 위치 선택", "export": "내보내기", "export_tooltip": "선택한 녹음 내보내기", "language_changed_title": "언어 변경됨", "restart_needed_menu_msg": "애플리케이션을 다시 시작하십시오.", "exported_files": "{} 파일 내보내짐", "delete_confirm": "녹음 {}개 삭제하시겠습니까?", "delete_warning": "이 작업은 되돌릴 수 없습니다.",
    },
    
    "pt": {
        "app_title": "CuerdRec", "ready_to_record": "Pronto para gravar", "recorded": "Gravado", "input_device": "Dispositivo de Entrada", "file": "Arquivo", "quit": "Sair", "help": "Ajuda", "recording": "Gravando", "paused": "Pausado", "stopped": "Parado", "recording_tab": "Gravação", "options_tab": "Opções", "record": "Gravar", "pause": "Pausar", "resume": "Retomar", "stop": "Parar", "play": "Reproduzir", "delete": "Excluir", "recordings": "Gravações", "filename": "Nome do arquivo", "name": "Nome", "size": "Tamanho", "duration": "Duração", "select_all": "Selecionar tudo", "delete_selection": "Excluir seleção", "open_folder": "Abrir pasta", "presets": "Predefinições", "preset_podcast": "Podcast", "preset_music": "Música", "preset_voice": "Voz", "recording_info": "Informações de Gravação", "recording_settings": "⚙ Configurações de Gravação", "audio_settings": "Configurações de Áudio", "quality_settings": "Configurações de Qualidade", "save_settings": "Configurações de Salvamento", "advanced": "Avançado", "advanced_info": "Mais opções em breve...", "output_folder": "Pasta de Saída:", "select": "Selecionar...", "location": "Localização", "prefix": "Prefixo", "add_timestamp": "Adicionar timestamp", "file_size_label": "Tamanho do Arquivo:", "bit_rate_label": "Taxa de Bits:", "format_label": "Formato:", "audio_source": "Fonte de áudio:", "format": "Formato:", "quality": "Qualidade:", "bitrate": "Taxa de Bits:", "sample_rate": "Taxa de Amostragem:", "channels": "Canais:", "default": "padrão", "mic": "microfone", "line-in": "entrada de linha", "high": "Alta", "medium": "Média", "low": "Baixa", "stereo": "Estéreo", "mono": "Mono", "language": "Idioma:", "language_spanish": "Español", "language_english": "English", "language_korean": "한국어", "language_portuguese": "Português", "language_italian": "Italiano", "language_german": "Deutsch", "language_japanese": "日本語", "save_language": "Salvar configuração", "language_saved": "Configuração de idioma salva", "restart_needed_message": "O idioma foi alterado. O aplicativo será fechado para aplicar as alterações. Por favor, reinicie o CuerdRec.", "about": "Sobre", "version": "2.0", "website_label": "Website", "app_description": "Aplicativo para gravação de áudio usando GStreamer", "copyright": "🄯 2026 CuerdOS", "search_placeholder": "Pesquisar gravações...", "choose_location_title": "Escolher Local de Salvamento", "export": "Exportar", "export_tooltip": "Exportar gravações selecionadas", "language_changed_title": "Idioma Alterado", "restart_needed_menu_msg": "Por favor, reinicie o aplicativo.", "exported_files": "Exportado(s) {} arquivo(s)", "delete_confirm": "Excluir {} gravação(ões)?", "delete_warning": "Esta ação não pode ser desfeita.",
    },
    
    "it": {
        "app_title": "CuerdRec", "ready_to_record": "Pronto per registrare", "recorded": "Registrato", "input_device": "Dispositivo di Ingresso", "file": "File", "quit": "Esci", "help": "Aiuto", "recording": "Registrazione", "paused": "In pausa", "stopped": "Fermato", "recording_tab": "Registrazione", "options_tab": "Opzioni", "record": "Registra", "pause": "Pausa", "resume": "Riprendi", "stop": "Ferma", "play": "Riproduci", "delete": "Elimina", "recordings": "Registrazioni", "filename": "Nome file", "name": "Nome", "size": "Dimensione", "duration": "Durata", "select_all": "Seleziona tutti", "delete_selection": "Elimina selezione", "open_folder": "Apri cartella", "presets": "Preimpostazioni", "preset_podcast": "Podcast", "preset_music": "Musica", "preset_voice": "Voce", "recording_info": "Info Registrazione", "recording_settings": "⚙ Impostazioni Registrazione", "audio_settings": "Impostazioni Audio", "quality_settings": "Impostazioni Qualità", "save_settings": "Impostazioni di Salvataggio", "advanced": "Avanzate", "advanced_info": "Altre opzioni in arrivo...", "output_folder": "Cartella di Output:", "select": "Seleziona...", "location": "Posizione", "prefix": "Prefisso", "add_timestamp": "Aggiungi timestamp", "file_size_label": "Dimensione File:", "bit_rate_label": "Bitrate:", "format_label": "Formato:", "audio_source": "Sorgente audio:", "format": "Formato:", "quality": "Qualità:", "bitrate": "Bitrate:", "sample_rate": "Frequenza di Campionamento:", "channels": "Canali:", "default": "predefinito", "mic": "microfono", "line-in": "linea di ingresso", "high": "Alta", "medium": "Media", "low": "Bassa", "stereo": "Stereo", "mono": "Mono", "language": "Lingua:", "language_spanish": "Español", "language_english": "English", "language_korean": "한국어", "language_portuguese": "Português", "language_italian": "Italiano", "language_german": "Deutsch", "language_japanese": "日本語", "save_language": "Salva configurazione", "language_saved": "Configurazione lingua salvata", "restart_needed_message": "La lingua è stata cambiata. L'applicazione si chiuderà per applicare le modifiche. Si prega di riavviare CuerdRec.", "about": "Informazioni", "version": "2.0", "website_label": "Sito Web", "app_description": "Applicazione per la registrazione audio tramite GStreamer", "copyright": "🄯 2026 CuerdOS", "search_placeholder": "Cerca registrazioni...", "choose_location_title": "Scegli Posizione di Salvataggio", "export": "Esporta", "export_tooltip": "Esporta registrazioni selezionate", "language_changed_title": "Lingua Cambiata", "restart_needed_menu_msg": "Si prega di riavviare l'applicazione.", "exported_files": "Esportati {} file", "delete_confirm": "Eliminare {} registrazione(i)?", "delete_warning": "Questa azione non può essere annullata.",
    },
    
    "de": {
        "app_title": "CuerdRec", "ready_to_record": "Aufnahmebereit", "recorded": "Aufgenommen", "input_device": "Eingabegerät", "file": "Datei", "quit": "Beenden", "help": "Hilfe", "recording": "Aufnahme", "paused": "Pausiert", "stopped": "Gestoppt", "recording_tab": "Aufnahme", "options_tab": "Optionen", "record": "Aufnehmen", "pause": "Pause", "resume": "Fortsetzen", "stop": "Stoppen", "play": "Abspielen", "delete": "Löschen", "recordings": "Aufnahmen", "filename": "Dateiname", "name": "Name", "size": "Größe", "duration": "Dauer", "select_all": "Alle auswählen", "delete_selection": "Auswahl löschen", "open_folder": "Ordner öffnen", "presets": "Voreinstellungen", "preset_podcast": "Podcast", "preset_music": "Musik", "preset_voice": "Stimme", "recording_info": "Aufnahme-Info", "recording_settings": "⚙ Aufnahme-Einstellungen", "audio_settings": "Audio-Einstellungen", "quality_settings": "Qualitäts-Einstellungen", "save_settings": "Speicher-Einstellungen", "advanced": "Erweitert", "advanced_info": "Weitere Optionen folgen in Kürze...", "output_folder": "Ausgabeordner:", "select": "Auswählen...", "location": "Speicherort", "prefix": "Präfix", "add_timestamp": "Zeitstempel hinzufügen", "file_size_label": "Dateigröße:", "bit_rate_label": "Bitrate:", "format_label": "Format:", "audio_source": "Audioquelle:", "format": "Format:", "quality": "Qualität:", "bitrate": "Bitrate:", "sample_rate": "Abtastrate:", "channels": "Kanäle:", "default": "Standard", "mic": "Mikrofon", "line-in": "Line-In", "high": "Hoch", "medium": "Mittel", "low": "Niedrig", "stereo": "Stereo", "mono": "Mono", "language": "Sprache:", "language_spanish": "Español", "language_english": "English", "language_korean": "한국어", "language_portuguese": "Português", "language_italian": "Italiano", "language_german": "Deutsch", "language_japanese": "日本語", "save_language": "Einstellungen speichern", "language_saved": "Sprachkonfiguration gespeichert", "restart_needed_message": "Die Sprache wurde geändert. Die Anwendung wird geschlossen, um die Änderungen zu übernehmen. Bitte starten Sie CuerdRec neu.", "about": "Über", "version": "2.0", "website_label": "Website", "app_description": "Anwendung zur Audioaufnahme mit GStreamer", "copyright": "🄯 2026 CuerdOS", "search_placeholder": "Aufnahmen suchen...", "choose_location_title": "Speicherort wählen", "export": "Exportieren", "export_tooltip": "Ausgewählte Aufnahmen exportieren", "language_changed_title": "Sprache geändert", "restart_needed_menu_msg": "Bitte starten Sie die Anwendung neu.", "exported_files": "{} Datei(en) exportiert", "delete_confirm": "{} Aufnahme(n) löschen?", "delete_warning": "Diese Aktion kann nicht rückgängig gemacht werden.",
    },
    
    "ja": {
        "app_title": "CuerdRec", "ready_to_record": "録音準備完了", "recorded": "録音済み", "input_device": "入力デバイス", "file": "ファイル", "quit": "終了", "help": "ヘルプ", "recording": "録音中", "paused": "一時停止中", "stopped": "停止済み", "recording_tab": "録音", "options_tab": "オプション", "record": "録音", "pause": "一時停止", "resume": "再開", "stop": "停止", "play": "再生", "delete": "削除", "recordings": "録音リスト", "filename": "ファイル名", "name": "名前", "size": "サイズ", "duration": "長さ", "select_all": "すべて選択", "delete_selection": "選択を削除", "open_folder": "フォルダーを開く", "presets": "プリセット", "preset_podcast": "ポッドキャスト", "preset_music": "音楽", "preset_voice": "音声", "recording_info": "録音情報", "recording_settings": "⚙ 録音設定", "audio_settings": "オーディオ設定", "quality_settings": "品質設定", "save_settings": "保存設定", "advanced": "高度な設定", "advanced_info": "その他のオプションは近日公開予定です...", "output_folder": "出力フォルダ：", "select": "選択...", "location": "場所", "prefix": "プレフィックス", "add_timestamp": "タイムスタンプを追加", "file_size_label": "ファイルサイズ：", "bit_rate_label": "ビットレート：", "format_label": "フォーマット：", "audio_source": "オーディオソース：", "format": "フォーマット：", "quality": "品質：", "bitrate": "ビットレート：", "sample_rate": "サンプルレート：", "channels": "チャンネル：", "default": "デフォルト", "mic": "マイク", "line-in": "ライン入力", "high": "高", "medium": "中", "low": "低", "stereo": "ステレオ", "mono": "モノ", "language": "言語：", "language_spanish": "Español", "language_english": "English", "language_korean": "한국어", "language_portuguese": "Português", "language_italian": "Italiano", "language_german": "Deutsch", "language_japanese": "日本語", "save_language": "設定を保存", "language_saved": "言語設定が保存されました", "restart_needed_message": "言語が変更されました。変更を適用するためにアプリケーションが閉じます。CuerdRecを再起動してください。", "about": "情報", "version": "2.0", "website_label": "ウェブサイト", "app_description": "GStreamerを使用したオーディオ録音アプリケーション", "copyright": "🄯 2026 CuerdOS", "search_placeholder": "録音を検索...", "choose_location_title": "保存場所を選択", "export": "エクスポート", "export_tooltip": "選択した録音をエクスポート", "language_changed_title": "言語が変更されました", "restart_needed_menu_msg": "アプリケーションを再起動してください。", "exported_files": "{} ファイルをエクスポートしました", "delete_confirm": "録音 {} 件を削除しますか?", "delete_warning": "この操作は元に戻せません。",
    }
}

class Translator:
    """Clase para manejar traducciones en la aplicación"""
    
    def __init__(self, language="es"):
        """
        Inicializa el traductor con el idioma especificado
        
        Args:
            language (str): Código de idioma ('es', 'en', 'ko', 'pt', 'it', 'de', 'ja')
        """
        self.set_language(language)
    
    def set_language(self, language):
        """
        Establece el idioma actual para traducciones
        
        Args:
            language (str): Código de idioma ('es', 'en', 'ko', 'pt', 'it', 'de', 'ja')
        """
        if language not in TRANSLATIONS:
            language = "es"  # Default to Spanish if language not found
        self.language = language
    
    def get_text(self, key):
        """
        Obtiene la traducción para una clave específica
        
        Args:
            key (str): Clave de traducción
            
        Returns:
            str: Texto traducido o la clave original si no se encuentra
        """
        if key in TRANSLATIONS[self.language]:
            return TRANSLATIONS[self.language][key]
        
        # Si la clave no existe en el idioma actual, intentar con español
        if self.language != "es" and key in TRANSLATIONS["es"]:
            return TRANSLATIONS["es"][key]
            
        # Si no se encuentra, devolver la clave
        return key
    
    def get_available_languages(self):
        """
        Obtiene los idiomas disponibles
        
        Returns:
            dict: Diccionario con códigos de idioma y nombres
        """
        return {
            "es": "Español",
            "en": "English",
            "ko": "한국어",
            "pt": "Português",
            "it": "Italiano",
            "de": "Deutsch",
            "ja": "日本語"
        }
