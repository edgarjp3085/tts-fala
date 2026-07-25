# TTS Fala 🔊

Aplicativo web que transforma **texto em fala** com voz natural — **grátis**, **100% offline**, **sem API de terceiros** e **sem limite de caracteres**.

- **Motor:** [Piper TTS](https://github.com/rhasspy/piper) — rede neural que roda localmente na sua máquina.
- **Vozes:** português do Brasil (`faber`, `edresson`), neurais e naturais.
- **Fallback:** se o Piper não estiver instalado, usa as vozes do Windows (SAPI5) via `pyttsx3`.
- **Privacidade:** nada sai do seu computador — nenhum texto é enviado para a nuvem.

## Como usar

```bash
# 1. Instalar dependências Python
pip install -r requirements.txt

# 2. Baixar o motor Piper + vozes PT-BR (só na primeira vez, ~130 MB)
python setup_piper.py

# 3. Rodar o app
python app.py
```

Abra **http://127.0.0.1:5000** no navegador, cole seu texto, escolha a voz e a velocidade, e clique em **Gerar áudio**. Dá para ouvir na hora e baixar o `.wav`.

## Estrutura

```
ttsfala/
├── app.py             # servidor Flask + síntese de voz
├── setup_piper.py     # baixa o motor Piper e as vozes PT-BR
├── requirements.txt
├── templates/
│   └── index.html     # interface web
├── piper/             # binário do Piper (criado pelo setup)
└── voices/            # modelos de voz .onnx (criado pelo setup)
```

## Por que não tem limite de caracteres?

Porque a síntese acontece localmente, sem cotas de API. Você pode colar um livro inteiro — o Piper processa frase por frase. No teste, 4.300 caracteres geraram ~4 minutos de áudio em poucos segundos.

## Adicionar mais vozes

Veja o catálogo em https://huggingface.co/rhasspy/piper-voices e coloque os arquivos `.onnx` e `.onnx.json` na pasta `voices/`. Eles aparecem automaticamente no seletor de vozes.
