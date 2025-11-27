# Preditor de Acidentes API (FastAPI)

Esta pasta contém a estrutura de uma API REST para o projeto "Preditor de Acidentes", implementada com o framework **FastAPI**.

## Estrutura

- `app/main.py`: Arquivo principal com a definição da aplicação FastAPI e todos os endpoints.
- `app/models/schemas.py`: Contém os modelos de dados (schemas) Pydantic para validação de entrada e saída.
- `app/core/prediction.py`: Lógica de negócio para a predição de acidentes.
- `app/core/routing.py`: Lógica de negócio para o cálculo de rotas.
- `requirements.txt`: Dependências necessárias para rodar a API.

## Como Usar

1.  **Instale as dependências:**
    ```bash
    pip install -r requirements.txt
    ```

2.  **Copie os arquivos de dados:**
    Você deve copiar os arquivos `preditor.pkl`, `label_encoder_mappings.json` e `datatran_consolidado.json` para a pasta `app/data/`.

3.  **Execute a API:**
    ```bash
    uvicorn app.main:app --reload
    ```

4.  **Acesse a documentação:**
    Abra seu navegador e acesse `http://127.0.0.1:8000/docs` para ver a documentação interativa (Swagger UI) e testar os endpoints.

## Endpoints Principais

| Endpoint | Método | Descrição |
|----------|--------|-----------|
| `/api/predict` | POST | Predição de acidentes |
| `/api/geocode` | POST | Geocodificação de cidades |
| `/api/routes` | POST | Cálculo de rotas alternativas |
| `/api/chat` | POST | Chatbot (requer Ollama) |
