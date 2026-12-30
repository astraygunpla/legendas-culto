# Legendas do Culto

Protótipo para Windows x64 que recebe áudio da mesa de som, transcreve a fala em português brasileiro e projeta legendas em inglês ou espanhol. O painel do operador e a janela do datashow são separados.

## Instalação no Windows x64

1. [Baixe o instalador .exe da versão 0.1.0](https://github.com/astraygunpla/legendas-culto/releases/download/v0.1.0/Legendas-do-Culto-0.1.0-Windows-x64.exe). Abra o arquivo e siga o assistente. O instalador inclui o Python e as bibliotecas.
2. Abra **Legendas do Culto** pelo menu Iniciar com internet. Na primeira vez, aguarde o download de Whisper Base e Argos em inglês e espanhol (cerca de 270 MB). Depois, esses modelos funcionam offline.
3. Selecione o idioma e clique em **Testar tradução**. Para ensaiar com a mesa de som, escolha a entrada e clique em **Iniciar ao vivo**.
4. Use **Win + P → Estender**, abra **Projeção**, arraste a janela para o datashow e pressione **F11**.

## Instalação pelo código-fonte

1. [Baixe o projeto em ZIP](https://github.com/astraygunpla/legendas-culto/archive/refs/heads/main.zip) e extraia a pasta.
2. Instale o Python 3.12 x64 com o launcher e o Tcl/Tk. Com internet, abra `Instalar.cmd` para baixar as dependências e os modelos.
3. Conecte a mesa e abra `Legendas.cmd`. Comece com Whisper Base e Argos. Use **Testar tradução** para conferir o idioma, depois **Iniciar ao vivo** para testar o áudio.
4. Use **Win + P → Estender**, abra **Projeção**, arraste a janela para o datashow e pressione **F11**.

O modo padrão processa a fala e a tradução localmente na CPU. TranslateGemma 4B via Ollama é opcional. Antes de usar no culto, valide o atraso, os termos bíblicos e os atalhos no notebook com o projetor conectado.

[Guia de instalação e operação](LEIA-ME.md) · [Comparação dos modelos e limitações dos testes](ESTUDO.md)
