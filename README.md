# Legendas do Culto

Protótipo para Windows x64 que recebe áudio da mesa de som, transcreve a fala em português brasileiro e projeta legendas em inglês ou espanhol. O painel do operador e a janela do datashow são separados.

## Primeiro ensaio

1. [Baixe o projeto em ZIP](https://github.com/astraygunpla/legendas-culto/archive/refs/heads/main.zip) e extraia a pasta.
2. Instale o Python 3.12 x64 com o launcher e o Tcl/Tk. Com internet, abra `Instalar.cmd` para baixar as dependências e os modelos.
3. Conecte a mesa e abra `Legendas.cmd`. Comece com Whisper Base e Argos. Use **Testar tradução** para conferir o idioma, depois **Iniciar ao vivo** para testar o áudio.
4. Use **Win + P → Estender**, abra **Projeção**, arraste a janela para o datashow e pressione **F11**.

O modo padrão processa a fala e a tradução localmente na CPU. TranslateGemma 4B via Ollama é opcional. Antes de usar no culto, valide o atraso, os termos bíblicos e os atalhos no notebook com o projetor conectado.

[Guia de instalação e operação](LEIA-ME.md) · [Comparação dos modelos e limitações dos testes](ESTUDO.md)
