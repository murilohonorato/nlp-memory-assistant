# NLP Memory Assistant

## Objetivo
Assistente conversacional com memória persistente usando Groq LLM e FAISS.

## Arquitetura

```
backend/
├── app.py              # FastAPI endpoints
├── llm/
│   ├── llm_manager.py  # Integração com Groq
│   └── prompts.py      # Templates de prompts
├── memory/
│   ├── memory_store.py # FAISS + JSON storage
│   └── memory_manager.py # Gerenciamento dinâmico
├── utils/
│   └── config.py       # Configurações
└── data/
    └── memories.json   # Memórias persistidas

frontend/
└── app.py              # Interface Streamlit
```

## Funcionalidades

- 🧠 **Memória Semântica**: Busca por similaridade com FAISS
- 🤖 **LLM Contextual**: Respostas usando Groq com memórias como contexto
- 💾 **Memória Dinâmica**: Decide automaticamente quando salvar novas memórias
- 📊 **Debug Panel**: Visualização das memórias usadas e salvas
- 💬 **Chat History**: Histórico de conversas na sessão

## Como rodar

### 1. Configurar ambiente

```bash
cd nlp-memory-assistant-main

# Criar virtualenv
python -m venv .venv

# Ativar (Windows)
.venv\Scripts\activate

# Ativar (Linux/Mac)
source .venv/bin/activate
```

### 2. Instalar dependências

```bash
pip install -r requirements.txt
```

### 3. Configurar variáveis de ambiente

Criar arquivo `.env` na raiz do projeto:

```
GROQ_API_KEY=sua_chave_aqui
```

### 4. Iniciar backend

```bash
uvicorn backend.app:app --reload
```

### 5. Iniciar frontend (em outro terminal)

```bash
streamlit run frontend/app.py
```

### 6. Acessar

- **Frontend**: http://localhost:8501
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## API Endpoints

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/health` | Health check |
| POST | `/chat` | Enviar mensagem |
| GET | `/memories` | Listar memórias |
| POST | `/memories` | Adicionar memória |
| DELETE | `/memories/{id}` | Deletar memória |
| DELETE | `/memories` | Limpar todas |

## Tecnologias

- **Backend**: FastAPI, Groq, FAISS, Sentence-Transformers
- **Frontend**: Streamlit
- **LLM**: Llama 3.3 70B (via Groq)
- **Embeddings**: all-MiniLM-L6-v2
