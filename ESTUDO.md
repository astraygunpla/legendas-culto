# Tradução local em notebook Ryzen com 8 GB

## Decisão

Começar com [faster-whisper](https://github.com/SYSTRAN/faster-whisper) Base multilíngue em INT8 e um pacote de tradução direta do [Argos](https://github.com/argosopentech/argospm-index/blob/main/index.json). A combinação usa a CPU e mantém um único idioma de saída em memória. A instalação baixa os pesos separadamente. O programa usa CTranslate2 e SentencePiece para executar os modelos Argos diretamente, sem instalar o servidor LibreTranslate, PyTorch ou os componentes de divisão de frases do Argos.

| Opção | O que oferece | Situação |
|---|---|---|
| [Whisper Base](https://huggingface.co/Systran/faster-whisper-base) e [Small](https://huggingface.co/Systran/faster-whisper-small) | Reconhecimento de português. Pesos de aproximadamente 138 e 461 MiB, respectivamente | Ambos testados em CPU. O Base foi mais rápido nesta amostra |
| [Argos PT → EN e PT → ES](https://github.com/argosopentech/argospm-index/blob/main/index.json) | Downloads de 66 e 64 MiB. Tradução sem idioma intermediário | Testado nos dois idiomas. Opção padrão |
| [TranslateGemma](https://huggingface.co/collections/google/translategemma) | Família de pesos abertos com [licença Gemma](https://huggingface.co/google/translategemma-4b-it). As variantes [do Ollama](https://ollama.com/library/translategemma) ocupam 3,3 GB, 8,1 GB e 17 GB em disco | Integração opcional 4B via API local. Contrato testado com resposta simulada. Não executei os pesos. Os tamanhos em disco não determinam a RAM necessária |
| [OPUS-MT ROMANCE → EN](https://huggingface.co/Helsinki-NLP/opus-mt-ROMANCE-en) | O cartão informa Apache 2.0 e português brasileiro entre as entradas | Alternativa para inglês se a licença for um requisito prioritário. Não integrada |
| [M2M100 418M](https://huggingface.co/facebook/m2m100_418M) | Multilíngue com licença MIT no cartão do modelo | Candidato se forem necessários outros idiomas. Não integrado |

O código do [Argos Translate](https://github.com/argosopentech/argos-translate) e os pacotes de pesos têm licenças próprias. O README do pacote PT → EN 1.9 atribui o modelo OPUS original a Jörg Tiedemann e Santhosh Thottingal e informa CC BY 4.0 para a origem. O README do PT → ES 1.0 não declara uma licença. A [discussão do projeto](https://github.com/argosopentech/argos-translate/issues/533) registra essa lacuna. O ZIP inclui os scripts e não redistribui esses pesos. Não trate todas as opções da tabela como software sob licença permissiva.

## Teste realizado

Máquina de referência com processador M2 Pro, quatro threads de CPU, sem aceleração gráfica, sem modelos de fala ou tradução da Apple. O arquivo de teste foi a gravação sintética do ensaio anterior, com 9,2 segundos e três frases em português brasileiro. Os números não são uma previsão para o Ryzen.

| Medida | Resultado nesta máquina |
|---|---|
| Tradução Argos de cinco frases curtas repetidas duas vezes após aquecimento | Mediana de 60 ms em inglês e 63 ms em espanhol |
| Transcrição e tradução em inglês por blocos, modelos aquecidos | Fator de tempo real de 0,13 com Base e 0,38 com Small |
| Simulação de entrada em tempo real a 48 kHz, Base e inglês | Primeira legenda em 2,50 s, segunda em 6,95 s e terceira em 9,56 s a partir do início |

O primeiro bloco acumulou 2,10 s de áudio, levou 0,37 s para transcrever e 0,03 s para traduzir. A medição termina quando o programa envia a legenda ao painel. Não inclui o atraso físico da projeção. O teste curto não mede a estabilidade durante um culto inteiro.

O inglês reconheceu o sentido de “amar o nosso próximo” como “loving our neighbor”. O espanhol gerou “amar nuestro próximo”, onde seria mais natural “amar a nuestro prójimo”. O Argos também mudou uma bênção para uma afirmação em uma das saídas em espanhol. Peça a alguém fluente para revisar os exemplos antes de selecionar o modelo. Evite usar legendas automáticas como texto oficial de versículos.

Foram verificados o download das 29 dependências compatíveis com Python 3.12 para Windows x64, a instalação local dos modelos e os testes do painel, inclusive ocultar e limpar. A execução foi em macOS. A mesa, o datashow, o microfone físico, a memória do Ryzen e os atalhos em dois monitores Windows ainda precisam de ensaio.
