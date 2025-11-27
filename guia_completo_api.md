# Guia Completo: Transformando Interface e Rotas em API

**Autor**: Manus AI  
**Data**: 25 de Novembro de 2025

---

## Introdução

Este guia foi criado para ajudá-lo a transformar a sua aplicação **preditor_ofc**, que atualmente utiliza Streamlit como interface, em uma arquitetura baseada em API REST utilizando FastAPI. A transformação permitirá que a lógica de negócio seja desacoplada da interface do usuário, tornando a aplicação mais escalável, flexível e permitindo que outros sistemas consumam os seus serviços.

O projeto atual possui as seguintes funcionalidades principais:

- **Predição de Acidentes**: Utiliza um modelo de Machine Learning para prever a quantidade de acidentes com base em diversos parâmetros.
- **Calculadora de Rotas**: Calcula rotas alternativas entre duas cidades utilizando APIs externas (Nominatim e OSRM).
- **Chatbot**: Integração com Ollama para análise de dados através de perguntas em linguagem natural.

## Análise da Estrutura Atual

### Arquitetura Existente

A aplicação atual está estruturada da seguinte forma:

```
preditor_ofc/
├── core/                          # Lógica core (autenticação, chatbot)
│   ├── auth.py
│   └── chatbot.py
├── data/                          # Dados diversos
├── pages/                         # Páginas Streamlit
│   ├── interface.py              # Interface principal de predição
│   └── rotas.py                  # Calculadora de rotas
├── login.py                       # Ponto de entrada (login)
├── preditor.pkl                   # Modelo ML treinado
├── label_encoder_mappings.json   # Mapeamentos para encoding
├── datatran_consolidado.json     # Dados consolidados
├── uf_municipio_map.json         # Mapa UF/Município
└── requirements.txt               # Dependências
```

### Funcionalidades Identificadas

#### 1. Predição de Acidentes (`pages/interface.py`)

Esta funcionalidade recebe os seguintes parâmetros de entrada:

- **UF**: Estado brasileiro (ex: PE, SP, RJ)
- **Município**: Nome da cidade
- **Tipo de Acidente**: Categoria do acidente
- **Condição Meteorológica**: Condições climáticas no momento
- **Hora Média**: Hora do dia (0-23)
- **Data**: Data do acidente

O processamento envolve a codificação dos valores categóricos utilizando os mapeamentos armazenados em `label_encoder_mappings.json`, seguido pela predição utilizando o modelo carregado de `preditor.pkl`. O resultado é a quantidade prevista de acidentes.

#### 2. Calculadora de Rotas (`pages/rotas.py`)

Esta funcionalidade possui dois componentes principais:

**Geocodificação**: Converte o nome de uma cidade em coordenadas geográficas (latitude e longitude) utilizando a API Nominatim do OpenStreetMap. A função `geocodificar_cidade()` realiza uma requisição HTTP para o serviço Nominatim e retorna as coordenadas.

**Cálculo de Rotas**: Utiliza a API OSRM (OpenStreetMap Routing Machine) para calcular até três rotas alternativas entre dois pontos. A função `calcular_rota()` primeiro geocodifica as cidades de origem e destino, depois consulta o serviço OSRM para obter as rotas. Para cada rota, são retornadas as coordenadas do trajeto, a distância em quilômetros e a duração estimada em minutos.

#### 3. Chatbot com Ollama (`pages/interface.py`)

Integração com o modelo de linguagem Ollama para análise de dados. O usuário faz uma pergunta sobre os dados de acidentes e o sistema gera e executa código Pandas dinamicamente para responder à pergunta.

### APIs Externas Utilizadas

| API | Propósito | URL | Limitações |
|-----|-----------|-----|------------|
| Nominatim | Geocodificação de endereços | https://nominatim.openstreetmap.org | Rate limit: 1 req/segundo |
| OSRM | Cálculo de rotas | https://routing.openstreetmap.de | Serviço público, pode ter instabilidade |

---

## Transformação para API com FastAPI

### Por que FastAPI?

FastAPI é um framework web moderno e de alta performance para construção de APIs com Python. Suas principais vantagens incluem:

- **Alta Performance**: Comparável a NodeJS e Go, sendo um dos frameworks Python mais rápidos disponíveis.
- **Fácil de Usar**: Sintaxe intuitiva baseada em type hints do Python, reduzindo significativamente o tempo de desenvolvimento.
- **Documentação Automática**: Gera automaticamente documentação interativa (Swagger UI e ReDoc) a partir do código.
- **Validação de Dados**: Utiliza Pydantic para validação automática de dados de entrada e saída, reduzindo bugs e melhorando a segurança.
- **Suporte Assíncrono**: Suporte nativo para operações assíncronas, permitindo melhor performance em operações I/O.

### Estrutura Proposta para a API

A nova estrutura da API seguirá as melhores práticas de organização de projetos Python:

```
preditor_api/
├── app/
│   ├── __init__.py
│   ├── main.py                    # Arquivo principal com endpoints
│   ├── core/                      # Lógica de negócio
│   │   ├── __init__.py
│   │   ├── prediction.py          # Lógica de predição
│   │   ├── routing.py             # Lógica de rotas
│   │   └── chatbot.py             # Lógica do chatbot
│   ├── models/                    # Modelos Pydantic
│   │   ├── __init__.py
│   │   └── schemas.py             # Schemas de validação
│   ├── api/                       # Rotas da API
│   │   ├── __init__.py
│   │   ├── predict.py             # Endpoints de predição
│   │   └── routes.py              # Endpoints de rotas
│   ├── data/                      # Arquivos de dados
│   │   ├── preditor.pkl
│   │   ├── label_encoder_mappings.json
│   │   └── datatran_consolidado.json
│   └── config.py                  # Configurações da aplicação
├── tests/                         # Testes unitários
│   └── __init__.py
├── requirements.txt               # Dependências
├── .env.example                   # Exemplo de variáveis de ambiente
├── .gitignore                     # Arquivos a serem ignorados pelo Git
└── README.md                      # Documentação da API
```

### Passo 1: Instalação de Dependências

Primeiro, você precisa adicionar as dependências necessárias ao seu projeto. Crie ou atualize o arquivo `requirements.txt`:

```txt
fastapi==0.104.1
uvicorn[standard]==0.24.0
pydantic==2.5.0
pandas==2.1.3
scikit-learn==1.3.2
requests==2.31.0
python-dotenv==1.0.0
```

Instale as dependências com o comando:

```bash
pip install -r requirements.txt
```

### Passo 2: Definindo os Modelos de Dados (Schemas)

Os modelos Pydantic garantem que os dados recebidos e enviados pela API estejam no formato correto. Crie o arquivo `app/models/schemas.py`:

```python
# app/models/schemas.py
from pydantic import BaseModel, Field, validator
from typing import List, Optional
from datetime import date

class PredictionInput(BaseModel):
    """Modelo de entrada para predição de acidentes"""
    uf: str = Field(..., description="Sigla do estado (ex: PE, SP)")
    municipio: str = Field(..., description="Nome do município")
    tipo_acidente: str = Field(..., description="Tipo de acidente")
    condicao_metereologica: str = Field(..., description="Condição meteorológica")
    hora_media: int = Field(..., ge=0, le=23, description="Hora do dia (0-23)")
    data: date = Field(..., description="Data do acidente")
    
    @validator('uf')
    def validate_uf(cls, v):
        if len(v) != 2:
            raise ValueError('UF deve ter exatamente 2 caracteres')
        return v.upper()

class PredictionOutput(BaseModel):
    """Modelo de saída para predição de acidentes"""
    prediction: float = Field(..., description="Quantidade prevista de acidentes")
    status: str = Field(default="success", description="Status da operação")

class GeocodeInput(BaseModel):
    """Modelo de entrada para geocodificação"""
    cidade: str = Field(..., description="Nome da cidade")
    uf: str = Field(..., description="Sigla do estado")

class GeocodeOutput(BaseModel):
    """Modelo de saída para geocodificação"""
    lat: float = Field(..., description="Latitude")
    lon: float = Field(..., description="Longitude")
    cidade: str = Field(..., description="Cidade geocodificada")

class RouteInput(BaseModel):
    """Modelo de entrada para cálculo de rotas"""
    origem_uf: str = Field(..., description="UF de origem")
    origem_municipio: str = Field(..., description="Município de origem")
    destino_uf: str = Field(..., description="UF de destino")
    destino_municipio: str = Field(..., description="Município de destino")

class RouteDetail(BaseModel):
    """Detalhes de uma rota individual"""
    indice: int = Field(..., description="Índice da rota")
    coords: List[List[float]] = Field(..., description="Lista de coordenadas [lat, lon]")
    distancia: float = Field(..., description="Distância em quilômetros")
    duracao: float = Field(..., description="Duração em minutos")

class RouteOutput(BaseModel):
    """Modelo de saída para cálculo de rotas"""
    rotas: List[RouteDetail] = Field(..., description="Lista de rotas alternativas")
    origem_coords: dict = Field(..., description="Coordenadas de origem")
    destino_coords: dict = Field(..., description="Coordenadas de destino")
    status: str = Field(default="success", description="Status da operação")

class ChatInput(BaseModel):
    """Modelo de entrada para o chatbot"""
    question: str = Field(..., description="Pergunta sobre os dados de acidentes")

class ChatOutput(BaseModel):
    """Modelo de saída para o chatbot"""
    response: str = Field(..., description="Resposta do chatbot")
    status: str = Field(default="success", description="Status da operação")

class ErrorResponse(BaseModel):
    """Modelo de resposta para erros"""
    detail: str = Field(..., description="Descrição do erro")
    status: str = Field(default="error", description="Status da operação")
```

### Passo 3: Implementando a Lógica de Negócio

Agora vamos refatorar a lógica existente para serviços reutilizáveis. Crie o arquivo `app/core/prediction.py`:

```python
# app/core/prediction.py
import pickle
import json
import pandas as pd
from datetime import datetime
from pathlib import Path

class PredictionService:
    """Serviço para predição de acidentes"""
    
    def __init__(self):
        self.model = None
        self.label_encoder_mappings = None
        self.load_model_and_mappings()
    
    def load_model_and_mappings(self):
        """Carrega o modelo e os mapeamentos"""
        try:
            # Ajuste o caminho conforme necessário
            with open("app/data/preditor.pkl", "rb") as f:
                self.model = pickle.load(f)
            
            with open("app/data/label_encoder_mappings.json", "r") as f:
                self.label_encoder_mappings = json.load(f)
                
        except FileNotFoundError as e:
            raise Exception(f"Arquivo não encontrado: {e}")
        except Exception as e:
            raise Exception(f"Erro ao carregar modelo: {e}")
    
    def encode_input(self, feature: str, value: str) -> int:
        """Codifica um valor categórico"""
        if feature in self.label_encoder_mappings:
            try:
                return self.label_encoder_mappings[feature].index(value)
            except ValueError:
                # Retorna 0 como padrão se o valor não for encontrado
                return 0
        return value
    
    def predict(self, data: dict) -> float:
        """Realiza a predição de acidentes"""
        try:
            # Codificar os inputs
            uf_encoded = self.encode_input("uf", data["uf"])
            municipio_encoded = self.encode_input("municipio", data["municipio"])
            tipo_acidente_encoded = self.encode_input("tipo_acidente", data["tipo_acidente"])
            condicao_metereologica_encoded = self.encode_input(
                "condicao_metereologica", data["condicao_metereologica"]
            )
            
            # Processar a data
            data_obj = data["data"]
            dia_semana_num = data_obj.weekday()
            mes = data_obj.month
            ano = data_obj.year
            dia_do_ano = data_obj.timetuple().tm_yday
            dia_do_mes = data_obj.day
            
            # Criar DataFrame com os inputs
            input_df = pd.DataFrame([[
                uf_encoded, municipio_encoded, tipo_acidente_encoded,
                condicao_metereologica_encoded, data["hora_media"],
                dia_semana_num, mes, ano, dia_do_ano, dia_do_mes
            ]], columns=[
                "uf", "municipio", "tipo_acidente", "condicao_metereologica",
                "hora_media", "dia_semana_num", "mes", "ano", "dia_do_ano", "dia_do_mes"
            ])
            
            # Fazer a predição
            prediction = self.model.predict(input_df)[0]
            return float(prediction)
            
        except Exception as e:
            raise Exception(f"Erro na predição: {e}")
```

Agora crie o arquivo `app/core/routing.py`:

```python
# app/core/routing.py
import requests
from typing import Optional, Tuple, List, Dict

class RoutingService:
    """Serviço para cálculo de rotas"""
    
    NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
    OSRM_URL = "https://routing.openstreetmap.de/routed-car/route/v1/driving"
    
    def __init__(self):
        self.headers = {
            "User-Agent": "PreditorAPI/1.0"
        }
    
    def geocode_city(self, cidade: str, uf: str) -> Optional[Tuple[float, float]]:
        """Geocodifica uma cidade retornando (lat, lon)"""
        cidade_busca = f"{cidade}, {uf}, Brasil"
        params = {
            "q": cidade_busca,
            "format": "json",
            "limit": 1,
            "addressdetails": 0,
        }
        
        try:
            response = requests.get(
                self.NOMINATIM_URL,
                params=params,
                headers=self.headers,
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            
            if data:
                return float(data[0]["lat"]), float(data[0]["lon"])
            return None
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Erro ao geocodificar '{cidade_busca}': {e}")
    
    def calculate_routes(
        self,
        origem: Dict[str, str],
        destino: Dict[str, str]
    ) -> Dict:
        """Calcula rotas entre origem e destino"""
        try:
            # Geocodificar origem e destino
            coords_origem = self.geocode_city(origem["municipio"], origem["uf"])
            coords_destino = self.geocode_city(destino["municipio"], destino["uf"])
            
            if not coords_origem:
                raise Exception(f"Não foi possível geocodificar a origem")
            if not coords_destino:
                raise Exception(f"Não foi possível geocodificar o destino")
            
            lat_a, lon_a = coords_origem
            lat_b, lon_b = coords_destino
            
            # Calcular rotas usando OSRM
            url = (
                f"{self.OSRM_URL}/"
                f"{lon_a},{lat_a};"
                f"{lon_b},{lat_b}"
                f"?overview=full&geometries=geojson&alternatives=3"
            )
            
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if not data.get("routes"):
                raise Exception("Nenhuma rota encontrada")
            
            # Processar rotas
            rotas = []
            for i, route in enumerate(data["routes"]):
                coords = route["geometry"]["coordinates"]
                # Converter para (lat, lon)
                rota_coords = [[lat, lon] for lon, lat in coords]
                distancia = route["distance"] / 1000  # km
                duracao = route["duration"] / 60      # min
                
                rotas.append({
                    "indice": i + 1,
                    "coords": rota_coords,
                    "distancia": distancia,
                    "duracao": duracao
                })
            
            return {
                "rotas": rotas,
                "origem_coords": {"lat": lat_a, "lon": lon_a},
                "destino_coords": {"lat": lat_b, "lon": lon_b}
            }
            
        except Exception as e:
            raise Exception(f"Erro ao calcular rotas: {e}")
```

### Passo 4: Criando os Endpoints da API

Agora vamos criar o arquivo principal da API com todos os endpoints. Crie o arquivo `app/main.py`:

```python
# app/main.py
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.models.schemas import (
    PredictionInput, PredictionOutput,
    GeocodeInput, GeocodeOutput,
    RouteInput, RouteOutput,
    ChatInput, ChatOutput,
    ErrorResponse
)
from app.core.prediction import PredictionService
from app.core.routing import RoutingService

# Inicializar a aplicação FastAPI
app = FastAPI(
    title="Preditor de Acidentes API",
    description="API para predição de acidentes de trânsito e cálculo de rotas seguras",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Em produção, especifique os domínios permitidos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inicializar serviços
prediction_service = PredictionService()
routing_service = RoutingService()

@app.get("/", tags=["Root"])
async def root():
    """Endpoint raiz da API"""
    return {
        "message": "Bem-vindo à API de Predição de Acidentes",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health", tags=["Health"])
async def health_check():
    """Verifica o status da API"""
    return {"status": "healthy"}

@app.post(
    "/api/predict",
    response_model=PredictionOutput,
    responses={500: {"model": ErrorResponse}},
    tags=["Predição"]
)
async def predict_accidents(data: PredictionInput):
    """
    Prediz a quantidade de acidentes com base nos parâmetros fornecidos.
    
    - **uf**: Sigla do estado (ex: PE, SP, RJ)
    - **municipio**: Nome do município
    - **tipo_acidente**: Tipo de acidente
    - **condicao_metereologica**: Condição meteorológica
    - **hora_media**: Hora do dia (0-23)
    - **data**: Data do acidente
    """
    try:
        prediction = prediction_service.predict(data.dict())
        return PredictionOutput(prediction=prediction)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post(
    "/api/geocode",
    response_model=GeocodeOutput,
    responses={500: {"model": ErrorResponse}},
    tags=["Rotas"]
)
async def geocode(data: GeocodeInput):
    """
    Geocodifica uma cidade, retornando suas coordenadas geográficas.
    
    - **cidade**: Nome da cidade
    - **uf**: Sigla do estado
    """
    try:
        coords = routing_service.geocode_city(data.cidade, data.uf)
        if not coords:
            raise HTTPException(
                status_code=404,
                detail=f"Não foi possível geocodificar {data.cidade}, {data.uf}"
            )
        return GeocodeOutput(
            lat=coords[0],
            lon=coords[1],
            cidade=f"{data.cidade}, {data.uf}"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post(
    "/api/routes",
    response_model=RouteOutput,
    responses={500: {"model": ErrorResponse}},
    tags=["Rotas"]
)
async def calculate_routes(data: RouteInput):
    """
    Calcula rotas alternativas entre origem e destino.
    
    - **origem_uf**: UF de origem
    - **origem_municipio**: Município de origem
    - **destino_uf**: UF de destino
    - **destino_municipio**: Município de destino
    """
    try:
        result = routing_service.calculate_routes(
            {"uf": data.origem_uf, "municipio": data.origem_municipio},
            {"uf": data.destino_uf, "municipio": data.destino_municipio}
        )
        return RouteOutput(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Endpoint para o chatbot (opcional, requer Ollama)
@app.post(
    "/api/chat",
    response_model=ChatOutput,
    responses={500: {"model": ErrorResponse}},
    tags=["Chatbot"]
)
async def chat(data: ChatInput):
    """
    Responde perguntas sobre os dados de acidentes usando LLM.
    
    - **question**: Pergunta sobre os dados de acidentes
    
    Nota: Requer Ollama instalado e configurado.
    """
    try:
        # Aqui você integraria a lógica do chatbot
        # Por enquanto, retornamos uma mensagem de exemplo
        return ChatOutput(
            response="Funcionalidade de chatbot em desenvolvimento. Requer Ollama configurado."
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

### Passo 5: Executando a API

Para executar a sua API, use o seguinte comando no terminal:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Explicação dos parâmetros:

- `app.main:app`: Indica o caminho para a instância do FastAPI (módulo `app.main`, variável `app`)
- `--reload`: Reinicia automaticamente o servidor quando detecta alterações no código (útil para desenvolvimento)
- `--host 0.0.0.0`: Permite acesso de qualquer IP (útil para testes em rede local)
- `--port 8000`: Define a porta em que a API será executada

Após executar o comando, você verá uma mensagem indicando que o servidor está rodando. Acesse `http://localhost:8000/docs` no seu navegador para ver a documentação interativa da API (Swagger UI).

### Passo 6: Testando a API

Você pode testar a API de várias formas:

**1. Usando a Documentação Interativa (Swagger UI)**

Acesse `http://localhost:8000/docs` e você verá todos os endpoints disponíveis. Clique em qualquer endpoint, depois em "Try it out", preencha os parâmetros e clique em "Execute".

**2. Usando cURL**

```bash
# Testar predição
curl -X POST "http://localhost:8000/api/predict" \
  -H "Content-Type: application/json" \
  -d '{
    "uf": "PE",
    "municipio": "Recife",
    "tipo_acidente": "Colisão",
    "condicao_metereologica": "Céu Claro",
    "hora_media": 14,
    "data": "2024-01-15"
  }'

# Testar geocodificação
curl -X POST "http://localhost:8000/api/geocode" \
  -H "Content-Type: application/json" \
  -d '{
    "cidade": "Recife",
    "uf": "PE"
  }'

# Testar cálculo de rotas
curl -X POST "http://localhost:8000/api/routes" \
  -H "Content-Type: application/json" \
  -d '{
    "origem_uf": "PE",
    "origem_municipio": "Recife",
    "destino_uf": "PE",
    "destino_municipio": "Porto de Galinhas"
  }'
```

**3. Usando Python (requests)**

```python
import requests

# Testar predição
response = requests.post(
    "http://localhost:8000/api/predict",
    json={
        "uf": "PE",
        "municipio": "Recife",
        "tipo_acidente": "Colisão",
        "condicao_metereologica": "Céu Claro",
        "hora_media": 14,
        "data": "2024-01-15"
    }
)
print(response.json())
```

---

## Adicionando a API ao Repositório GitHub

Agora que você criou a sua API, é hora de adicioná-la ao seu repositório no GitHub. Existem duas abordagens principais para organizar o código.

### Abordagem 1: Duas Pastas Separadas (Recomendado)

Esta é a abordagem mais limpa e organizada. Você terá duas aplicações independentes no mesmo repositório:

```
preditor_ofc/
├── streamlit_app/        # Aplicação Streamlit original
│   ├── pages/
│   ├── core/
│   ├── data/
│   ├── login.py
│   ├── requirements.txt
│   └── README.md
├── api/                  # Nova API FastAPI
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── core/
│   │   ├── models/
│   │   └── data/
│   ├── tests/
│   ├── requirements.txt
│   └── README.md
├── .gitignore
└── README.md             # README principal do repositório
```

**Passos para implementar:**

1. **Crie a estrutura de pastas**:

```bash
# No diretório raiz do seu repositório
mkdir -p streamlit_app api
```

2. **Mova os arquivos existentes**:

```bash
# Mover arquivos do Streamlit para a pasta streamlit_app
mv pages streamlit_app/
mv core streamlit_app/
mv data streamlit_app/
mv login.py streamlit_app/
mv *.json streamlit_app/
mv *.pkl streamlit_app/
# ... mova outros arquivos relacionados ao Streamlit
```

3. **Adicione os arquivos da API**:

Copie todos os arquivos da API que você criou para a pasta `api/`.

4. **Crie um `.gitignore` adequado**:

```gitignore
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
ENV/
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Jupyter Notebook
.ipynb_checkpoints

# Environment variables
.env
.env.local

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Logs
*.log
```

5. **Atualize o README principal**:

Crie um `README.md` na raiz do repositório explicando a estrutura:

```markdown
# Preditor de Acidentes

Este repositório contém duas aplicações relacionadas à predição de acidentes de trânsito:

## 📊 Streamlit App

Aplicação web interativa para visualização e predição de acidentes.

[Ver documentação completa](./streamlit_app/README.md)

### Como executar:
```bash
cd streamlit_app
pip install -r requirements.txt
streamlit run login.py
```

## 🚀 API

API REST para integração com outros sistemas.

[Ver documentação completa](./api/README.md)

### Como executar:
```bash
cd api
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Acesse a documentação interativa em: http://localhost:8000/docs

## 📁 Estrutura do Repositório

- `streamlit_app/`: Aplicação Streamlit
- `api/`: API FastAPI
```

6. **Adicione, comite e envie as alterações**:

```bash
# Adicione todas as alterações
git add .

# Crie um commit descritivo
git commit -m "feat: Adiciona API FastAPI e reestrutura projeto

- Separa aplicação Streamlit e API em pastas distintas
- Implementa endpoints para predição e cálculo de rotas
- Adiciona documentação automática com Swagger
- Atualiza README com instruções de uso"

# Envie para o GitHub
git push origin main
```

### Abordagem 2: Integrar na Estrutura Existente

Se preferir manter tudo mais integrado, você pode adicionar a API como um módulo dentro da estrutura existente:

```
preditor_ofc/
├── pages/                # Páginas Streamlit
├── core/                 # Lógica compartilhada
├── api/                  # Nova pasta para a API
│   ├── __init__.py
│   ├── main.py
│   ├── endpoints/
│   └── schemas.py
├── data/                 # Dados compartilhados
├── login.py
└── requirements.txt      # Dependências unificadas
```

**Passos para implementar:**

1. **Crie a pasta da API**:

```bash
mkdir api
```

2. **Adicione os arquivos da API**:

Coloque os arquivos `main.py`, `schemas.py` e outros na pasta `api/`.

3. **Atualize o `requirements.txt`**:

Adicione as dependências da API ao arquivo existente:

```txt
# Dependências existentes do Streamlit
streamlit
pandas
...

# Novas dependências da API
fastapi
uvicorn[standard]
pydantic
```

4. **Adicione, comite e envie**:

```bash
git add .
git commit -m "feat: Adiciona API FastAPI ao projeto"
git push origin main
```

### Boas Práticas para o Git

Ao trabalhar com o repositório, siga estas boas práticas:

**1. Use commits descritivos**:

```bash
# Bom
git commit -m "feat: Adiciona endpoint de predição de acidentes"

# Ruim
git commit -m "update"
```

**2. Use branches para desenvolvimento**:

```bash
# Crie uma branch para a nova funcionalidade
git checkout -b feature/api-implementation

# Trabalhe na branch
git add .
git commit -m "feat: Implementa endpoints da API"

# Envie a branch
git push origin feature/api-implementation

# Crie um Pull Request no GitHub para revisar antes de mergear
```

**3. Mantenha o `.gitignore` atualizado**:

Nunca faça commit de arquivos sensíveis ou desnecessários:

- Arquivos `.env` com credenciais
- Pastas `__pycache__`
- Arquivos de IDE (`.vscode`, `.idea`)
- Dados sensíveis ou muito grandes

**4. Documente as alterações**:

Sempre atualize o README quando adicionar novas funcionalidades.

---

## Exemplos de Uso da API

### Exemplo 1: Predição de Acidentes

```python
import requests
from datetime import date

# Dados de entrada
data = {
    "uf": "PE",
    "municipio": "Recife",
    "tipo_acidente": "Colisão",
    "condicao_metereologica": "Céu Claro",
    "hora_media": 14,
    "data": "2024-01-15"
}

# Fazer a requisição
response = requests.post(
    "http://localhost:8000/api/predict",
    json=data
)

# Verificar a resposta
if response.status_code == 200:
    result = response.json()
    print(f"Predição: {result['prediction']} acidentes")
else:
    print(f"Erro: {response.json()['detail']}")
```

### Exemplo 2: Cálculo de Rotas

```python
import requests

# Dados de entrada
data = {
    "origem_uf": "PE",
    "origem_municipio": "Recife",
    "destino_uf": "PE",
    "destino_municipio": "Porto de Galinhas"
}

# Fazer a requisição
response = requests.post(
    "http://localhost:8000/api/routes",
    json=data
)

# Verificar a resposta
if response.status_code == 200:
    result = response.json()
    print(f"Encontradas {len(result['rotas'])} rotas alternativas")
    
    for rota in result['rotas']:
        print(f"\nRota {rota['indice']}:")
        print(f"  Distância: {rota['distancia']:.2f} km")
        print(f"  Duração: {rota['duracao']:.1f} minutos")
else:
    print(f"Erro: {response.json()['detail']}")
```

### Exemplo 3: Integração com Frontend JavaScript

```javascript
// Função para fazer predição
async function predictAccidents(data) {
    try {
        const response = await fetch('http://localhost:8000/api/predict', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(data)
        });
        
        if (!response.ok) {
            throw new Error('Erro na requisição');
        }
        
        const result = await response.json();
        console.log('Predição:', result.prediction);
        return result;
    } catch (error) {
        console.error('Erro:', error);
    }
}

// Uso
const data = {
    uf: "PE",
    municipio: "Recife",
    tipo_acidente: "Colisão",
    condicao_metereologica: "Céu Claro",
    hora_media: 14,
    data: "2024-01-15"
};

predictAccidents(data);
```

---

## Considerações Adicionais

### Segurança

Para uma API em produção, considere implementar:

**1. Autenticação e Autorização**:

```python
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import Depends, HTTPException, status

security = HTTPBearer()

async def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    # Verificar o token aqui
    if not is_valid_token(token):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido"
        )
    return token

# Usar em endpoints protegidos
@app.post("/api/predict")
async def predict(data: PredictionInput, token: str = Depends(verify_token)):
    # ...
```

**2. Rate Limiting**:

```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.post("/api/predict")
@limiter.limit("10/minute")
async def predict(request: Request, data: PredictionInput):
    # ...
```

**3. HTTPS**:

Em produção, sempre use HTTPS. Configure um certificado SSL/TLS.

### Performance

**1. Caching**:

Implemente cache para geocodificação e outras operações custosas:

```python
from functools import lru_cache

@lru_cache(maxsize=1000)
def geocode_city_cached(cidade: str, uf: str):
    return routing_service.geocode_city(cidade, uf)
```

**2. Async/Await**:

Use operações assíncronas para melhor performance:

```python
import httpx

async def geocode_city_async(cidade: str, uf: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(url, params=params)
        return response.json()
```

### Monitoramento

Adicione logging para monitorar a API:

```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.post("/api/predict")
async def predict(data: PredictionInput):
    logger.info(f"Predição solicitada para {data.municipio}, {data.uf}")
    try:
        result = prediction_service.predict(data.dict())
        logger.info(f"Predição concluída: {result}")
        return {"prediction": result}
    except Exception as e:
        logger.error(f"Erro na predição: {e}")
        raise
```

### Deploy

Para colocar a API em produção, considere:

**1. Docker**:

Crie um `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**2. Serviços de Hospedagem**:

- **Heroku**: Fácil de usar, tem plano gratuito
- **Railway**: Moderna e simples
- **AWS EC2**: Mais controle, requer configuração
- **Google Cloud Run**: Serverless, escala automaticamente

---

## Resumo dos Comandos

Aqui está um resumo de todos os comandos importantes:

```bash
# Instalação de dependências
pip install -r requirements.txt

# Executar a API
uvicorn app.main:app --reload

# Executar a API em uma porta específica
uvicorn app.main:app --reload --port 8000

# Executar a API permitindo acesso externo
uvicorn app.main:app --reload --host 0.0.0.0

# Git - Adicionar arquivos
git add .

# Git - Commit
git commit -m "mensagem descritiva"

# Git - Push
git push origin main

# Git - Criar branch
git checkout -b nome-da-branch

# Git - Mudar de branch
git checkout nome-da-branch

# Git - Ver status
git status

# Git - Ver histórico
git log --oneline

# Testar endpoint com curl
curl -X POST "http://localhost:8000/api/predict" \
  -H "Content-Type: application/json" \
  -d '{"uf":"PE","municipio":"Recife",...}'
```

---

## Conclusão

Você agora tem um guia completo para transformar a sua aplicação Streamlit em uma API REST moderna e escalável. A API que você criou:

- **É independente da interface**: Pode ser consumida por qualquer cliente (web, mobile, desktop)
- **É documentada automaticamente**: Com Swagger UI e ReDoc
- **É validada**: Usando Pydantic para garantir dados corretos
- **É escalável**: Pode ser facilmente deployada e escalada
- **Segue boas práticas**: Estrutura organizada e código limpo

Os próximos passos recomendados são:

1. **Implementar testes**: Crie testes unitários e de integração
2. **Adicionar autenticação**: Proteja os endpoints com JWT ou API Keys
3. **Configurar CI/CD**: Automatize testes e deploy
4. **Monitorar em produção**: Use ferramentas como Sentry ou DataDog
5. **Documentar casos de uso**: Crie exemplos práticos de integração

Lembre-se de que este é um processo iterativo. Comece com o básico e vá adicionando funcionalidades conforme necessário. Boa sorte com o seu projeto!

---

**Autor**: Manus AI  
**Data**: 25 de Novembro de 2025  
**Versão**: 1.0
