# Rádio Deep — interface Kivy para AnvPy
import asyncio
import math
import os
import re
import shutil
import threading
import unicodedata
from datetime import datetime

try:
    import edge_tts
    EDGE_TTS_AVAILABLE = True
except Exception:
    edge_tts = None
    EDGE_TTS_AVAILABLE = False

from kivy.app import App
from kivy.clock import Clock
from kivy.metrics import dp, sp
from kivy.properties import BooleanProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.filechooser import FileChooserListView
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget
from kivy.core.window import Window
from kivy.graphics import Color, Line, Rectangle, RoundedRectangle
from kivy.core.text import Label as CoreLabel
from kivy.core.audio import SoundLoader

ROTEIRO_DIR = "/storage/emulated/0/Download/RadioDeep"
APP_DATA_DIR = os.path.join(os.path.expanduser("~"), "RadioDeep")
SENHA_CRIADOR = "admin123"

COR_FUNDO = (0.93, 0.89, 0.78, 1)
COR_PAINEL = (0.99, 0.97, 0.90, 1)
COR_AZUL = (0.06, 0.21, 0.40, 1)
COR_TEXTO = (0.10, 0.14, 0.17, 1)
COR_BOTAO = (1.00, 0.99, 0.94, 1)
COR_BOTAO_RADIO = (0.56, 0.80, 0.98, 1)
COR_BOTAO_PRESSIONADO = (0.84, 0.90, 0.98, 1)
COR_ASTRONOMIA = (0.02, 0.18, 0.43, 1)
COR_CLIMA = (1.00, 0.82, 0.24, 1)
COR_ECONOMIA = (0.16, 0.62, 0.29, 1)
COR_TEXTO_CLARO = (1, 1, 1, 1)

BLOCOS = [
    "Abertura 1 (Marina)", "Abertura 2 (Pedro)", "01 Brasil Sudeste", "02 Brasil Sul",
    "03 Brasil Centro-Oeste", "04 Brasil Nordeste", "05 Brasil Norte", "06 América do Norte",
    "07 América Central e Sul", "08 Europa", "09 África", "10 Oriente Médio", "11 Ásia",
    "12 Rússia e Ucrânia", "13 China", "14 Astronomia com Dr. Alberto",
    "15 Júlia — Clima e Viralizou", "16 Esportes com Pedro", "17 Panorama Financeiro com Davi Carneiro",
]

VOZES_EDGE = {
    "Marina": ("pt-BR-FranciscaNeural", "-2Hz", "-2%"),
    "Pedro": ("pt-BR-AntonioNeural", "+3Hz", "+8%"),
    "Dr. Alberto": ("pt-BR-AntonioNeural", "-18Hz", "-12%"),
    "Júlia": ("pt-BR-FranciscaNeural", "+12Hz", "+15%"),
    "Davi Carneiro": ("pt-BR-FabioNeural", "-15Hz", "+3%"),
}

MAPA_BLOCOS_AUDIO = {
    "Abertura 1 (Marina)": [("01_abertura_marina.mp3", "Marina")],
    "Abertura 2 (Pedro)": [("02_abertura_pedro.mp3", "Pedro")],
    "01 Brasil Sudeste": [("03_brasil_sudeste.mp3", "Marina")],
    "02 Brasil Sul": [("04_brasil_sul.mp3", "Marina")],
    "03 Brasil Centro-Oeste": [("05_brasil_centro_oeste.mp3", "Pedro")],
    "04 Brasil Nordeste": [("06_brasil_nordeste.mp3", "Marina")],
    "05 Brasil Norte": [("07_brasil_norte_amazonia.mp3", "Pedro")],
    "06 América do Norte": [("08_america_norte.mp3", "Marina")],
    "07 América Central e Sul": [("09_america_central_sul.mp3", "Pedro")],
    "08 Europa": [("10_europa.mp3", "Marina")],
    "09 África": [("11_africa.mp3", "Pedro")],
    "10 Oriente Médio": [("12_oriente_medio.mp3", "Marina")],
    "11 Ásia": [("20_asia.mp3", "Pedro")],
    "12 Rússia e Ucrânia": [("13_russia_ucrania.mp3", "Marina")],
    "13 China": [("14_china_asia.mp3", "Pedro")],
    "14 Astronomia com Dr. Alberto": [("15_astronomia_dr_alberto.mp3", "Dr. Alberto")],
    "15 Júlia — Clima e Viralizou": [("16_clima_tempo_julia.mp3", "Júlia"), ("17_o_que_viralizou.mp3", "Júlia")],
    "16 Esportes com Pedro": [("18_esportes.mp3", "Pedro"), ("19_chamada_panorama_davi.mp3", "Pedro")],
    "17 Panorama Financeiro com Davi Carneiro": [], # Vazio de propósito, gera na hora
}

FAIXAS_DO_ROTEIRO = [
    ("Abertura 1 (Marina)", "01_abertura_marina.mp3", "Marina", ("Abertura 1", "Abertura Marina")),
    ("Abertura 2 (Pedro)", "02_abertura_pedro.mp3", "Pedro", ("Abertura 2", "Abertura Pedro")),
    ("01 Brasil Sudeste", "03_brasil_sudeste.mp3", "Marina", ("Brasil Sudeste", "Sudeste")),
    ("02 Brasil Sul", "04_brasil_sul.mp3", "Marina", ("Brasil Sul", "Sul")),
    ("03 Brasil Centro-Oeste", "05_brasil_centro_oeste.mp3", "Pedro", ("Brasil Centro-Oeste", "Centro-Oeste")),
    ("04 Brasil Nordeste", "06_brasil_nordeste.mp3", "Marina", ("Brasil Nordeste", "Nordeste")),
    ("05 Brasil Norte", "07_brasil_norte_amazonia.mp3", "Pedro", ("Brasil Norte e Amazônia", "Norte e Amazônia", "Brasil Norte")),
    ("06 América do Norte", "08_america_norte.mp3", "Marina", ("América do Norte",)),
    ("07 América Central e Sul", "09_america_central_sul.mp3", "Pedro", ("América Central e do Sul", "América Central e Sul")),
    ("08 Europa", "10_europa.mp3", "Marina", ("Europa",)),
    ("09 África", "11_africa.mp3", "Pedro", ("África",)),
    ("10 Oriente Médio", "12_oriente_medio.mp3", "Marina", ("Oriente Médio",)),
    ("11 Ásia", "20_asia.mp3", "Pedro", ("Ásia",)),
    ("12 Rússia e Ucrânia", "13_russia_ucrania.mp3", "Marina", ("Rússia e Ucrânia", "Rússia Ucrânia")),
    ("13 China", "14_china_asia.mp3", "Pedro", ("China",)),
    ("14 Astronomia com Dr. Alberto", "15_astronomia_dr_alberto.mp3", "Dr. Alberto", ("Astronomia com Dr. Alberto", "Astronomia")),
    ("15 Clima e Tempo — Júlia", "16_clima_tempo_julia.mp3", "Júlia", ("Clima e Tempo", "Clima Tempo", "Clima")),
    ("15 O que Viralizou — Júlia", "17_o_que_viralizou.mp3", "Júlia", ("O que Viralizou", "Viralizou")),
    ("16 Esportes com Pedro", "18_esportes.mp3", "Pedro", ("Esportes com Pedro", "Esportes")),
    ("Chamada Panorama Financeiro", "19_chamada_panorama_davi.mp3", "Pedro", ("Chamada para o Panorama Financeiro", "Chamada Panorama", "Chamada do Davi")),
    ("17 Panorama Financeiro com Davi Carneiro", "Davi.mp3", "Davi Carneiro", ("Panorama Financeiro", "Panorama Financeiro com Davi", "Davi Carneiro")),
]

AUDIO_DIRS = [
    APP_DATA_DIR, ROTEIRO_DIR, os.path.join(os.getcwd(), "versao_roteiro_mp3"),
    "/storage/emulated/0/Download/RadioDeep", "/storage/emulated/0/Download/RadioDeep/versao_roteiro_mp3",
    "/sdcard/Download/RadioDeep",
]

CODIGOS_BLOCOS = {
    "ABERTURA_MARINA": "Abertura 1 (Marina)", "ABERTURA_PEDRO": "Abertura 2 (Pedro)",
    "BRASIL_SUDESTE": "01 Brasil Sudeste", "BRASIL_SUL": "02 Brasil Sul",
    "BRASIL_CENTRO_OESTE": "03 Brasil Centro-Oeste", "BRASIL_NORDESTE": "04 Brasil Nordeste",
    "BRASIL_NORTE": "05 Brasil Norte", "AMERICA_NORTE": "06 América do Norte",
    "AMERICA_CENTRAL_SUL": "07 América Central e Sul", "EUROPA": "08 Europa",
    "AFRICA": "09 África", "ORIENTE_MEDIO": "10 Oriente Médio", "ASIA": "11 Ásia",
    "RUSSIA_UCRANIA": "12 Rússia e Ucrânia", "CHINA": "13 China",
    "ASTRONOMIA_ALBERTO": "14 Astronomia com Dr. Alberto", "CLIMA_JULIA": "15 Clima e Tempo — Júlia",
    "VIRALIZOU_JULIA": "15 O que Viralizou — Júlia", "ESPORTES_PEDRO": "16 Esportes com Pedro",
    "CHAMADA_PANORAMA": "Chamada Panorama Financeiro", "PANORAMA_DAVI": "17 Panorama Financeiro com Davi Carneiro",
    "PANORAMA_FINANCEIRO_DAVI": "17 Panorama Financeiro com Davi Carneiro",
}

def normalizar_cabecalho(linha):
    texto = re.sub(r"^\s*#+\s*", "", linha.strip()).strip(" *_`[]")
    texto = re.sub(r"^\s*(?:marina|pedro|dr\.?\s*alberto|j[uú]lia)\s*:\s*", "", texto, flags=re.IGNORECASE)
    texto = re.sub(r"^\s*\d+\s*[.)\-:]*\s*", "", texto)
    texto = re.sub(r"\s*[-—:]?\s*[\(\[]?\s*(?:marina|pedro|dr\.?\s*alberto|j[uú]lia)\s*[\)\]]?\s*$", "", texto, flags=re.IGNORECASE)
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(char for char in texto if not unicodedata.combining(char))
    return " ".join("".join(char.lower() if char.isalnum() else " " for char in texto).split())

def identificar_faixa_por_titulo(linha):
    tag = re.fullmatch(r"\s*\[\[?\s*BLOCO\s*:\s*([A-Z0-9_]+)\s*\]\]?\s*", linha, flags=re.IGNORECASE)
    if tag: return CODIGOS_BLOCOS.get(tag.group(1).upper())
    titulo = normalizar_cabecalho(linha)
    if not titulo: return None
    for nome, _arquivo, _locutor, aliases in FAIXAS_DO_ROTEIRO:
        if titulo in {normalizar_cabecalho(item) for item in (nome,) + aliases}: return nome
    return None

def separar_roteiro_em_faixas(roteiro):
    partes, atual = {}, None
    for linha in roteiro.splitlines():
        marcador = re.fullmatch(r"\s*\[\[?\s*BLOCO\s*:\s*([A-Z0-9_]+)\s*\]\]?\s*", linha, flags=re.IGNORECASE)
        if marcador:
            atual = CODIGOS_BLOCOS.get(marcador.group(1).upper())
            if atual: partes.setdefault(atual, [])
            continue
        titulo = identificar_faixa_por_titulo(linha)
        if titulo:
            atual = titulo
            partes.setdefault(titulo, [])
        elif atual is not None: partes[atual].append(linha)
    return {titulo: "\n".join(linhas).strip() for titulo, linhas in partes.items() if "\n".join(linhas).strip()}

class VisualizadorLuzes(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.quantidade, self.niveis, self.tocando, self.som_atual, self.tempo_reproducao = 42, [0.02] * 42, False, None, 0.0
        self.bind(pos=self.desenhar, size=self.desenhar)
        Clock.schedule_interval(self.atualizar, 0.12)
    def iniciar(self, som):
        self.som_atual = som
        self.tocando = som is not None and getattr(som, "state", "") == "play"
        self.tempo_reproducao = 0.0
    def parar(self):
        self.tocando, self.som_atual, self.niveis = False, None, [0.02] * self.quantidade
        self.desenhar()
    def atualizar(self, dt):
        som = self.som_atual
        self.tocando = som is not None and getattr(som, "state", "") == "play"
        if self.tocando:
            self.tempo_reproducao += dt
            try:
                posicao = float(som.get_pos())
                if posicao > 0: self.tempo_reproducao = posicao
            except: pass
            self.niveis = [0.08 + 0.88 * (0.5 + 0.5 * math.sin(self.tempo_reproducao * 8.0 - i * 0.34 + 0.24 * math.sin((self.tempo_reproducao * 8.0 - i * 0.34) * 0.43))) * (0.50 + 0.50 * (0.5 + 0.5 * math.sin(self.tempo_reproducao * 1.35 - i * 0.055))) for i in range(self.quantidade)]
        else: self.niveis = [0.02] * self.quantidade
        self.desenhar()
    def desenhar(self, *_args):
        self.canvas.clear()
        if self.width <= 0 or self.height <= 0: return
        with self.canvas:
            Color(0.025, 0.075, 0.18, 1); Rectangle(pos=self.pos, size=self.size)
            Color(0.16, 0.48, 0.82, 0.65); Line(points=[self.x + dp(8), self.center_y, self.right - dp(8), self.center_y], width=dp(0.7))
            gap = dp(2); bar_width = max(dp(2), (self.width - dp(24)) / self.quantidade - gap)
            for index, level in enumerate(self.niveis):
                bar_height = max(dp(2), self.height * level * 0.88)
                x = self.x + dp(12) + index * (bar_width + gap); y = self.y + (self.height - bar_height) / 2
                if self.tocando:
                    Color(0.10, 0.52, 1.00, 0.32); Line(rectangle=(x - dp(1), y - dp(1), bar_width + dp(2), bar_height + dp(2)), width=dp(1.2))
                Color(0.035, 0.22, 0.58, 1); Rectangle(pos=(x, y), size=(bar_width, bar_height))
                Color(0.18, 0.66, 1.00, 1); Line(rectangle=(x, y, bar_width, bar_height), width=dp(0.8))

class CardButton(Button):
    def __init__(self, fill_color=None, text_color=None, pressed_color=None, fit_text=False, **kwargs):
        super().__init__(**kwargs)
        self.fill_color = fill_color or COR_BOTAO_RADIO
        self.text_color = text_color or COR_AZUL
        self.pressed_color = pressed_color or COR_BOTAO_PRESSIONADO
        self.background_normal, self.background_down, self.background_color = "", "", (0, 0, 0, 0)
        self.color, self.halign, self.valign, self.padding, self.fit_text = self.text_color, "left", "middle", (dp(10), 0), fit_text
        with self.canvas.before:
            self._border_color = Color(*COR_AZUL); self._border_shape = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(12)])
            self._color = Color(*self.fill_color); self._shape = RoundedRectangle(pos=(self.x + dp(1), self.y + dp(1)), size=(max(0, self.width - dp(2)), max(0, self.height - dp(2))), radius=[dp(11)])
        self.bind(pos=self._sync_shape, size=self._sync_shape, state=self._sync_color)
        if self.fit_text:
            self.bind(size=self._fit_text_to_box, text=self._fit_text_to_box)
            Clock.schedule_once(self._fit_text_to_box, 0)
    def _sync_shape(self, *_args):
        self._border_shape.pos, self._border_shape.size = self.pos, self.size
        self._shape.pos, self._shape.size = (self.x + dp(1), self.y + dp(1)), (max(0, self.width - dp(2)), max(0, self.height - dp(2)))
    def _sync_color(self, *_args): self._color.rgba = (self.pressed_color if self.state == "down" else self.fill_color)
    def _fit_text_to_box(self, *_args):
        if not self.fit_text or self.width <= 0 or self.height <= 0: return
        aw, ah = max(1, self.width - 2 * self.padding[0] - dp(4)), max(1, self.height - 2 * self.padding[1] - dp(3))
        for size in range(28, 7, -1):
            probe = CoreLabel(text=self.text, font_name=self.font_name, font_size=sp(size), bold=self.bold); probe.refresh()
            tw, th = probe.texture.size
            if tw <= aw and th <= ah: self.font_size = f"{size}sp"; return
        self.font_size = "8sp"

def estilo_botao_bloco(titulo):
    assunto = titulo.casefold()
    if "astronomia" in assunto: return COR_ASTRONOMIA, COR_TEXTO_CLARO
    if "clima" in assunto or "viralizou" in assunto: return COR_CLIMA, COR_AZUL
    if "panorama financeiro" in assunto or "economia" in assunto: return COR_ECONOMIA, COR_TEXTO_CLARO
    return COR_BOTAO_RADIO, COR_AZUL

class RadioDeepApp(App):
    notifications_enabled = BooleanProperty(True)
    def build(self):
        self.title, Window.clearcolor = "Rádio Deep", COR_FUNDO
        self.current_sound = self.current_sound_path = self.queue_label = self.notification_event = None
        self.audio_queue, self.queue_generation, self.audio_generation_active = [], 0, False
        root = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(9))
        header = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(82), spacing=dp(2), padding=(dp(8), dp(5)))
        with header.canvas.before:
            Color(0.025, 0.10, 0.23, 1); self.header_shape = RoundedRectangle(pos=header.pos, size=header.size, radius=[dp(10)])
            Color(*COR_AZUL); self.header_border = Line(rectangle=(header.x, header.y, header.width, header.height), width=dp(1.2))
        header.bind(pos=self._update_header, size=self._update_header)
        header.add_widget(Label(text="RÁDIO DEEP", bold=True, font_size="21sp", color=(1, 1, 1, 1), size_hint_y=None, height=dp(42)))
        header.add_widget(Label(text="Notícias Pelo Mundo", font_size="15sp", color=(0.86, 0.93, 0.97, 1)))
        root.add_widget(header)
        bell_row = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(7))
        self.bell_button = CardButton(text="🔔", size_hint_x=None, width=dp(46), font_size="18sp", halign="center", padding=(0, 0))
        self.bell_status_bar = BoxLayout(orientation="horizontal", spacing=dp(5), padding=(dp(9), dp(2)))
        with self.bell_status_bar.canvas.before:
            self.bell_status_color = Color(0.12, 0.62, 0.28, 1)
            self.bell_status_shape = RoundedRectangle(pos=self.bell_status_bar.pos, size=self.bell_status_bar.size, radius=[dp(10)])
            Color(*COR_AZUL); self.bell_status_border = Line(rectangle=(self.bell_status_bar.x, self.bell_status_bar.y, self.bell_status_bar.width, self.bell_status_bar.height), width=dp(1.0))
        self.bell_status_bar.bind(pos=lambda w, *_: self._update_status_box(w), size=lambda w, *_: self._update_status_box(w))
        self.bell_text = Label(halign="left", color=(1, 1, 1, 1), font_size="10sp", bold=True, shorten=True, shorten_from="right")
        self.bell_status_bar.add_widget(self.bell_text)
        bell_row.add_widget(self.bell_button); bell_row.add_widget(self.bell_status_bar)
        self.bell_button.bind(on_release=self.toggle_notifications)
        root.add_widget(bell_row)
        datetime_box = BoxLayout(size_hint_x=None, width=dp(160), size_hint_y=None, height=dp(38), padding=(dp(7), 0))
        with datetime_box.canvas.before:
            Color(*COR_PAINEL); self.datetime_shape = RoundedRectangle(pos=datetime_box.pos, size=datetime_box.size, radius=[dp(9)])
            Color(*COR_AZUL); self.datetime_border = Line(rectangle=(datetime_box.x, datetime_box.y, datetime_box.width, datetime_box.height), width=dp(1.0))
        datetime_box.bind(pos=self._update_datetime_box, size=self._update_datetime_box)
        self.datetime_label = Label(text="", halign="center", color=COR_AZUL, font_size="18sp", bold=True, shorten=True)
        datetime_box.add_widget(self.datetime_label)
        bell_row.add_widget(datetime_box)
        self.refresh_bell(); self.update_datetime(); Clock.schedule_interval(self.update_datetime, 30)
        panel = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(8))
        with panel.canvas.before:
            Color(*COR_PAINEL); self.panel_shape = RoundedRectangle(pos=panel.pos, size=panel.size, radius=[dp(14)])
        panel.bind(pos=self._update_panel, size=self._update_panel)
        root.add_widget(panel)
        self.visualizer = VisualizadorLuzes(size_hint_y=None, height=dp(112)); panel.add_widget(self.visualizer)
        self.label_player = Label(text="Escolha um bloco para ouvir", color=COR_AZUL, size_hint_y=None, height=dp(23), font_size="11sp"); panel.add_widget(self.label_player)
        stop_button = Button(text="⏹  PARAR ÁUDIO", size_hint_y=None, height=dp(42), background_normal="", background_color=(0.72, 0.20, 0.20, 1), color=(1, 1, 1, 1), bold=True, font_size="13sp")
        stop_button.bind(on_release=self.parar_audio); panel.add_widget(stop_button)
        scroll = ScrollView(do_scroll_x=False, bar_width=dp(5), scroll_type=["bars", "content"])
        self.list_box = BoxLayout(orientation="vertical", spacing=dp(5), padding=(dp(3), dp(4)), size_hint_y=None)
        self.list_box.bind(minimum_height=self.list_box.setter("height"))
        for block in BLOCOS:
            fundo, cor_texto = estilo_botao_bloco(block)
            item = CardButton(text=block, size_hint_y=None, height=dp(30), font_size="15sp", bold=True, fit_text=True, fill_color=fundo, text_color=cor_texto)
            item.bind(on_release=lambda _button, title=block: self.open_block(title))
            self.list_box.add_widget(item)
        scroll.add_widget(self.list_box); panel.add_widget(scroll)
        footer = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(8))
        creator_button = Button(text="🔒 Área do Criador", bold=True, background_normal="", background_color=COR_AZUL, color=COR_PAINEL)
        creator_button.bind(on_release=self.ask_creator_password); footer.add_widget(creator_button); root.add_widget(footer)
        self.schedule_foreground_check()
        return root
    def _update_panel(self, widget, *_args): self.panel_shape.pos, self.panel_shape.size = widget.pos, widget.size
    def _update_header(self, widget, *_args):
        self.header_shape.pos, self.header_shape.size = widget.pos, widget.size
        self.header_border.rectangle = (widget.x, widget.y, widget.width, widget.height)
    def _update_status_box(self, widget):
        self.bell_status_shape.pos, self.bell_status_shape.size = widget.pos, widget.size
        self.bell_status_border.rectangle = (widget.x, widget.y, widget.width, widget.height)
    def _update_datetime_box(self, widget, *_args):
        self.datetime_shape.pos, self.datetime_shape.size = widget.pos, widget.size
        self.datetime_border.rectangle = (widget.x, widget.y, widget.width, widget.height)
    def refresh_bell(self):
        if self.notifications_enabled:
            self.bell_button.text = "🔔"; self.bell_button.fill_color = (0.12, 0.62, 0.28, 1); self.bell_button.pressed_color = (0.18, 0.72, 0.35, 1)
            self.bell_text.text = "🔔  ATUALIZAÇÕES ATIVAS"; self.bell_status_color.rgba = (0.12, 0.6
