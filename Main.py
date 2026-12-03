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
from kivy.uix.scrollview import ScrollView
import random
import datetime
import os
import time

Window.clearcolor = (0.96, 0.94, 0.86, 1)

BLOCOS = [
    "01 Brasil Sudeste", "02 Brasil Sul", "03 Brasil Centro-Oeste", "04 Brasil Nordeste",
    "05 Brasil Norte", "06 América do Norte", "07 América Central e Sul", "08 Europa",
    "09 África", "10 Oriente Médio", "11 Rússia e Ucrânia", "12 Ásia",
    "13 Astronomia com Dr. Alberto", "14 Júlia — Clima e Viralizou",
    "15 Esportes com Pedro", "16 Panorama Financeiro com Davi Carneiro"
]

KV = '''
<MDBox@BoxLayout>:
    orientation: 'vertical'
    spacing: "10dp"
    padding: "10dp"
'''

class VisualizadorAudio(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.bars = 40
        self.heights = [0.1] * self.bars
        self.bind(pos=self.desenhar, size=self.desenhar)
        Clock.schedule_interval(self.atualizar, 0.12)
        self.tocando = False

    def iniciar_animacao(self):
        self.tocando = True

    def parar_animacao(self):
        self.tocando = False
        for i in range(self.bars):
            self.heights[i] = 0.1
        self.desenhar()

    def atualizar(self, dt):
        if self.tocando:
            for i in range(self.bars):
                self.heights[i] = random.uniform(0.15, 1.0)
        else:
            for i in range(self.bars):
                self.heights[i] = max(0.1, self.heights[i] - 0.02)
        self.desenhar()

    def desenhar(self, *args):
        self.canvas.clear()
        with self.canvas:
            Color(0.08, 0.10, 0.14, 1)
            RoundedRectangle(pos=self.pos, size=self.size, radius=[(10,10)])
            bar_width = (self.width - 30) / self.bars
            for i, h in enumerate(self.heights):
                x = self.x + 15 + (i * bar_width)
                bar_h = self.height * h * 0.75
                y = self.y + (self.height - bar_h) / 2
                if i % 2 == 0:
                    Color(0.18, 0.55, 0.95, 1)
                else:
                    Color(0.35, 0.85, 0.15, 1)
                Rectangle(pos=(x, y), size=(bar_width - 1.5, bar_h))

class TelaOuvinte(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.som_atual = None
        self.ultimo_clique = 0
        self.notificacoes_ligadas = True
        self.layout_principal = BoxLayout(orientation='vertical', spacing=8, padding=[10, 5, 10, 5])

        header = BoxLayout(orientation='horizontal', size_hint_y=None, height=60, padding=(15, 0))
        with header.canvas.before:
            Color(0.1, 0.4, 0.8, 1)
            self.rect_header = Rectangle(pos=header.pos, size=header.size)
        header.bind(pos=lambda obj, val: setattr(self.rect_header, 'pos', obj.pos))
        header.bind(size=lambda obj, val: setattr(self.rect_header, 'size', obj.size))
        header.add_widget(Label(text="[b]📻 DeepSeek · Rádio Deep[/b]", markup=True, color=(1,1,1,1), font_size="19sp"))

        self.btn_sininho = Button(text="🔔 LIGADAS", size_hint_x=None, width=130,
                                  background_normal='', background_color=(0.2, 0.8, 0.2, 1), color=(1,1,1,1), font_size="13sp")
        self.btn_sininho.bind(on_press=self.alternar_sininho)
        header.add_widget(self.btn_sininho)

        btn_secreto = Button(text="(•)", size_hint_x=None, width=50, background_normal='', background_color=(0.2, 0.5, 0.9, 1))
        btn_secreto.bind(on_release=self.verificar_clique_duplo)
        header.add_widget(btn_secreto)

        self.layout_principal.add_widget(header)

        titulo_box = BoxLayout(orientation='vertical', size_hint_y=None, height=90)
        titulo_box.add_widget(Label(text='Rádio Deep', font_size=34, bold=True, color=(0.1, 0.4, 0.8, 1)))
        titulo_box.add_widget(Label(text='Seu giro de notícias, em qualquer lugar do planeta.', font_size=14, italic=True, color=(0.3, 0.3, 0.3, 1)))
        self.layout_principal.add_widget(titulo_box)

        self.vis = VisualizadorAudio(size_hint_y=None, height=130)
        self.layout_principal.add_widget(self.vis)

        self.label_player = Label(text="Nenhum áudio tocando", color=(0,0,0,1), size_hint_y=None, height=40, font_size="14sp")
        self.layout_principal.add_widget(self.label_player)

        self.label_data = Label(text="Carregando data...", color=(0,0,0,1), size_hint_y=None, height=35, font_size="14sp")
        self.layout_principal.add_widget(self.label_data)
        Clock.schedule_interval(self.atualizar_relogio, 1)

        scroll = ScrollView()
        lista_box = BoxLayout(orientation='vertical', spacing=8, size_hint_y=None)
        lista_box.bind(minimum_height=lista_box.setter('height'))

        for i, bloco in enumerate(BLOCOS):
            btn = Button(text=f"{bloco} ►", size_hint_x=1, size_hint_y=None, height=58,
                         background_normal='', background_color=(0.1, 0.4, 0.8, 1),
                         color=(1,1,1,1), font_size="16sp")
            btn.bind(on_press=lambda x, b=bloco: self.tocar_audio(b))
            lista_box.add_widget(btn)

        scroll.add_widget(lista_box)
        self.layout_principal.add_widget(scroll)
        self.add_widget(self.layout_principal)

    def alternar_sininho(self, instance):
        self.notificacoes_ligadas = not self.notificacoes_ligadas
        if self.notificacoes_ligadas:
            self.btn_sininho.text = "🔔 LIGADAS"
            self.btn_sininho.background_color = (0.2, 0.8, 0.2, 1)
        else:
            self.btn_sininho.text = "🔕 DESLIGADAS"
            self.btn_sininho.background_color = (0.8, 0.2, 0.2, 1)

    def atualizar_relogio(self, dt):
        agora = datetime.datetime.now()
        meses = ["janeiro", "fevereiro", "março", "abril", "maio", "junho",
                 "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
        self.label_data.text = f"{agora.day} de {meses[agora.month-1]} de {agora.year} · {agora.hour:02d}:{agora.minute:02d}"

    def verificar_clique_duplo(self, instance):
        tempo_atual = time.time()
        if tempo_atual - self.ultimo_clique < 0.5:
            self.manager.current = 'senha'
            self.ultimo_clique = 0
        else:
            self.ultimo_clique = tempo_atual

    def tocar_audio(self, bloco):
        voz_arquivo = "Marina.mp3"
        
        pastas = [
            "/storage/emulated/0/Download/RadioDeep",
            "/storage/emulated/0/Download",
            "/sdcard/Download/RadioDeep"
        ]
        
        caminho_encontrado = None
        pasta_usada = ""
        for pasta in pastas:
            if os.path.exists(pasta):
                caminho = os.path.join(pasta, voz_arquivo)
                if os.path.exists(caminho):
                    caminho_encontrado = caminho
                    pasta_usada = pasta
                    break
        
        if caminho_encontrado:
            self.label_player.text = f"🔊 Procurando em: {pasta_usada}..."
            if self.som_atual:
                self.som_atual.stop()
            
            self.som_atual = SoundLoader.load(caminho_encontrado)
            if self.som_atual:
                self.som_atual.play()
                self.vis.iniciar_animacao()
                self.label_player.text = f"▶ TOCANDO: {bloco} ({voz_arquivo})"
            else:
                self.label_player.text = f"❌ Arquivo encontrado mas não conseguiu tocar!"
                self.vis.parar_animacao()
        else:
            self.vis.parar_animacao()
            self.label_player.text = f"⚠ {voz_arquivo} não encontrado! Coloque na pasta Download/RadioDeep/"


class TelaSenha(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        Window.bind(on_keyboard=self.ajustar_teclado)
        
        self.layout = BoxLayout(orientation='vertical', spacing=22, padding=[30, 80, 30, 80])

        self.titulo = Label(text="Área Restrita", font_size="32sp", 
                            color=(0.1, 0.4, 0.8, 1), bold=True, 
                            size_hint_y=None, height=50)
        self.subtitulo = Label(text="Digite a senha do criador:", 
                               color=(0,0,0,1), font_size="17sp", 
                               size_hint_y=None, height=35)

        self.senha_input = TextInput(
            password=True,
            multiline=False,
            size_hint_y=None,
            height=80,
            font_size="26sp",
            hint_text="Digite sua senha aqui...",
            padding=[20, 15]
        )

        self.label_erro = Label(text="", color=(1, 0, 0, 1), 
                                size_hint_y=None, height=35, font_size="15sp")

        self.btn_entrar = Button(text="Entrar", size_hint_y=None, height=60,
                                  background_normal='', 
                                  background_color=(0.1, 0.4, 0.8, 1),
                                  color=(1,1,1,1), font_size="17sp")
        self.btn_entrar.bind(on_press=self.verificar_senha)

        self.btn_voltar = Button(text="Voltar", size_hint_y=None, height=50,
                                  background_normal='', 
                                  background_color=(0.6, 0.6, 0.6, 1),
                                  color=(1,1,1,1), font_size="16sp")
        self.btn_voltar.bind(on_press=self.voltar)

        self.layout.add_widget(self.titulo)
        self.layout.add_widget(self.subtitulo)
        self.layout.add_widget(self.senha_input)
        self.layout.add_widget(self.label_erro)
        self.layout.add_widget(self.btn_entrar)
        self.layout.add_widget(self.btn_voltar)

        self.add_widget(self.layout)

    def ajustar_teclado(self, instance, key, scancode, codepoint, modifier):
        if key == 27:
            self.manager.current = 'ouvinte'
            return True
        return False

    def on_enter(self):
        Window.softinput_mode = 'pan'

    def verificar_senha(self, instance):
        if self.senha_input.text.strip() == "admin123":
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
        self.layout = BoxLayout(orientation='vertical', spacing=8, padding=[10, 10, 10, 10])

        header = BoxLayout(orientation='horizontal', size_hint_y=None, height=55)
        with header.canvas.before:
            Color(0.1, 0.2, 0.5, 1)
            self.rect_header = Rectangle(pos=header.pos, size=header.size)
        header.bind(pos=lambda obj, val: setattr(self.rect_header, 'pos', obj.pos))
        header.bind(size=lambda obj, val: setattr(self.rect_header, 'size', obj.size))
        header.add_widget(Label(text="Painel do Criador (Admin)", bold=True, color=(1,1,1,1), font_size="18sp"))
        self.layout.add_widget(header)

        notif_bar = BoxLayout(orientation='horizontal', size_hint_y=None, height=40)
        with notif_bar.canvas.before:
            Color(0.15, 0.15, 0.15, 1)
            self.rect_notif = Rectangle(pos=notif_bar.pos, size=notif_bar.size)
        notif_bar.bind(pos=lambda obj, val: setattr(self.rect_notif, 'pos', obj.pos))
        notif_bar.bind(size=lambda obj, val: setattr(self.rect_notif, 'size', obj.size))
        notif_bar.add_widget(Label(text="Notificações: DESLIGADAS", color=(1,1,1,1), font_size="15sp"))
        self.layout.add_widget(notif_bar)

        self.layout.add_widget(Label(text="Roteiro do Dia:", color=(0,0,0,1), size_hint_y=None, height=30, font_size="16sp"))

        self.roteiro_input = TextInput(
            hint_text="Cole seu roteiro aqui...",
            multiline=True,
            font_size=16,
            size_hint_y=1,
            padding=[15, 10]
        )
        self.layout.add_widget(self.roteiro_input)

        btn_salvar = Button(text="Salvar Roteiro", size_hint_y=None, height=50,
                            background_normal='', background_color=(0.1, 0.4, 0.8, 1),
                            color=(1,1,1,1), font_size="16sp")
        btn_salvar.bind(on_press=self.salvar_roteiro)
        self.layout.add_widget(btn_salvar)

        self.layout.add_widget(Label(text="Vozes TTS Configuradas: Marina, Pedro, Dr. Alberto, Júlia",
                                       color=(0,0,0,1), size_hint_y=None, height=30, font_size="14sp"))
        self.layout.add_widget(Label(text="Voz Clonada: Davi Carneiro (+)",
                                       color=(0,0,0,1), size_hint_y=None, height=30, font_size="14sp"))

        btn_sair = Button(text="Sair do Painel", size_hint_y=None, height=55,
                          background_normal='', background_color=(0.8, 0.2, 0.2, 1),
                          color=(1,1,1,1), font_size="16sp")
        btn_sair.bind(on_press=self.voltar)
        self.layout.add_widget(btn_sair)

        self.add_widget(self.layout)

    def salvar_roteiro(self, instance):
        texto = self.roteiro_input.text.strip()
        if texto:
            try:
                caminho = "/storage/emulated/0/Download/RadioDeep/roteiro_do_dia.txt"
                os.makedirs(os.path.dirname(caminho), exist_ok=True)
                with open(caminho, 'w', encoding='utf-8') as f:
                    f.write(texto)
                self.roteiro_input.text = "✅ Salvo em: Download/RadioDeep/"
                Clock.schedule_once(lambda dt: setattr(self.roteiro_input, 'text', ''), 3000/1000)
            except Exception as e:
                self.roteiro_input.text = f"❌ Erro: {str(e)}"
                Clock.schedule_once(lambda dt: setattr(self.roteiro_input, 'text', ''), 3000/1000)
        else:
            self.roteiro_input.hint_text = "⚠ Escreva algo antes de salvar..."

    def voltar(self, instance):
        self.manager.current = 'ouvinte'


class RadioApp(MDApp):
    def build(self):
        Builder.load_string(KV)
        sm = ScreenManager()
        sm.add_widget(TelaOuvinte(name='ouvinte'))
        sm.add_widget(TelaSenha(name='senha'))
        sm.add_widget(TelaCriador(name='criador'))
        return sm

if __name__ == '__main__':
    RadioApp().run()