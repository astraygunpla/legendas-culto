# Legendas do Culto para Windows

Protótipo para Windows 10 ou 11 x64. Recomendo começar com Whisper Base e Argos no notebook Ryzen de 8 GB. A captura, a transcrição e a tradução funcionam na CPU. O aplicativo não salva o áudio nem o texto do microfone. O painel oferece inglês ou espanhol, um idioma de cada vez.

## Instalação com o executável

Use o instalador da [versão 0.1.0](https://github.com/astraygunpla/legendas-culto/releases/tag/v0.1.0) no Windows 10 (1809 ou posterior) ou 11 x64. Reserve 2 GB livres. O aplicativo é instalado para o usuário atual e inclui o Python. Abra **Legendas do Culto** no menu Iniciar. A primeira abertura requer internet para obter os modelos do Hugging Face e do Argos. Mantenha o aplicativo aberto até aparecer o painel.

Na instalação pelo executável, comece no passo 4 abaixo abrindo o aplicativo pelo menu Iniciar. Os arquivos dos modelos ficam em `%LOCALAPPDATA%\Legendas do Culto\modelos`. A desinstalação mantém essa pasta para uma reinstalação. Os scripts de comparação e a instalação do Whisper Small são opções para quem usa o código-fonte.

## Instalação pelo código-fonte e ensaio

1. Extraia a pasta do ZIP em Documentos. Evite executar de dentro do ZIP.
2. Instale o [Python 3.12 de 64 bits](https://www.python.org/downloads/release/python-31210/) com o launcher py e Tcl/Tk. O [CTranslate2](https://opennmt.net/CTranslate2/installation.html) também precisa do [Visual C++ Redistributable x64](https://aka.ms/vs/17/release/vc_redist.x64.exe). Instale-o se faltar no Windows.
3. Com internet, abra **Instalar.cmd**. O instalador cria um ambiente Python só nesta pasta. Baixa aproximadamente 410 MiB de dependências e modelos na primeira instalação. Reserve 2 GB livres. Se um download falhar, confirme a conexão e execute novamente.
4. Conecte a mesa ou interface USB e abra **Legendas.cmd**. Escolha **base**, **Argos** e o idioma. Clique em **Testar tradução**. O teste usa uma frase escrita e não avalia o microfone. Se o dispositivo não aparecer, reabra o programa depois de conectá-lo.
5. Use **Win + P → Estender**. Clique em **Projeção**, arraste a janela preta para o datashow e pressione **F11** nessa janela. **Esc** sai da tela cheia. Apenas a tradução aparece no projetor. A janela ocupa a tela e não é uma sobreposição para slides.
6. Envie apenas os microfones de fala para uma saída auxiliar da mesa. Use uma entrada mono ou uma mixagem com voz no primeiro canal. Prefira a entrada WASAPI se disponível. Confira a permissão de microfone para aplicativos de área de trabalho nas configurações de privacidade do Windows.
7. Clique em **Iniciar ao vivo**. Fale por alguns minutos com o programa de slides em execução. Teste também sem internet. A janela do operador exibe a transcrição e os tempos de cálculo. Eles excluem a espera pela pausa na fala.
8. **F8** oculta ou mostra o texto quando uma das janelas está em foco. O microfone continua ativo. Use **Parar** para conversas privadas e durante a música. A legenda apaga após dez segundos sem novas traduções.

## Avaliação no notebook

Arraste um áudio de ensaio em português para **Comparar.cmd**. Ele mostra exemplos, mede a tradução de dez trechos depois de um aquecimento e testa a gravação inteira e em blocos. Use uma gravação autorizada de cinco minutos com velocidades diferentes, termos religiosos, nomes e referências. Confira especialmente negações e números.

O fator de tempo real é a soma do tempo de cálculo dos blocos dividida pela duração da gravação. Se superar 1, o programa não acompanha a fala. Procure ficar abaixo de 0,5 para ter margem com os slides abertos. Se o computador atrasar, o painel sinaliza a perda e descarta blocos antigos para não acumular uma fila. Essa é uma limitação importante em fala contínua.

O programa procura pausas de 200 ms depois de 1,5 s de áudio. Ao chegar a 5 s, faz um corte mesmo sem pausa. Uma palavra pode ficar dividida. A qualidade depende do ruído, da dicção e do nível da mesa.

### Comparação opcional

Os comandos abaixo são para o Prompt de Comando, dentro da pasta extraída. Substitua ensaio.wav pela sua gravação. O Whisper Small é opcional. Feche o painel durante a instalação e a comparação.

```bat
Comparar.cmd "ensaio.wav"
Comparar.cmd "ensaio.wav" --es
.venv\Scripts\python.exe -X utf8 preparar.py small
Comparar.cmd "ensaio.wav" --small
```

Para experimentar o TranslateGemma, confira os [termos da Gemma](https://gemma.ai/resources/terms/), instale o [Ollama para Windows](https://docs.ollama.com/windows) e baixe apenas a variante 4B. Ela é opcional. O aplicativo envia só trechos de texto ao Ollama local em 127.0.0.1 na porta 11434.

```bat
ollama pull translategemma:4b
Comparar.cmd "ensaio.wav" --gemma
Comparar.cmd "ensaio.wav" --gemma --es
```

Escolha TranslateGemma 4B no painel apenas se a qualidade e o tempo no notebook justificarem a troca. Com 8 GB, acompanhe o uso da memória no Gerenciador de Tarefas. Feche o Ollama se for usar o Argos.

Consulte [o estudo e os resultados](ESTUDO.md) antes de usar em público.
