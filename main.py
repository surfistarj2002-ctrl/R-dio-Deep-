
from kivymd.app import MDApp
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.widget import Widget
from kivy.clock import Clock
from kivy.graphics import Color, RoundedRectangle, Rectangle
from kivy.core.window import Window
from kivy.core.audio import SoundLoader
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.checkbox import CheckBox
from kivy.uix.scrollview import ScrollView
import random
import datetime
import os
import time
from jnius import autoclass # Usado para permissões no Android

# Cor de fundo creme (Turma da Mônica)
Window.clearcolor = (0.96, 0.94, 0.86, 1)

BLOCOS = [
    "Brasil Sudeste", "Brasil Sul", "Brasil Centro-Oeste", "Brasil Nordeste",
    "Brasil Norte", "América do Norte", "América Central e Sul", "Europa",
    "África", "Oriente Médio", "Rússia e Ucrânia", "Ásia",
    "Astronomia com Dr. Alberto", "Júlia — Clima e Viralizou", 
    "Esportes com Pedro", "Panorama Financeiro com Davi Carneiro"
]

KV = '''
<MDBox@BoxLayout>:
    orientation: 'vertical'
    spacing: "10dp"
    padding: "10dp"

<MDLabelTitle@Label>:
    font_size: "40sp"
    color: 0.1, 0.4, 0.8, 1
    bold: True

<MDLabelSub@Label>:
    font_size: "16sp"
    color: 0.3, 0.3, 0.3, 1
    italic: True
'''

class VisualizadorAudio(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.bars = 30
        self.heights = [0.1] * self.bars
        self.bind(pos=self.desenhar, size=self.desenhar)
        Clock.schedule_interval(self.atualizar, 0.15)

    def atualizar(self, dt):
        for i in range(self.bars):
            self.heights[i] = random.uniform(0.2, 1.0)
        self.desenhar()

    def desenhar(self, *args):
        self.canvas.clear()
        with self.canvas:
            Color(0.1, 0.12, 0.15, 1)
            RoundedRectangle(pos=self.pos, size=self.size, radius=[(8,8)])
            
            bar_width = (self.width - 20) / self.bars
            for i, h in enumerate(self.heights):
                x = self.pos[0] + 10 + (i * bar_width)
                bar_h = self.height * h * 0.7
                y = self.pos[1] + (self.height - bar_h) / 2
                
                if i % 2 == 0:
                    Color(0.2, 0.6, 1, 1)
                else:
                    Color(0.4, 0.9, 0.1, 1)
                
                Rectangle(pos=(x, y), size=(bar_width - 3, bar_h))

class TelaOuvinte(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.som_atual = None
        self.ultimo_clique = 0
        self.layout_principal = BoxLayout(orientation='vertical', spacing=10, padding=10)
        
        # Header
        header = BoxLayout(orientation='horizontal', size_hint_y=None, height=60, padding=(10, 0))
        with header.canvas.before:
            Color(0.1, 0.4, 0.8, 1)
            self.rect_header = Rectangle(pos=header.pos, size=header.size)
        header.bind(pos=lambda obj, val: setattr(self.rect_header, 'pos', obj.pos))
        header.bind(size=lambda obj, val: setattr(self.rect_header, 'size', obj.size))
        
        header.add_widget(Label(text="[b]📻 DeepSeek[/b]", markup=True, color=(1,1,1,1), font_size="20sp"))
        
        # BOTÃO SECRETO AQUI (ícone da rádio)
        btn_secreto = Button(text="(•)", size_hint_x=None, width=50, background_normal='', background_color=(0.2, 0.5, 0.9, 1))
        btn_secreto.bind(on_release=self.verificar_clique_duplo)
        header.add_widget(btn_secreto)
        
        self.layout_principal.add_widget(header)

        # Títulos
                # Títulos
        titulo_box = BoxLayout(orientation='vertical', size_hint_y=None, height=100)
        titulo_box.add_widget(Label(text='Rádio Deep', font_size=40, bold=True, color=(0.1, 0.4, 0.8, 1)))
        titulo_box.add_widget(Label(text='Seu giro de notícias, em qualquer lugar do planeta.', font_size=16, italic=True, color=(0.3, 0.3, 0.3, 1)))


        self.layout_principal.add_widget(titulo_box)

        # Visualizador
        self.vis = VisualizadorAudio(size_hint_y=None, height=150)
        self.layout_principal.add_widget(self.vis)

        # Player Info
        self.label_player = Label(text="Nenhum áudio tocando", color=(0,0,0,1), size_hint_y=None, height=30)
        self.layout_principal.add_widget(self.label_player)

        # Data
        self.label_data = Label(text="30 de novembro de 2026 · 8:00 hrs", color=(0,0,0,1), size_hint_y=None, height=40)
        self.layout_principal.add_widget(self.label_data)
        Clock.schedule_interval(self.atualizar_relogio, 1)

        # Lista de Blocos
        scroll = ScrollView()
        lista_box = BoxLayout(orientation='vertical', spacing=10, size_hint_y=None)
        lista_box.bind(minimum_height=lista_box.setter('height'))

        for i, bloco in enumerate(BLOCOS):
            btn = Button(text=f"{i+1:02d}  {bloco}  >", size_hint_y=None, height=60, 
                         background_normal='', background_color=(0.1, 0.4, 0.8, 1), 
                         color=(1,1,1,1), font_size="16sp")
            btn.bind(on_press=lambda x, b=bloco: self.tocar_audio(b))
            lista_box.add_widget(btn)

        scroll.add_widget(lista_box)
        self.layout_principal.add_widget(scroll)

        self.add_widget(self.layout_principal)

    def atualizar_relogio(self, dt):
        agora = datetime.datetime.now()
        meses = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
        self.label_data.text = f"{agora.day} de {meses[agora.month-1]} de {agora.year} · {agora.hour:02d}:{agora.minute:02d} hrs"

    def verificar_clique_duplo(self, instance):
        tempo_atual = time.time()
        # Se o tempo entre o clique atual e o anterior for menor que 0.5s, é clique duplo
        if tempo_atual - self.ultimo_clique < 0.5:
            self.manager.current = 'senha'
            self.ultimo_clique = 0 # Reseta
        else:
            self.ultimo_clique = tempo_atual

    def tocar_audio(self, bloco):
        # Tenta achar na pasta de Download normal, ou na pasta do app (caso o Android bloqueie)
        pastas = [
            "/storage/emulated/0/Download/RadioDeep",
            "/storage/emulated/0/Android/data/org.test.radioplayer/files/Download/RadioDeep"
        ]
        
        # Mapeamento simples de voz apenas para teste
        voz_arquivo = "Marina.mp3" 
        
        caminho_encontrado = None
        for pasta in pastas:
            caminho = os.path.join(pasta, voz_arquivo)
            if os.path.exists(caminho):
                caminho_encontrado = caminho
                break
        
        if caminho_encontrado:
            if self.som_atual:
                self.som_atual.stop()
            self.som_atual = SoundLoader.load(caminho_encontrado)
            if self.som_atual:
                self.som_atual.play()
                self.label_player.text = f"Tocando: {bloco} (Voz: {voz_arquivo})"
        else:
            self.label_player.text = f"Erro: {voz_arquivo} não encontrado!"


class TelaSenha(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation='vertical', spacing=20, padding=40)
        
        layout.add_widget(Label(text="Área Restrita", font_size="30sp", color=(0.1, 0.4, 0.8, 1), bold=True))
        layout.add_widget(Label(text="Digite a senha do criador:", color=(0,0,0,1), font_size="16sp"))
        
        self.senha_input = TextInput(password=True, multiline=False, size_hint_y=None, height=50, font_size="20sp")
        layout.add_widget(self.senha_input)
        
        self.label_erro = Label(text="", color=(1, 0, 0, 1), size_hint_y=None, height=30)
        layout.add_widget(self.label_erro)
        
        btn_entrar = Button(text="Entrar", size_hint_y=None, height=50, background_normal='', background_color=(0.1, 0.4, 0.8, 1), color=(1,1,1,1))
        btn_entrar.bind(on_press=self.verificar_senha)
        layout.add_widget(btn_entrar)
        
        btn_voltar = Button(text="Voltar", size_hint_y=None, height=50, background_normal='', background_color=(0.6, 0.6, 0.6, 1), color=(1,1,1,1))
        btn_voltar.bind(on_press=self.voltar)
        layout.add_widget(btn_voltar)
        
        self.add_widget(layout)

    def verificar_senha(self, instance):
        # SENHA PROVISÓRIA: admin123 (Depois a gente pode mudar)
        if self.senha_input.text == "admin123":
            self.label_erro.text = ""
            self.senha_input.text = ""
            self.manager.current = 'criador'
        else:
            self.label_erro.text = "Senha incorreta!"

    def voltar(self, instance):
        self.senha_input.text = ""
        self.label_erro.text = ""
        self.manager.current = 'ouvinte'


class TelaCriador(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation='vertical', spacing=10, padding=10)
        
        # Header do Criador
        header = BoxLayout(orientation='horizontal', size_hint_y=None, height=50)
        with header.canvas.before:
            Color(0.1, 0.2, 0.5, 1) # Azul mais escuro para diferenciar
            self.rect_header_criador = Rectangle(pos=header.pos, size=header.size)
        header.bind(pos=lambda obj, val: setattr(self.rect_header_criador, 'pos', obj.pos))
        header.bind(size=lambda obj, val: setattr(self.rect_header_criador, 'size', obj.size))
        header.add_widget(Label(text="Painel do Criador (Admin)", bold=True, color=(1,1,1,1)))
        layout.add_widget(header)
        
        # Sininho de Notificação
        sininho_box = BoxLayout(orientation='horizontal', size_hint_y=None, height=50, spacing=10)
        self.btn_sininho = Button(text="🔔 Notificações: LIGADAS", background_normal='', background_color=(0.2, 0.8, 0.2, 1), color=(1,1,1,1))
        self.btn_sininho.bind(on_press=self.alternar_sininho)
        sininho_box.add_widget(self.btn_sininho)
        layout.add_widget(sininho_box)
        
        # Área de Roteiro
        layout.add_widget(Label(text="Roteiro do Dia:", color=(0,0,0,1), size_hint_y=None, height=30))
        self.roteiro_input = TextInput(hint_text="Cole seu roteiro aqui...", multiline=True)
        layout.add_widget(self.roteiro_input)
        
        btn_salvar_roteiro = Button(text="Salvar Roteiro", size_hint_y=None, height=50, background_normal='', background_color=(0.1, 0.4, 0.8, 1), color=(1,1,1,1))
        btn_salvar_roteiro.bind(on_press=self.salvar_roteiro)
        layout.add_widget(btn_salvar_roteiro)
        
        # Vozes TTS e Clone (Apenas visual por enquanto)
        layout.add_widget(Label(text="Vozes TTS Configuradas: Marina, Pedro, Dr. Alberto, Júlia", color=(0,0,0,1), size_hint_y=None, height=30))
        layout.add_widget(Label(text="Voz Clonada: Davi Carneiro (+)", color=(0,0,0,1), size_hint_y=None, height=30))
        
        # Botão Voltar
        btn_voltar = Button(text="Sair do Painel", size_hint_y=None, height=50, background_normal='', background_color=(0.8, 0.2, 0.2, 1), color=(1,1,1,1))
        btn_voltar.bind(on_press=self.voltar)
        layout.add_widget(btn_voltar)
        
        self.add_widget(layout)

    def alternar_sininho(self, instance):
        if "LIGADAS" in self.btn_sininho.text:
            self.btn_sininho.text = "🔕 Notificações: DESLIGADAS"
            self.btn_sininho.background_color = (0.8, 0.2, 0.2, 1) # Vermelho
        else:
            self.btn_sininho.text = "🔔 Notificações: LIGADAS"
            self.btn_sininho.background_color = (0.2, 0.8, 0.2, 1) # Verde

    def salvar_roteiro(self, instance):
        # Futuramente: Salvar em um arquivo JSON ou TXT
        print("Roteiro Salvo:", self.roteiro_input.text)
        self.roteiro_input.text = ""

    def voltar(self, instance):
        self.manager.current = 'ouvinte'


class RadioApp(MDApp):
    def build(self):
        # Pede permissão de armazenamento no Android
        try:
            from android.permissions import request_permissions, Permission
            request_permissions([Permission.READ_EXTERNAL_STORAGE, Permission.WRITE_EXTERNAL_STORAGE])
        except:
            pass # Ignora se estiver rodando no PC
            
        Builder.load_string(KV)
        sm = ScreenManager()
        sm.add_widget(TelaOuvinte(name='ouvinte'))
        sm.add_widget(TelaSenha(name='senha'))
        sm.add_widget(TelaCriador(name='criador'))
        return sm

if __name__ == '__main__':
    RadioApp().run()