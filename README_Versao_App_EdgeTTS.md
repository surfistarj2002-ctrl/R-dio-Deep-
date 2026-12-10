📻 Rádio Deep — Notícias e Vozes Personalizadas
 
Bem-vindo ao projeto Rádio Deep! Aqui você encontra duas versões:
 
🎧 Versão MP3 – Roteiro e Áudio
 
A versão original da Rádio Deep: roteiro completo gravado em áudio e distribuído via WhatsApp. Cada edição traz notícias, análises e vozes narradas.
 
📱 Versão Aplicativo
 
A evolução do projeto — um app completo com transmissão automática, vozes personalizadas e seções especiais.
 
Feito com 💛 por Davi Carneiro — Rio de Janeiro, Brasil
 
 
 
📋 Documentação Técnica
 
App Android (Kivy/AnvPy) que reproduz um noticiário completo em áudio, com blocos de notícias nacionais e internacionais narrados por locutores virtuais gerados via Edge TTS.
 
Estrutura
 
- 19 blocos de notícias (Brasil por região, mundo, astronomia, clima, esportes, finanças) com 5 locutores virtuais (Marina, Pedro, Dr. Alberto, Júlia e Davi Carneiro) via Edge TTS.
​
- Bloco da Júlia: os segmentos Clima, Tempo e Viralizou ficam sob a narração da Júlia.
​
- Busca os MP3s em várias pastas (/storage/emulated/0/Download/RadioDeep, pasta privada do app etc.) e monta playlists por bloco.
​
- Área do Criador: editor de roteiro, geração de áudios em lote com Edge TTS usando tags [[BLOCO:ID]], gerenciador de vozes, seletor de arquivos, horários de atualização (08:00 · 13:00 · 18:00).
​
- Extras: visualizador de barras animado, sino de notificações, relógio, botão "Panorama Financeiro com Davi Carneiro" que gera a voz sob demanda.
 
Como usar
 
Dependências necessárias:
kivy
edge-tts
 
Coloque o arquivo main.py no seu projeto e execute. Os arquivos de áudio (.mp3) devem ficar na pasta: /storage/emulated/0/Download/RadioDeep
 
Para gerar os áudios automaticamente, cole o roteiro na Área do Criador usando as tags [[BLOCO:ID]] antes de cada seção e toque em "Gerar Áudios dos Blocos" — é preciso estar conectado à internet.
 
Observações
 
- Área do Criador: atualmente, para praticidade, é possível acessar sem senha.
​
- A voz do Panorama Financeiro com Davi Carneiro é gerada na hora pelo botão via Edge TTS. Se quiser que fique permanente, coloque o arquivo Davi.mp3 na pasta de áudios.
​
- Sempre que possível, atualize elementos da interface principal usando Clock.schedule_once quando estiver trabalhando com processos em segundo plano, para manter tudo estável.
 
Licença
 
Uso livre para fins de estudo e projeto pessoal. 🙏💛📻
