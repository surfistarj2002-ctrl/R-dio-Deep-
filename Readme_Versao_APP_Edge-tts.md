📻 Rádio Deep

Notícias pelo mundo, em formato de rádio.

A Rádio Deep é um aplicativo para Android que toca apenas o noticiário da própria rádio: uma edição completa, narrada por locutores com vozes sintéticas, dividida em blocos por região e assunto. O ouvinte toca em um botão e o programa segue sozinho, bloco a bloco, até a despedida.

Feito em Python + Kivy, para rodar no AnvPy.

✨ Funcionalidades

• Reprodução contínua: toque em um bloco e o programa segue pelos próximos até o fim.
• Tocar tudo: botão azul que começa o programa do início, ao lado do botão Parar (vermelho).
• Abertura embutida: a abertura de Marina e Pedro toca no começo do botão 01 Brasil Sudeste.
• Visualizador de áudio: palitos travados no chão, azul neon e laranja fosforescente, que sobem e descem durante a reprodução.
• Dia da semana colorido: cada dia tem uma cor de fundo, com letra branca.
• Data e hora sempre visíveis no topo.
• Bloco em destaque: o botão que está tocando fica laranja e a lista acompanha.
• Área do Criador: cola o roteiro, gera os áudios, ajusta as vozes e liga ou desliga os horários.

🎙️ Locutores

Locutor	Papel
Marina	Âncora: abertura, notícias e despedida
Pedro	Âncora: abertura, notícias, esportes e despedida
Dr. Alberto	Astronomia
Júlia	Clima e "O que viralizou"
Davi Carneiro	Panorama Financeiro

As vozes são geradas com o Edge TTS. Tom e velocidade de cada locutor podem ser ajustados no app, com botão de teste.

🗂️ Blocos do programa

1. Brasil Sudeste (com a abertura)
2. Brasil Sul
3. Brasil Centro-Oeste
4. Brasil Nordeste
5. Brasil Norte
6. América do Norte
7. América Central e Sul
8. Europa
9. África
10. Oriente Médio
11. Ásia
12. Rússia e Ucrânia
13. China
14. Astronomia com Dr. Alberto
15. Júlia: Clima e Viralizou
16. Esportes com Pedro
17. Panorama Financeiro com Davi Carneiro (seguido das despedidas de Marina e Pedro)

📱 Como usar

1. Coloque os arquivos MP3 da edição na pasta Download/RadioDeep do celular (ou gere pelo app, veja abaixo).
2. Abra o app e toque em Tocar tudo ou em qualquer bloco.
3. Use Parar para interromper.

Se algum MP3 não existir, o app pula o bloco e avisa no final quais ficaram sem áudio.

🛠️ Área do Criador

Acessada pelo botão Área do Criador, com senha. A senha inicial é admin123; troque na primeira vez que entrar, em Mudar senha.

• Roteiro do dia: cole o texto completo e salve.
• Gerar áudios dos blocos: cria os MP3 de todos os blocos com o Edge TTS (precisa de internet).
• Configurar vozes: tom e velocidade de cada locutor, com botão de teste.
• Atualizar roteiro: copia um arquivo (.txt ou áudio) para a pasta da rádio.
• Horários de atualização: 08:00, 13:00 e 18:00, cada um com liga/desliga.
• Mudar senha: troca a senha de acesso direto no app, pedindo a senha atual e a nova duas vezes.

Formato do roteiro

Cada bloco começa com uma tag em linha própria, seguida do texto:

[[BLOCO:ABERTURA_MARINA]]
Bom dia, ouvintes da Rádio Deep...

[[BLOCO:ABERTURA_PEDRO]]
Bom dia, Marina...

[[BLOCO:BRASIL_SUDESTE]]
Texto da notícia...

Tags reconhecidas:

ABERTURA_MARINA, ABERTURA_PEDRO, BRASIL_SUDESTE, BRASIL_SUL, BRASIL_CENTRO_OESTE, BRASIL_NORDESTE, BRASIL_NORTE, AMERICA_NORTE, AMERICA_CENTRAL_SUL, EUROPA, AFRICA, ORIENTE_MEDIO, ASIA, RUSSIA_UCRANIA, CHINA, ASTRONOMIA_ALBERTO, CLIMA_JULIA, VIRALIZOU_JULIA, ESPORTES_PEDRO, CHAMADA_PANORAMA, PANORAMA_FINANCEIRO_DAVI, DESPEDIDA_MARINA, DESPEDIDA_PEDRO

⚙️ Requisitos

• Android com o AnvPy instalado
• Python 3 e Kivy
• edge-tts (pip install edge-tts), só para gerar áudios e testar vozes
• Internet apenas na geração dos áudios; para ouvir, basta ter os MP3 no aparelho
• Permissão de acesso a arquivos para ler e gravar em Download/RadioDeep

📁 Estrutura

.
├── main.py       # o aplicativo (interface, player e Área do Criador)
└── README.md

Os arquivos de áudio e o roteiro ficam fora do repositório, na pasta Download/RadioDeep do celular.

📝 Observações

• O visualizador de luzes é uma simulação que acompanha o tempo do áudio; ele não lê as frequências reais do som.
• Os horários 08:00, 13:00 e 18:00 ficam salvos, mas ainda não disparam nenhuma atualização automática.
• Se a geração falhar para algum locutor, o app mostra o motivo na lista de falhas ao final.
• A senha inicial (admin123) está no código. Troque-a em Mudar senha na primeira vez que entrar. A senha nova fica salva em config_radio.json no aparelho, sem criptografia.

📄 Licença

Defina aqui a licença do projeto (por exemplo, MIT) ou deixe como "Todos os direitos reservados".
