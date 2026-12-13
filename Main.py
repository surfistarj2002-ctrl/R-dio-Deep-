# Rádio Deep — interface Kivy para AnvPy
# Versão revisada: sem emojis (que viravam quadradinhos) e reprodução contínua
# (desce bloco a bloco até o fim do programa).
# Mudanças desta versão: "Tocar tudo" ao lado do "Parar áudio", palitos do visualizador
# no chão e dia da semana colorido no topo.
# Mudanças mais recentes: Panorama do Davi com despedidas de Marina e Pedro, tela de
# configurar vozes (tom, velocidade e testar), horários 08:00/13:00/18:00 com liga/desliga
# e remoção do botão "Amostra de voz".
# Versão final: o botão "Abertura" saiu da lista; a abertura (Marina e Pedro) agora toca
# no começo do botão "01 Brasil Sudeste". Tags DESPEDIDA_MARINA/PEDRO reconhecidas.
import asyncio
import json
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
from kivy.animation import Animation
from kivy.metrics import dp, sp
from kivy.properties import BooleanProperty
from kivy.resources import resource_find
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.filechooser import FileChooserListView
from kivy.uix.label import Label
from kivy.uix.modalview import ModalView
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.slider import Slider
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget
from kivy.core.window import Window
from kivy.graphics import Color, Ellipse, InstructionGroup, Line, Rectangle, RoundedRectangle
from kivy.core.text import Label as CoreLabel
from kivy.core.audio import SoundLoader

# Fonte que vem junto com o Kivy e tem símbolos como ▶ ■ ♪ ✕ (a Roboto não tem)
FONTE_SIMBOLOS = resource_find("data/fonts/DejaVuSans.ttf") or "Roboto"

ROTEIRO_DIR = "/storage/emulated/0/Download/RadioDeep"
APP_DATA_DIR = os.path.join(os.path.expanduser("~"), "RadioDeep")
SENHA_CRIADOR = "admin123"   # senha inicial; depois pode ser trocada no app (Área do Criador > Mudar senha)
CONFIG_ARQUIVO = "config_radio.json"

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
COR_DESTAQUE = (0.95, 0.45, 0.10, 1)   # bloco que está tocando agora
COR_TEXTO_CLARO = (1, 1, 1, 1)
COR_HEADER = (0.025, 0.10, 0.23, 1)
COR_LIGADO = (0.12, 0.62, 0.28, 1)       # verde: horário ligado
COR_DESLIGADO = (0.72, 0.20, 0.20, 1)    # vermelho: horário desligado
SLOGAN = "Seu giro de notícias pelo mundo"

# Dia da semana (segunda = 0): nome e cor de fundo. A letra é sempre branca.
DIAS_SEMANA = [
    ("SEGUNDA-FEIRA", (0.05, 0.16, 0.45, 1)),   # azul escuro
    ("TERÇA-FEIRA", (0.12, 0.38, 0.78, 1)),     # azul médio
    ("QUARTA-FEIRA", (0.08, 0.38, 0.18, 1)),    # verde escuro
    ("QUINTA-FEIRA", (0.15, 0.55, 0.25, 1)),    # verde médio
    ("SEXTA-FEIRA", (0.70, 0.52, 0.05, 1)),     # dourado escuro
    ("SÁBADO", (0.80, 0.38, 0.05, 1)),          # laranja queimado
    ("DOMINGO", (0.50, 0.08, 0.15, 1)),         # vinho
]

# Cores dos palitos do visualizador (alternam)
COR_PALITO_VERDE = (0.22, 1.00, 0.25)       # verde neon
COR_PALITO_LARANJA = (1.00, 0.50, 0.00)     # laranja fosforescente

PANORAMA = "17 Panorama Financeiro com Davi Carneiro"

# A abertura não tem botão próprio: ela toca no começo do "01 Brasil Sudeste".
BLOCOS = [
    "01 Brasil Sudeste", "02 Brasil Sul",
    "03 Brasil Centro-Oeste", "04 Brasil Nordeste", "05 Brasil Norte", "06 América do Norte",
    "07 América Central e Sul", "08 Europa", "09 África", "10 Oriente Médio", "11 Ásia",
    "12 Rússia e Ucrânia", "13 China", "14 Astronomia com Dr. Alberto",
    "15 Júlia — Clima e Viralizou", "16 Esportes com Pedro", PANORAMA,
]

VOZES_EDGE = {
    "Marina": ("pt-BR-FranciscaNeural", "-2Hz", "-2%"),
    "Pedro": ("pt-BR-AntonioNeural", "+3Hz", "+8%"),
    "Dr. Alberto": ("pt-BR-AntonioNeural", "-18Hz", "-12%"),
    "Júlia": ("pt-BR-FranciscaNeural", "+12Hz", "+15%"),
    "Davi Carneiro": ("pt-BR-FabioNeural", "-15Hz", "+3%"),
}
VOZES_PADRAO = dict(VOZES_EDGE)   # cópia dos valores originais (a tela de vozes parte daqui)

HORARIOS = ["08:00", "13:00", "18:00"]
HORARIOS_PADRAO = {"08:00": True, "13:00": False, "18:00": False}


def formatar_ajuste(valor, sufixo):
    """3 -> '+3Hz', -12 -> '-12%' (formato que o Edge TTS aceita)."""
    return f"{int(valor):+d}{sufixo}"


def ler_ajuste(texto):
    """'+3Hz' -> 3, '-12%' -> -12."""
    try:
        return int(re.sub(r"[^0-9+\-]", "", texto))
    except ValueError:
        return 0


# Cada botão pode ter várias faixas: elas tocam em sequência, com vozes diferentes.
MAPA_BLOCOS_AUDIO = {
    # Abertura (Marina e Pedro) e depois o bloco do Sudeste
    "01 Brasil Sudeste": [("01_abertura_marina.mp3", "Marina"), ("02_abertura_pedro.mp3", "Pedro"), ("03_brasil_sudeste.mp3", "Marina")],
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
    # Davi, depois a despedida da Marina e depois a do Pedro
    PANORAMA: [("Davi.mp3", "Davi Carneiro"), ("21_encerramento_marina.mp3", "Marina"), ("22_encerramento_pedro.mp3", "Pedro")],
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
    (PANORAMA, "Davi.mp3", "Davi Carneiro", ("Panorama Financeiro", "Panorama Financeiro com Davi", "Davi Carneiro")),
    ("Encerramento 1 (Marina)", "21_encerramento_marina.mp3", "Marina", ("Encerramento 1",)),
    ("Encerramento 2 (Pedro)", "22_encerramento_pedro.mp3", "Pedro", ("Encerramento 2",)),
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
    "CHAMADA_PANORAMA": "Chamada Panorama Financeiro", "PANORAMA_DAVI": PANORAMA,
    "PANORAMA_FINANCEIRO_DAVI": PANORAMA,
    "ENCERRAMENTO_MARINA": "Encerramento 1 (Marina)", "ENCERRAMENTO_PEDRO": "Encerramento 2 (Pedro)",
    "DESPEDIDA_MARINA": "Encerramento 1 (Marina)", "DESPEDIDA_PEDRO": "Encerramento 2 (Pedro)",
}

LOCUTORES_RE = r"(?:marina|pedro|dr\.?\s*alberto|j[uú]lia|davi(?:\s*carneiro)?)"


def normalizar_cabecalho(linha):
    texto = re.sub(r"^\s*#+\s*", "", linha.strip()).strip(" *_`[]")
    texto = re.sub(r"^\s*" + LOCUTORES_RE + r"\s*:\s*", "", texto, flags=re.IGNORECASE)
    texto = re.sub(r"^\s*\d+\s*[.)\-:]*\s*", "", texto)
    texto = re.sub(r"\s*[-—:]?\s*[\(\[]?\s*" + LOCUTORES_RE + r"\s*[\)\]]?\s*$", "", texto, flags=re.IGNORECASE)
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(char for char in texto if not unicodedata.combining(char))
    return " ".join("".join(char.lower() if char.isalnum() else " " for char in texto).split())


def identificar_faixa_por_titulo(linha):
    tag = re.fullmatch(r"\s*\[\[?\s*BLOCO\s*:\s*([A-Z0-9_]+)\s*\]\]?\s*", linha, flags=re.IGNORECASE)
    if tag:
        return CODIGOS_BLOCOS.get(tag.group(1).upper())
    titulo = normalizar_cabecalho(linha)
    if not titulo:
        return None
    for nome, _arquivo, _locutor, aliases in FAIXAS_DO_ROTEIRO:
        if titulo in {normalizar_cabecalho(item) for item in (nome,) + aliases}:
            return nome
    return None


def separar_roteiro_em_faixas(roteiro):
    partes, atual = {}, None
    for linha in roteiro.splitlines():
        marcador = re.fullmatch(r"\s*\[\[?\s*BLOCO\s*:\s*([A-Z0-9_]+)\s*\]\]?\s*", linha, flags=re.IGNORECASE)
        if marcador:
            atual = CODIGOS_BLOCOS.get(marcador.group(1).upper())
            if atual:
                partes.setdefault(atual, [])
            continue
        titulo = identificar_faixa_por_titulo(linha)
        if titulo:
            atual = titulo
            partes.setdefault(titulo, [])
        elif atual is not None:
            partes[atual].append(linha)
    return {titulo: "\n".join(linhas).strip() for titulo, linhas in partes.items() if "\n".join(linhas).strip()}


class VisualizadorLuzes(Widget):
    """Palitos travados no chão: cada um sobe e desce sozinho, sem onda lateral."""

    COR_PALITO_AZUL = (0.05, 0.60, 1.0)   # azul neon (troque aqui se quiser outro tom)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.quantidade, self.niveis, self.tocando, self.som_atual, self.tempo_reproducao = 42, [0.02] * 42, False, None, 0.0
        # cada palito tem a sua própria velocidade e o seu próprio ritmo (nada anda de um lado para o outro)
        self.fases = [((math.sin(i * 12.9898) * 43758.5453) % 1.0) * 6.2832 for i in range(self.quantidade)]
        self.freqs = [5.0 + 6.0 * ((math.sin(i * 78.233) * 12345.6789) % 1.0) for i in range(self.quantidade)]
        self.bind(pos=self.desenhar, size=self.desenhar)
        Clock.schedule_interval(self.atualizar, 0.06)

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
        queda = 0.07   # velocidade com que o palito desce
        if self.tocando:
            self.tempo_reproducao += dt
            try:
                posicao = float(som.get_pos())
                if posicao > 0:
                    self.tempo_reproducao = posicao
            except Exception:
                pass
            t = self.tempo_reproducao
            pulso = 0.60 + 0.40 * math.sin(t * 1.3)   # respira junto, sem andar para o lado
            alvos = [0.08 + 0.88 * (0.5 + 0.5 * math.sin(t * self.freqs[i] + self.fases[i])) * pulso for i in range(self.quantidade)]
        else:
            alvos = [0.02] * self.quantidade
        # sobe na hora, desce suave
        self.niveis = [max(alvo, atual - queda) for alvo, atual in zip(alvos, self.niveis)]
        self.desenhar()

    def desenhar(self, *_args):
        self.canvas.clear()
        if self.width <= 0 or self.height <= 0:
            return
        with self.canvas:
            Color(0.025, 0.075, 0.18, 1); Rectangle(pos=self.pos, size=self.size)
            chao = self.y + dp(5)
            gap = dp(2); bar_width = max(dp(2), (self.width - dp(24)) / self.quantidade - gap)
            for index, level in enumerate(self.niveis):
                bar_height = max(dp(2), (self.height - dp(10)) * level)
                x = self.x + dp(12) + index * (bar_width + gap)
                r, g, b = self.COR_PALITO_AZUL if index % 2 == 0 else COR_PALITO_LARANJA
                if self.tocando:
                    Color(r, g, b, 0.22); Rectangle(pos=(x - dp(1.5), chao - dp(1.5)), size=(bar_width + dp(3), bar_height + dp(3)))
                Color(r, g, b, 1); Rectangle(pos=(x, chao), size=(bar_width, bar_height))
                Color(1, 1, 1, 0.55); Rectangle(pos=(x + bar_width * 0.3, chao + max(0, bar_height - dp(2))), size=(bar_width * 0.4, dp(2)))


class CardButton(Button):
    def __init__(self, fill_color=None, text_color=None, pressed_color=None, fit_text=False, **kwargs):
        super().__init__(**kwargs)
        self.fill_color = fill_color or COR_BOTAO_RADIO
        self.text_color = text_color or COR_AZUL
        self.pressed_color = pressed_color or COR_BOTAO_PRESSIONADO
        self.cor_original = (self.fill_color, self.text_color)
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

    def _sync_color(self, *_args):
        self._color.rgba = (self.pressed_color if self.state == "down" else self.fill_color)

    def definir_cores(self, fundo, texto):
        self.fill_color, self.text_color, self.color = fundo, texto, texto
        self._sync_color()

    def _fit_text_to_box(self, *_args):
        if not self.fit_text or self.width <= 0 or self.height <= 0:
            return
        aw, ah = max(1, self.width - 2 * self.padding[0] - dp(4)), max(1, self.height - 2 * self.padding[1] - dp(3))
        for size in range(28, 7, -1):
            probe = CoreLabel(text=self.text, font_name=self.font_name, font_size=sp(size), bold=self.bold); probe.refresh()
            tw, th = probe.texture.size
            if tw <= aw and th <= ah:
                self.font_size = f"{size}sp"; return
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
        self.config_radio = self.carregar_config(); self.aplicar_config_vozes()
        self.teste_sound, self.teste_ativo = None, False
        self.current_sound = self.current_sound_path = self.queue_label = self.notification_event = None
        self.audio_queue, self.queue_generation, self.audio_generation_active = [], 0, False
        self.bloco_atual, self.block_buttons, self.blocos_pulados, self.tocou_algo = None, [], [], False
        root = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(9))

        # Cabeçalho: filete azul, moldura creme grossa e retângulo creme fino em volta do nome
        header = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(112), spacing=0, padding=(dp(22), dp(25)))
        with header.canvas.before:
            Color(*COR_HEADER); fundo = RoundedRectangle(radius=[dp(10)])
            Color(*COR_FUNDO); grossa = RoundedRectangle(radius=[dp(7)])
            Color(*COR_HEADER); grossa_dentro = RoundedRectangle(radius=[dp(5)])
            Color(*COR_FUNDO); fina = RoundedRectangle(radius=[dp(4)])
            Color(*COR_HEADER); fina_dentro = RoundedRectangle(radius=[dp(3)])
        # (forma, recuo da borda em dp): filete azul de 4, moldura grossa de 5, folga de 5, linha fina de 1,5
        self.header_camadas = [(fundo, 0), (grossa, 4), (grossa_dentro, 9), (fina, 14), (fina_dentro, 15.5)]
        header.bind(pos=self._update_header, size=self._update_header)
        header.add_widget(Label(text="RÁDIO DEEP", bold=True, font_size="32sp", color=(1, 1, 1, 1), size_hint_y=None, height=dp(40)))
        header.add_widget(Label(text="Notícias Pelo Mundo", font_size="15sp", color=(0.86, 0.93, 0.97, 1), size_hint_y=None, height=dp(22)))
        root.add_widget(header)

        # Linha do topo: sino | dia da semana colorido | data e hora
        bell_row = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(7))
        self.bell_button = CardButton(text="", size_hint_x=None, width=dp(46), halign="center", padding=(0, 0))
        self.bell_button.bind(pos=self.desenhar_sino, size=self.desenhar_sino)
        self.bell_button.bind(on_release=self.toggle_notifications)
        bell_row.add_widget(self.bell_button)

        dia_box = BoxLayout(size_hint_y=None, height=dp(38), padding=(dp(4), 0))
        with dia_box.canvas.before:
            self.dia_cor = Color(*DIAS_SEMANA[0][1]); self.dia_shape = RoundedRectangle(pos=dia_box.pos, size=dia_box.size, radius=[dp(9)])
        dia_box.bind(pos=self._update_dia_box, size=self._update_dia_box)
        self.dia_label = Label(text="", bold=True, font_size="17sp", color=(1, 1, 1, 1), halign="center", valign="middle")
        self.dia_label.bind(size=self._ajustar_dia, text=self._ajustar_dia)
        dia_box.add_widget(self.dia_label)
        bell_row.add_widget(dia_box)

        datetime_box = BoxLayout(size_hint_x=None, width=dp(160), size_hint_y=None, height=dp(38), padding=(dp(7), 0))
        with datetime_box.canvas.before:
            Color(*COR_PAINEL); self.datetime_shape = RoundedRectangle(pos=datetime_box.pos, size=datetime_box.size, radius=[dp(9)])
            Color(*COR_AZUL); self.datetime_border = Line(rectangle=(datetime_box.x, datetime_box.y, datetime_box.width, datetime_box.height), width=dp(1.0))
        datetime_box.bind(pos=self._update_datetime_box, size=self._update_datetime_box)
        self.datetime_label = Label(text="", halign="center", color=COR_AZUL, font_size="18sp", bold=True, shorten=True)
        datetime_box.add_widget(self.datetime_label)
        bell_row.add_widget(datetime_box)
        root.add_widget(bell_row)
        self.refresh_bell(); self.update_datetime(); Clock.schedule_interval(self.update_datetime, 30)

        panel = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(8))
        with panel.canvas.before:
            Color(*COR_PAINEL); self.panel_shape = RoundedRectangle(pos=panel.pos, size=panel.size, radius=[dp(14)])
        panel.bind(pos=self._update_panel, size=self._update_panel)
        root.add_widget(panel)
        self.visualizer = VisualizadorLuzes(size_hint_y=None, height=dp(112)); panel.add_widget(self.visualizer)
        self.label_player = Label(text="Toque em Brasil Sudeste para ouvir o programa inteiro", color=COR_AZUL, font_name=FONTE_SIMBOLOS, size_hint_y=None, height=dp(23), font_size="11sp", shorten=True)
        panel.add_widget(self.label_player)

        # "Tocar tudo" (azul) e "Parar áudio" (vermelho) dividindo a mesma faixa
        botoes_audio = BoxLayout(size_hint_y=None, height=dp(42), spacing=dp(8))
        self.tocar_tudo_button = Button(text="▶  TOCAR TUDO", font_name=FONTE_SIMBOLOS, background_normal="", background_color=COR_AZUL, color=(1, 1, 1, 1), bold=True, font_size="13sp")
        self.tocar_tudo_button.bind(on_release=self.tocar_tudo)
        stop_button = Button(text="■  PARAR", font_name=FONTE_SIMBOLOS, background_normal="", background_color=(0.72, 0.20, 0.20, 1), color=(1, 1, 1, 1), bold=True, font_size="13sp")
        stop_button.bind(on_release=self.parar_audio)
        botoes_audio.add_widget(self.tocar_tudo_button); botoes_audio.add_widget(stop_button)
        panel.add_widget(botoes_audio)

        self.block_scroll = ScrollView(do_scroll_x=False, bar_width=dp(5), scroll_type=["bars", "content"])
        self.list_box = BoxLayout(orientation="vertical", spacing=dp(5), padding=(dp(3), dp(4)), size_hint_y=None)
        self.list_box.bind(minimum_height=self.list_box.setter("height"))
        for block in BLOCOS:
            fundo, cor_texto = estilo_botao_bloco(block)
            item = CardButton(text=block, size_hint_y=None, height=dp(30), font_size="15sp", bold=True, fit_text=True, fill_color=fundo, text_color=cor_texto)
            item.bind(on_release=lambda _button, title=block: self.open_block(title))
            self.list_box.add_widget(item); self.block_buttons.append(item)
        self.block_scroll.add_widget(self.list_box); panel.add_widget(self.block_scroll)

        footer = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(8))
        creator_button = Button(text="Área do Criador", bold=True, background_normal="", background_color=COR_AZUL, color=COR_PAINEL)
        creator_button.bind(on_release=self.ask_creator_password); footer.add_widget(creator_button)
        exit_button = Button(text="Sair", bold=True, size_hint_x=None, width=dp(100), background_normal="", background_color=(0.72, 0.20, 0.20, 1), color=(1, 1, 1, 1))
        exit_button.bind(on_release=self.confirmar_saida); footer.add_widget(exit_button); root.add_widget(footer)
        Window.bind(on_keyboard=self._tecla_voltar)
        self.schedule_foreground_check()
        return root

    def _update_panel(self, widget, *_args): self.panel_shape.pos, self.panel_shape.size = widget.pos, widget.size

    def _update_header(self, widget, *_args):
        for forma, recuo in self.header_camadas:
            r = dp(recuo)
            forma.pos = (widget.x + r, widget.y + r)
            forma.size = (max(0, widget.width - 2 * r), max(0, widget.height - 2 * r))

    def _update_datetime_box(self, widget, *_args):
        self.datetime_shape.pos, self.datetime_shape.size = widget.pos, widget.size
        self.datetime_border.rectangle = (widget.x, widget.y, widget.width, widget.height)

    def _update_dia_box(self, widget, *_args):
        self.dia_shape.pos, self.dia_shape.size = widget.pos, widget.size

    def _ajustar_dia(self, *_args):
        """Diminui a letra do dia da semana até caber na caixa."""
        lab = self.dia_label
        if lab.width <= 0 or not lab.text: return
        lab.text_size = (lab.width, lab.height)
        largura = max(1, lab.width - dp(6))
        for tamanho in range(17, 7, -1):
            probe = CoreLabel(text=lab.text, font_size=sp(tamanho), bold=True); probe.refresh()
            if probe.texture.size[0] <= largura:
                lab.font_size = f"{tamanho}sp"; return
        lab.font_size = "8sp"

    def refresh_bell(self):
        if self.notifications_enabled:
            self.bell_button.fill_color = (0.12, 0.62, 0.28, 1); self.bell_button.pressed_color = (0.18, 0.72, 0.35, 1)
        else:
            self.bell_button.fill_color = (0.58, 0.18, 0.18, 1); self.bell_button.pressed_color = (0.70, 0.25, 0.25, 1)
        self.bell_button._sync_color(); self.desenhar_sino()

    def desenhar_sino(self, *_args):
        """Desenha um sino branco no botão; com um risco por cima quando desligado."""
        b = self.bell_button
        if not hasattr(self, "sino_grupo"):
            self.sino_grupo = InstructionGroup(); b.canvas.after.add(self.sino_grupo)
        g = self.sino_grupo; g.clear()
        s = min(b.width, b.height) * 0.62
        if s <= 0: return
        cx, cy = b.center_x, b.center_y
        w = h = s * 0.62
        base_y = cy - s * 0.22
        g.add(Color(1, 1, 1, 1))
        g.add(RoundedRectangle(pos=(cx - w / 2, base_y), size=(w, h), radius=[(w / 2, w / 2), (w / 2, w / 2), (1, 1), (1, 1)]))  # corpo
        g.add(RoundedRectangle(pos=(cx - s * 0.44, base_y - s * 0.10), size=(s * 0.88, s * 0.13), radius=[s * 0.06]))           # borda
        g.add(Ellipse(pos=(cx - s * 0.09, base_y - s * 0.26), size=(s * 0.18, s * 0.16)))                                   # badalo
        g.add(Ellipse(pos=(cx - s * 0.06, base_y + h - s * 0.05), size=(s * 0.12, s * 0.12)))                               # argola

    def update_datetime(self, *_args):
        agora = datetime.now()
        self.datetime_label.text = agora.strftime("%d/%m/%Y  %H:%M")
        nome, cor = DIAS_SEMANA[agora.weekday()]   # nomes fixos, não dependem do idioma do celular
        self.dia_label.text = nome
        self.dia_cor.rgba = cor

    def toggle_notifications(self, *_args):
        self.notifications_enabled = not self.notifications_enabled; self.refresh_bell()
        if self.notifications_enabled:
            self.schedule_foreground_check()
        elif self.notification_event is not None:
            self.notification_event.cancel(); self.notification_event = None

    def schedule_foreground_check(self):
        if self.notification_event is None and self.notifications_enabled:
            self.notification_event = Clock.schedule_interval(self.daily_foreground_notice, 60 * 60)

    def daily_foreground_notice(self, _dt): return

    def tocar_tudo(self, *_args):
        """Começa o programa inteiro pelo primeiro botão (abertura + Brasil Sudeste)."""
        self.open_block(BLOCOS[0])

    # ---------- Configurações salvas (vozes e horários) ----------
    def _pastas_config(self):
        return [APP_DATA_DIR, os.path.join(self.user_data_dir, "RadioDeep")]

    def carregar_config(self):
        for pasta in self._pastas_config():
            try:
                with open(os.path.join(pasta, CONFIG_ARQUIVO), "r", encoding="utf-8") as arquivo:
                    dados = json.load(arquivo)
                if isinstance(dados, dict): return dados
            except (OSError, ValueError):
                continue
        return {}

    def salvar_config(self):
        for pasta in self._pastas_config():
            try:
                os.makedirs(pasta, exist_ok=True)
                with open(os.path.join(pasta, CONFIG_ARQUIVO), "w", encoding="utf-8") as arquivo:
                    json.dump(self.config_radio, arquivo, ensure_ascii=False, indent=2)
                return True
            except OSError:
                continue
        return False

    def aplicar_config_vozes(self):
        """Troca tom e velocidade dos locutores pelos valores salvos (a voz Edge continua a mesma)."""
        salvas = self.config_radio.get("vozes", {})
        for locutor, (voz, pitch, rate) in VOZES_PADRAO.items():
            ajuste = salvas.get(locutor)
            if isinstance(ajuste, dict):
                try:
                    VOZES_EDGE[locutor] = (voz, formatar_ajuste(ajuste.get("pitch", ler_ajuste(pitch)), "Hz"), formatar_ajuste(ajuste.get("rate", ler_ajuste(rate)), "%"))
                except (TypeError, ValueError):
                    VOZES_EDGE[locutor] = (voz, pitch, rate)

    def horario_ligado(self, horario):
        return bool(self.config_radio.get("horarios", {}).get(horario, HORARIOS_PADRAO[horario]))

    # ---------- Sair do app ----------
    def confirmar_saida(self, *_args):
        box = BoxLayout(orientation="vertical", spacing=dp(10), padding=dp(12))
        box.add_widget(Label(text="Deseja sair da Rádio Deep?", color=(1, 1, 1, 1), font_size="16sp", bold=True))
        botoes = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
        sair = Button(text="Sair", bold=True, background_normal="", background_color=(0.72, 0.20, 0.20, 1), color=(1, 1, 1, 1))
        voltar = Button(text="Voltar", background_normal="", background_color=(0.50, 0.53, 0.55, 1), color=(1, 1, 1, 1))
        botoes.add_widget(voltar); botoes.add_widget(sair); box.add_widget(botoes)
        popup = Popup(title="Sair", content=box, size_hint=(0.86, None), height=dp(190), title_color=(1, 1, 1, 1))
        sair.bind(on_release=lambda *_: (popup.dismiss(), self.sair_do_app()))
        voltar.bind(on_release=popup.dismiss); popup.open()

    def sair_do_app(self):
        self.parar_audio(); self.stop()

    def _tecla_voltar(self, _window, key, *_args):
        """Botão voltar do celular: fecha a janela aberta ou pergunta se quer sair."""
        if key != 27: return False
        abertas = [w for w in Window.children if isinstance(w, ModalView)]
        if abertas:
            abertas[0].dismiss(); return True
        self.confirmar_saida(); return True

    # ---------- Reprodução contínua ----------
    def open_block(self, title):
        """Toca o bloco escolhido e depois segue sozinho pelos próximos, até o fim."""
        if title not in BLOCOS:
            return
        self.blocos_pulados, self.tocou_algo = [], False
        self.tocar_bloco(BLOCOS.index(title))

    def montar_playlist(self, title):
        playlist, missing = [], []
        for filename, speaker in MAPA_BLOCOS_AUDIO.get(title, []):
            path = self.find_track_file(filename)
            if path: playlist.append((path, speaker))
            else: missing.append(filename)
        return playlist, missing

    def tocar_bloco(self, indice):
        while indice < len(BLOCOS):
            titulo = BLOCOS[indice]
            playlist, faltando = self.montar_playlist(titulo)
            if playlist:
                self.bloco_atual, self.tocou_algo = indice, True
                self.destacar_bloco(indice)
                self.play_playlist(playlist, titulo)
                if faltando: self.label_player.text += " · faltam " + ", ".join(faltando)
                return
            self.blocos_pulados.append(titulo)   # sem áudio: pula para o próximo
            indice += 1
        self.fim_do_programa()

    def destacar_bloco(self, indice):
        for i, botao in enumerate(self.block_buttons):
            if i == indice: botao.definir_cores(COR_DESTAQUE, COR_TEXTO_CLARO)
            else: botao.definir_cores(*botao.cor_original)
        if indice is not None:
            self.block_scroll.scroll_to(self.block_buttons[indice], padding=dp(40), animate=True)

    def fim_do_programa(self):
        self.bloco_atual = None; self.current_sound = None; self.current_sound_path = None
        self.destacar_bloco(None); self.visualizer.parar()
        if not self.tocou_algo:
            self.label_player.text = "Nenhum áudio encontrado · gere os áudios na Área do Criador"
            self.info_popup("Áudio não encontrado", "Não achei os MP3 dos blocos. Gere os áudios na Área do Criador ou coloque os arquivos em:\n" + ROTEIRO_DIR)
            return
        texto = "Fim do programa · toque em Brasil Sudeste para ouvir de novo"
        if self.blocos_pulados: texto += " · sem áudio: " + ", ".join(self.blocos_pulados)
        self.label_player.text = texto
        Animation(scroll_y=1, d=0.8, t="out_quad").start(self.block_scroll)   # volta para o começo da lista

    def find_track_file(self, filename):
        folders = [APP_DATA_DIR] + AUDIO_DIRS + [os.path.join(os.path.expanduser("~"), "RadioDeep"), os.path.join(self.user_data_dir, "RadioDeep")]
        for folder in folders:
            candidate = os.path.join(folder, filename)
            if os.path.isfile(candidate): return candidate
        for folder in folders:
            if os.path.isdir(folder):
                for current, _dirs, names in os.walk(folder):
                    if filename in names: return os.path.join(current, filename)
        return None

    def play_playlist(self, playlist, title):
        self.queue_generation += 1; generation = self.queue_generation
        if self.current_sound is not None:
            try: self.current_sound.stop()
            except Exception: pass
        self.current_sound = None; self.audio_queue = list(playlist); self.queue_label = title; self._play_next_track(generation)

    def _play_next_track(self, generation):
        if generation != self.queue_generation: return
        if not self.audio_queue:
            # Bloco terminou: segue para o próximo automaticamente
            self.current_sound = None; self.current_sound_path = None
            proximo = (self.bloco_atual + 1) if self.bloco_atual is not None else len(BLOCOS)
            Clock.schedule_once(lambda _dt: self.tocar_bloco(proximo) if generation == self.queue_generation else None, 0.4)
            return
        path, speaker = self.audio_queue.pop(0); sound = SoundLoader.load(path)
        if sound is None:
            self.label_player.text = "Falha ao abrir: " + os.path.basename(path)
            Clock.schedule_once(lambda _dt: self._play_next_track(generation), 0); return
        self.current_sound = sound; self.current_sound_path = path
        sound.bind(on_stop=lambda *_args, current=sound, gen=generation: self._on_track_finished(current, gen))
        sound.play(); self.visualizer.iniciar(sound); self.label_player.text = "▶ " + self.queue_label + " · voz: " + speaker

    def _on_track_finished(self, sound, generation):
        if generation != self.queue_generation or sound is not self.current_sound: return
        self.current_sound = None; self.current_sound_path = None
        Clock.schedule_once(lambda _dt: self._play_next_track(generation), 0.15)

    def parar_audio(self, *_args):
        self.queue_generation += 1; self.audio_queue = []; self.bloco_atual = None
        sound = self.current_sound; self.current_sound = None; self.current_sound_path = None
        if sound is not None:
            try: sound.stop()
            except Exception: pass
        self.visualizer.parar(); self.destacar_bloco(None); self.label_player.text = "Reprodução parada"

    # ---------- Área do criador ----------
    def ask_creator_password(self, *_args):
        panel = BoxLayout(orientation="vertical", spacing=dp(10), padding=dp(14))
        with panel.canvas.before:
            Color(*COR_PAINEL); panel_bg = RoundedRectangle(pos=panel.pos, size=panel.size, radius=[dp(14)])
        panel.bind(pos=lambda w, *_: setattr(panel_bg, "pos", w.pos), size=lambda w, *_: setattr(panel_bg, "size", w.size))
        panel.add_widget(Label(text="ÁREA EXCLUSIVA DO CRIADOR\nDigite a senha para entrar.", color=COR_TEXTO, halign="center", valign="middle", bold=True))
        entry = TextInput(password=True, multiline=False, hint_text="Senha", size_hint_y=None, height=dp(50), padding=(dp(12), dp(12)))
        panel.add_widget(entry)
        submit = Button(text="ENTRAR", size_hint_y=None, height=dp(50), background_normal="", background_color=COR_AZUL, color=(1, 1, 1, 1), bold=True)
        cancel = Button(text="VOLTAR", size_hint_y=None, height=dp(44), background_normal="", background_color=(0.50, 0.53, 0.55, 1), color=(1, 1, 1, 1))
        panel.add_widget(submit); panel.add_widget(cancel)
        popup = Popup(title="RÁDIO DEEP · Área do Criador", content=panel, size_hint=(0.94, 0.58), title_color=(1, 1, 1, 1), separator_color=COR_AZUL, title_size="17sp")
        submit.bind(on_release=lambda *_: self.verify_creator_password(entry.text, popup))
        entry.bind(on_text_validate=lambda *_: self.verify_creator_password(entry.text, popup))
        cancel.bind(on_release=popup.dismiss); popup.open()

    def senha_atual(self):
        """Senha salva no app; se nunca foi trocada, vale a senha inicial."""
        return str(self.config_radio.get("senha") or SENHA_CRIADOR)

    def verify_creator_password(self, entered, popup):
        if entered == self.senha_atual():
            popup.dismiss(); self.open_creator_area(); return
        self.info_popup("Acesso", "Senha incorreta.")

    def mudar_senha(self):
        box = BoxLayout(orientation="vertical", spacing=dp(8), padding=dp(12))
        campos = []
        for dica in ("Senha atual", "Nova senha", "Repita a nova senha"):
            campo = TextInput(password=True, multiline=False, hint_text=dica, size_hint_y=None, height=dp(46), padding=(dp(12), dp(12)))
            box.add_widget(campo); campos.append(campo)
        aviso = Label(text="", color=(1.0, 0.75, 0.75, 1), font_size="13sp", halign="center", valign="middle", size_hint_y=None, height=dp(34))
        aviso.bind(size=lambda w, s: setattr(w, "text_size", s)); box.add_widget(aviso)
        botoes = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
        voltar = Button(text="Voltar", background_normal="", background_color=(0.50, 0.53, 0.55, 1), color=(1, 1, 1, 1))
        salvar = Button(text="SALVAR SENHA", bold=True, background_normal="", background_color=COR_LIGADO, color=(1, 1, 1, 1))
        botoes.add_widget(voltar); botoes.add_widget(salvar); box.add_widget(botoes)
        popup = Popup(title="Mudar senha", content=box, size_hint=(0.92, None), height=dp(380), title_color=(1, 1, 1, 1))

        def confirmar(*_args):
            atual, nova, repete = (campo.text for campo in campos)
            if atual != self.senha_atual():
                aviso.text = "A senha atual está incorreta."; return
            if len(nova) < 4:
                aviso.text = "A nova senha precisa ter pelo menos 4 caracteres."; return
            if nova != repete:
                aviso.text = "As duas senhas novas não são iguais."; return
            self.config_radio["senha"] = nova
            ok = self.salvar_config(); popup.dismiss()
            if ok: self.info_popup("Senha alterada", "A nova senha já vale na próxima vez que você entrar.")
            else: self.info_popup("Não foi possível salvar", "A senha vale nesta sessão, mas não consegui gravar o arquivo de configuração.")

        salvar.bind(on_release=confirmar); voltar.bind(on_release=popup.dismiss); popup.open()

    def open_creator_area(self):
        panel = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(9))
        with panel.canvas.before:
            Color(*COR_PAINEL); panel_bg = RoundedRectangle(pos=panel.pos, size=panel.size, radius=[dp(14)])
        panel.bind(pos=lambda w, *_: setattr(panel_bg, "pos", w.pos), size=lambda w, *_: setattr(panel_bg, "size", w.size))
        intro = Label(text="GERENCIAMENTO DA RÁDIO DEEP\nVozes, roteiro e horários de atualização", color=COR_TEXTO, bold=True, font_size="16sp", halign="center", valign="middle", size_hint_y=None, height=dp(64))
        intro.bind(size=lambda w, s: setattr(w, "text_size", s)); panel.add_widget(intro)
        scroll = ScrollView(do_scroll_x=False, bar_width=dp(4), scroll_type=["bars", "content"])
        cards = BoxLayout(orientation="vertical", spacing=dp(9), padding=(dp(2), dp(3)), size_hint_y=None)
        cards.bind(minimum_height=cards.setter("height"))
        cards.add_widget(Label(text="ROTEIRO DO DIA", color=COR_AZUL, bold=True, font_size="15sp", halign="left", size_hint_y=None, height=dp(34)))
        self.script_editor = TextInput(text=self.read_saved_script(), hint_text="Cole ou escreva aqui o roteiro completo...", multiline=True, size_hint_y=None, height=dp(220), font_size="14sp", padding=(dp(10), dp(10)), background_color=COR_PAINEL, foreground_color=COR_TEXTO, cursor_color=COR_AZUL)
        cards.add_widget(self.script_editor)
        save_text = Button(text="SALVAR TEXTO DO ROTEIRO", size_hint_y=None, height=dp(46), background_normal="", background_color=COR_AZUL, color=(1, 1, 1, 1), bold=True)
        save_text.bind(on_release=self.save_creator_text); cards.add_widget(save_text)
        self.audio_generation_button = Button(text="♪  GERAR ÁUDIOS DOS BLOCOS", font_name=FONTE_SIMBOLOS, size_hint_y=None, height=dp(48), background_normal="", background_color=(0.38, 0.22, 0.68, 1), color=(1, 1, 1, 1), bold=True)
        self.audio_generation_button.bind(on_release=self.gerar_audios_do_roteiro); cards.add_widget(self.audio_generation_button)
        dica = Label(text="Use [[BLOCO:ID]] em linha própria antes de cada texto. As tags roteiam assunto e voz.", color=COR_TEXTO, font_size="11sp", halign="left", valign="middle", size_hint_y=None, height=dp(42))
        dica.bind(size=lambda w, s: setattr(w, "text_size", s)); cards.add_widget(dica)
        sections = [
            ("CONFIGURAR VOZES", "Marina, Pedro, Dr. Alberto, Júlia e Davi — tom, velocidade e teste", self.configure_voices),
            ("ATUALIZAR ROTEIRO", "Escolher o conteúdo do dia para a pasta versao_roteiro_mp3", self.choose_script_file),
            ("HORÁRIOS DE ATUALIZAÇÃO", "08:00  ·  13:00  ·  18:00", self.show_schedule_info),
            ("MUDAR SENHA", "Trocar a senha da Área do Criador", self.mudar_senha),
        ]
        for heading, detail, action in sections:
            card = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(96), padding=(dp(12), dp(7)), spacing=dp(2))
            with card.canvas.before:
                Color(*COR_BOTAO); card_bg = RoundedRectangle(pos=card.pos, size=card.size, radius=[dp(16)])
            card.bind(pos=lambda w, *_a, shape=card_bg: setattr(shape, "pos", w.pos), size=lambda w, *_a, shape=card_bg: setattr(shape, "size", w.size))
            heading_label = Label(text=heading, color=COR_AZUL, bold=True, font_size="15sp", halign="left", valign="middle", size_hint_y=None, height=dp(30))
            heading_label.bind(size=lambda w, s: setattr(w, "text_size", s))
            detail_label = Label(text=detail, color=COR_TEXTO, font_size="12sp", halign="left", valign="middle")
            detail_label.bind(size=lambda w, s: setattr(w, "text_size", s))
            card.add_widget(heading_label); card.add_widget(detail_label)
            card.bind(on_touch_up=lambda w, t, fn=action: fn() if w.collide_point(*t.pos) else None)
            cards.add_widget(card)
        path_label = Label(text="Pasta do roteiro: " + ROTEIRO_DIR, color=(0.28, 0.32, 0.32, 1), font_size="10sp", halign="left", valign="middle", size_hint_y=None, height=dp(44))
        path_label.bind(size=lambda w, s: setattr(w, "text_size", s)); cards.add_widget(path_label)
        scroll.add_widget(cards); panel.add_widget(scroll)
        close = Button(text="Voltar", size_hint_y=None, height=dp(46), background_normal="", background_color=COR_AZUL, color=(1, 1, 1, 1), bold=True)
        panel.add_widget(close)
        popup = Popup(title="ÁREA EXCLUSIVA DO CRIADOR", content=panel, size_hint=(0.94, 0.88), title_color=(1, 1, 1, 1), separator_color=COR_AZUL, title_size="17sp")
        close.bind(on_release=popup.dismiss); popup.open()

    def choose_voice_sample(self): self.file_picker("Selecione uma amostra de voz", self.save_voice_sample, ("*.wav", "*.mp3", "*.m4a", "*.ogg"))

    def save_voice_sample(self, source):
        if not source: return
        destination_dir = os.path.join(self.user_data_dir, "amostras_voz"); os.makedirs(destination_dir, exist_ok=True)
        destination = os.path.join(destination_dir, os.path.basename(source))
        try:
            shutil.copy2(source, destination)
            self.info_popup("Amostra salva", "Cópia local salva em:\n" + destination + "\n\nIsso não envia a amostra ao Speechma. A integração com Speechma precisa de API ou fluxo autorizado.")
        except OSError as error:
            self.info_popup("Falha ao salvar", str(error))

    # ---------- Configurar vozes: tom, velocidade e teste ----------
    def configure_voices(self):
        sliders = {}   # locutor -> (slider de tom, slider de velocidade)
        box = BoxLayout(orientation="vertical", spacing=dp(8), padding=dp(10))
        scroll = ScrollView(do_scroll_x=False, bar_width=dp(4), scroll_type=["bars", "content"])
        lista = BoxLayout(orientation="vertical", spacing=dp(8), size_hint_y=None, padding=(dp(2), dp(2)))
        lista.bind(minimum_height=lista.setter("height"))
        for locutor, (_voz, pitch, rate) in VOZES_EDGE.items():
            card = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(200), padding=(dp(10), dp(6)), spacing=dp(2))
            with card.canvas.before:
                Color(*COR_BOTAO); card_bg = RoundedRectangle(pos=card.pos, size=card.size, radius=[dp(14)])
            card.bind(pos=lambda w, *_a, shape=card_bg: setattr(shape, "pos", w.pos), size=lambda w, *_a, shape=card_bg: setattr(shape, "size", w.size))
            titulo = Label(text=locutor, color=COR_AZUL, bold=True, font_size="16sp", halign="left", valign="middle", size_hint_y=None, height=dp(28))
            titulo.bind(size=lambda w, s: setattr(w, "text_size", s))
            tom_valor, vel_valor = ler_ajuste(pitch), ler_ajuste(rate)
            tom_label = Label(text=f"Tom: {tom_valor:+d} Hz", color=COR_TEXTO, font_size="13sp", halign="left", valign="middle", size_hint_y=None, height=dp(20))
            tom_label.bind(size=lambda w, s: setattr(w, "text_size", s))
            tom = Slider(min=-50, max=50, value=tom_valor, step=1, size_hint_y=None, height=dp(34))
            tom.bind(value=lambda _w, v, lab=tom_label: setattr(lab, "text", f"Tom: {int(round(v)):+d} Hz"))
            vel_label = Label(text=f"Velocidade: {vel_valor:+d} %", color=COR_TEXTO, font_size="13sp", halign="left", valign="middle", size_hint_y=None, height=dp(20))
            vel_label.bind(size=lambda w, s: setattr(w, "text_size", s))
            vel = Slider(min=-50, max=50, value=vel_valor, step=1, size_hint_y=None, height=dp(34))
            vel.bind(value=lambda _w, v, lab=vel_label: setattr(lab, "text", f"Velocidade: {int(round(v)):+d} %"))
            testar = Button(text="▶  TESTAR", font_name=FONTE_SIMBOLOS, size_hint_y=None, height=dp(34), background_normal="", background_color=COR_AZUL, color=(1, 1, 1, 1), bold=True, font_size="13sp")
            testar.bind(on_release=lambda btn, nome=locutor, t=tom, v=vel: self.testar_voz(nome, int(round(t.value)), int(round(v.value)), btn))
            for item in (titulo, tom_label, tom, vel_label, vel, testar): card.add_widget(item)
            lista.add_widget(card); sliders[locutor] = (tom, vel)
        scroll.add_widget(lista); box.add_widget(scroll)
        botoes = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
        salvar = Button(text="SALVAR VOZES", bold=True, background_normal="", background_color=COR_LIGADO, color=(1, 1, 1, 1))
        fechar = Button(text="Voltar", background_normal="", background_color=(0.50, 0.53, 0.55, 1), color=(1, 1, 1, 1))
        botoes.add_widget(fechar); botoes.add_widget(salvar); box.add_widget(botoes)
        popup = Popup(title="Configurar vozes", content=box, size_hint=(0.94, 0.90), title_color=(1, 1, 1, 1))
        salvar.bind(on_release=lambda *_: self.salvar_vozes(sliders, popup))
        fechar.bind(on_release=popup.dismiss); popup.open()

    def salvar_vozes(self, sliders, popup):
        vozes = {locutor: {"pitch": int(round(tom.value)), "rate": int(round(vel.value))} for locutor, (tom, vel) in sliders.items()}
        self.config_radio["vozes"] = vozes
        self.aplicar_config_vozes()
        ok = self.salvar_config(); popup.dismiss()
        if ok: self.info_popup("Vozes salvas", "Tom e velocidade valem para os próximos áudios gerados.")
        else: self.info_popup("Não foi possível salvar", "Os ajustes valem nesta sessão, mas não consegui gravar o arquivo de configuração.")

    def testar_voz(self, locutor, pitch, rate, botao):
        if not EDGE_TTS_AVAILABLE:
            self.info_popup("Edge TTS necessário", "Instale o pacote edge-tts no mesmo ambiente Python/AnvPy que executa o app (pip install edge-tts). O teste precisa de internet."); return
        if self.teste_ativo: return
        self.teste_ativo = True; botao.disabled = True; botao.text = "Gerando..."
        voz = VOZES_PADRAO[locutor][0]
        texto = f"Olá, eu sou {locutor}, aqui na Rádio Deep. Este é um teste de voz."
        try:
            pasta = os.path.join(self.user_data_dir, "RadioDeep"); os.makedirs(pasta, exist_ok=True)
        except OSError:
            pasta = self.user_data_dir
        caminho = os.path.join(pasta, "teste_voz.mp3")
        threading.Thread(target=self._testar_voz_thread, args=(voz, texto, formatar_ajuste(pitch, "Hz"), formatar_ajuste(rate, "%"), caminho, botao), daemon=True).start()

    def _testar_voz_thread(self, voz, texto, pitch, rate, caminho, botao):
        erro = None
        try:
            asyncio.run(edge_tts.Communicate(text=texto, voice=voz, pitch=pitch, rate=rate).save(caminho))
        except Exception as e:
            erro = str(e)
        Clock.schedule_once(lambda _dt: self._tocar_teste(caminho, botao, erro), 0)

    def _tocar_teste(self, caminho, botao, erro):
        self.teste_ativo = False; botao.disabled = False; botao.text = "▶  TESTAR"
        if erro:
            self.info_popup("Falha no teste", erro); return
        if self.teste_sound is not None:
            try: self.teste_sound.stop(); self.teste_sound.unload()
            except Exception: pass
        self.parar_audio()   # não deixa o programa tocando por cima do teste
        self.teste_sound = SoundLoader.load(caminho)
        if self.teste_sound is None:
            self.info_popup("Falha no teste", "Não consegui abrir o áudio de teste."); return
        self.teste_sound.play()

    def choose_script_file(self): self.file_picker("Selecione o roteiro ou áudio do dia", self.copy_script_file, ("*.txt", "*.mp3", "*.wav", "*.ogg"))

    def pasta_radio_gravavel(self):
        candidatos = [APP_DATA_DIR, ROTEIRO_DIR, os.path.join(os.path.expanduser("~"), "RadioDeep"), os.path.join(self.user_data_dir, "RadioDeep")]
        ultimo_erro = None
        for pasta in candidatos:
            try:
                os.makedirs(pasta, exist_ok=True); teste = os.path.join(pasta, ".radiodeep_write_test")
                with open(teste, "w", encoding="utf-8") as arquivo: arquivo.write("ok")
                os.remove(teste); return pasta
            except OSError as erro:
                ultimo_erro = erro
        raise PermissionError("Não foi possível gravar em Download/RadioDeep nem na pasta privada do app. Verifique as permissões de arquivos do AnvPy.") from ultimo_erro

    def read_saved_script(self):
        candidatos = [os.path.join(APP_DATA_DIR, "roteiro_do_dia.txt"), os.path.join(ROTEIRO_DIR, "roteiro_do_dia.txt"), os.path.join(os.path.expanduser("~"), "RadioDeep", "roteiro_do_dia.txt"), os.path.join(self.user_data_dir, "RadioDeep", "roteiro_do_dia.txt")]
        for path in candidatos:
            try:
                with open(path, "r", encoding="utf-8") as script_file: return script_file.read()
            except (OSError, UnicodeError):
                continue
        return ""

    def save_creator_text(self, *_args):
        text = self.script_editor.text.strip()
        if not text:
            self.info_popup("Roteiro", "Cole ou escreva o texto antes de salvar."); return
        try:
            pasta = self.pasta_radio_gravavel(); path = os.path.join(pasta, "roteiro_do_dia.txt")
            with open(path, "w", encoding="utf-8") as script_file: script_file.write(text + "\n")
            self.info_popup("Roteiro salvo", "O texto foi salvo em:\n" + path)
        except OSError as error:
            self.info_popup("Não foi possível salvar", str(error))

    def gerar_audios_do_roteiro(self, *_args):
        if self.audio_generation_active:
            self.info_popup("Geração em andamento", "Aguarde as faixas atuais terminarem."); return
        if not EDGE_TTS_AVAILABLE:
            self.info_popup("Edge TTS necessário", "Instale o pacote edge-tts no mesmo ambiente Python/AnvPy que executa o app (pip install edge-tts). A geração precisa de internet. Depois, feche e abra o app novamente."); return
        roteiro = self.script_editor.text.strip()
        if not roteiro:
            self.info_popup("Roteiro vazio", "Cole o roteiro completo na área de texto primeiro."); return
        partes = separar_roteiro_em_faixas(roteiro)
        trabalhos, ausentes = [], []
        for titulo, arquivo, locutor, _aliases in FAIXAS_DO_ROTEIRO:
            texto = partes.get(titulo, "")
            if locutor not in VOZES_EDGE: continue
            if not texto:
                ausentes.append(titulo); continue
            texto = re.sub(r"^\s*" + LOCUTORES_RE + r"\s*:\s*", "", texto, count=1, flags=re.IGNORECASE).strip()
            if texto: trabalhos.append((arquivo, locutor, texto))
        if not trabalhos:
            exemplo = ("[[BLOCO:ABERTURA_MARINA]]\nTexto da abertura...\n\n[[BLOCO:ABERTURA_PEDRO]]\nTexto do Pedro...\n\n[[BLOCO:BRASIL_SUDESTE]]\nTexto da notícia...\n\n[[BLOCO:PANORAMA_DAVI]]\nTexto do Davi...\n\n[[BLOCO:DESPEDIDA_MARINA]]\nDespedida da Marina...\n\n[[BLOCO:DESPEDIDA_PEDRO]]\nDespedida do Pedro...")
            self.info_popup("Tags dos blocos não identificadas", "Coloque uma tag [[BLOCO:ID]] em linha própria antes do texto de cada bloco. Exemplo:\n\n" + exemplo); return
        try:
            pasta = self.pasta_radio_gravavel()
        except OSError as erro:
            self.info_popup("Pasta de áudio", str(erro)); return
        self.parar_audio(); self.audio_generation_active = True; self.audio_generation_button.disabled = True
        self.info_popup("Gerando as vozes", f"Vou gerar {len(trabalhos)} faixa(s) com Edge TTS. Mantenha o app aberto e conectado à internet.")
        threading.Thread(target=self._gerar_audios_thread, args=(pasta, trabalhos, ausentes), daemon=True).start()

    def _gerar_audios_thread(self, pasta, trabalhos, ausentes):
        async def gerar_todas():
            geradas, falhas = [], []
            for arquivo, locutor, texto in trabalhos:
                caminho = os.path.join(pasta, arquivo); temporario = caminho + ".part"
                try:
                    voz, pitch, rate = VOZES_EDGE[locutor]
                    await edge_tts.Communicate(text=texto, voice=voz, pitch=pitch, rate=rate).save(temporario)
                    os.replace(temporario, caminho); geradas.append(arquivo)
                except Exception as erro:
                    try:
                        if os.path.exists(temporario): os.remove(temporario)
                    except OSError:
                        pass
                    falhas.append(f"{arquivo}: {erro}")
            return geradas, falhas
        try:
            geradas, falhas = asyncio.run(gerar_todas()); resultado = (geradas, falhas, ausentes, pasta, None)
        except Exception as erro:
            resultado = ([], [], ausentes, pasta, str(erro))
        Clock.schedule_once(lambda _dt, resultado=resultado: self._finalizar_geracao_audios(resultado), 0)

    def _finalizar_geracao_audios(self, resultado):
        geradas, falhas, ausentes, pasta, erro_geral = resultado
        self.audio_generation_active = False
        if hasattr(self, "audio_generation_button"): self.audio_generation_button.disabled = False
        if erro_geral:
            self.info_popup("Falha na geração", erro_geral); return
        mensagem = f"Faixas geradas: {len(geradas)}.\nPasta: {pasta}"
        if ausentes: mensagem += "\n\nSem texto/título reconhecido: " + ", ".join(ausentes)
        if falhas: mensagem += "\n\nFalhas: " + " | ".join(falhas)
        if "Davi.mp3" in geradas: mensagem += "\n\nPanorama Financeiro do Davi salvo como Davi.mp3."
        self.info_popup("Geração concluída", mensagem)

    def copy_script_file(self, source):
        if not source: return
        try:
            pasta = self.pasta_radio_gravavel(); destination = os.path.join(pasta, os.path.basename(source))
            if os.path.abspath(source) != os.path.abspath(destination): shutil.copy2(source, destination)
            if source.lower().endswith(".txt"):
                try:
                    with open(destination, "r", encoding="utf-8") as script_file: self.script_editor.text = script_file.read()
                except (OSError, UnicodeError):
                    pass
            self.info_popup("Conteúdo atualizado", "Arquivo copiado para:\n" + destination)
        except OSError as error:
            self.info_popup("Falha ao atualizar", str(error))

    # ---------- Horários: três botões verde (ligado) / vermelho (desligado) ----------
    def show_schedule_info(self):
        box = BoxLayout(orientation="vertical", spacing=dp(10), padding=dp(12))
        aviso = Label(text="Toque para ligar (verde) ou desligar (vermelho).\nOs horários não são anunciados ao público.", color=(1, 1, 1, 1), halign="center", valign="middle", size_hint_y=None, height=dp(60))
        aviso.bind(size=lambda w, s: setattr(w, "text_size", s)); box.add_widget(aviso)
        for horario in HORARIOS:
            botao = Button(text="", size_hint_y=None, height=dp(54), bold=True, font_size="17sp", background_normal="", color=(1, 1, 1, 1))
            self._estilizar_horario(botao, horario)
            botao.bind(on_release=lambda btn, h=horario: self.alternar_horario(btn, h))
            box.add_widget(botao)
        fechar = Button(text="Voltar", size_hint_y=None, height=dp(46), background_normal="", background_color=(0.50, 0.53, 0.55, 1), color=(1, 1, 1, 1))
        box.add_widget(fechar)
        popup = Popup(title="Horários de atualização", content=box, size_hint=(0.90, None), height=dp(330), title_color=(1, 1, 1, 1))
        fechar.bind(on_release=popup.dismiss); popup.open()

    def _estilizar_horario(self, botao, horario):
        ligado = self.horario_ligado(horario)
        botao.text = f"{horario}  ·  {'LIGADO' if ligado else 'DESLIGADO'}"
        botao.background_color = COR_LIGADO if ligado else COR_DESLIGADO

    def alternar_horario(self, botao, horario):
        self.config_radio.setdefault("horarios", {})[horario] = not self.horario_ligado(horario)
        self._estilizar_horario(botao, horario)
        self.salvar_config()

    def file_picker(self, title, callback, filters):
        chooser = FileChooserListView(path="/storage/emulated/0/Download", filters=list(filters), dirselect=False)
        box = BoxLayout(orientation="vertical", spacing=dp(8), padding=dp(8)); box.add_widget(chooser)
        buttons = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
        choose = Button(text="Selecionar", background_normal="", background_color=COR_AZUL, color=(1, 1, 1, 1))
        cancel = Button(text="Cancelar", background_normal="", background_color=(0.50, 0.53, 0.55, 1), color=(1, 1, 1, 1))
        buttons.add_widget(choose); buttons.add_widget(cancel); box.add_widget(buttons)
        popup = Popup(title=title, content=box, size_hint=(0.96, 0.88), title_color=(1, 1, 1, 1))
        choose.bind(on_release=lambda *_: self._finish_file_picker(chooser, popup, callback)); cancel.bind(on_release=popup.dismiss); popup.open()

    def _finish_file_picker(self, chooser, popup, callback):
        selection = list(chooser.selection); popup.dismiss()
        if selection: callback(selection[0])
        else: self.info_popup("Seleção", "Selecione um arquivo primeiro.")

    def info_popup(self, title, message):
        compact = title in {"Roteiro salvo", "Gerando as vozes", "Geração concluída"}
        close = Button(text="OK", size_hint_y=None, height=dp(44), background_normal="", background_color=COR_AZUL, color=(1, 1, 1, 1))
        if compact:
            box = BoxLayout(orientation="vertical", spacing=dp(8), padding=dp(12), size_hint=(1, None), height=dp(150))
            label = Label(text=message, color=COR_TEXTO, halign="center", valign="middle", size_hint_y=None, height=dp(32))
            box.add_widget(label); box.add_widget(close)
            popup = Popup(title=title, content=box, size_hint=(0.90, None), height=dp(170), title_color=(1, 1, 1, 1))

            def fit_popup_content(*_args):
                if box.width <= dp(20): return
                label.text_size = (max(dp(20), box.width - dp(24)), None); label.texture_update()
                label.height = max(dp(24), label.texture_size[1] + dp(4))
                box.height = label.height + close.height + dp(8) + dp(24); popup.height = box.height + dp(46)
            box.bind(width=fit_popup_content); Clock.schedule_once(fit_popup_content, 0)
        else:
            box = BoxLayout(orientation="vertical", spacing=dp(10), padding=dp(12))
            label = Label(text=message, color=COR_TEXTO, halign="center", valign="middle"); label.bind(size=lambda w, s: setattr(w, "text_size", s))
            box.add_widget(label); box.add_widget(close)
            popup = Popup(title=title, content=box, size_hint=(0.90, 0.58), title_color=(1, 1, 1, 1))
        close.bind(on_release=popup.dismiss); popup.open()


if __name__ == "__main__":
    RadioDeepApp().run()
