from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from app.models import (
    PredictionInput, PredictionOutput,
    GeocodeInput, GeocodeOutput,
    RouteInput, RouteOutput,
    ChatInput, ChatOutput,
    ErrorResponse
)
from app.core import PredictionService, RoutingService

# Inicializar a aplicação FastAPI
app = FastAPI(
    title="Preditor de Acidentes API",
    description="API para predição de acidentes de trânsito e cálculo de rotas seguras",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configurar CORS (ajuste para produção)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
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
    """
    try:
        # data.dict() converte o modelo Pydantic para um dicionário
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
    """
    try:
        result = routing_service.calculate_routes(
            {"uf": data.origem_uf, "municipio": data.origem_municipio},
            {"uf": data.destino_uf, "municipio": data.destino_municipio}
        )
        return RouteOutput(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post(
    "/api/chat",
    response_model=ChatOutput,
    responses={500: {"model": ErrorResponse}},
    tags=["Chatbot"]
)
async def chat(data: ChatInput):
    """
    Responde perguntas sobre os dados de acidentes usando LLM.
    
    Nota: Requer Ollama configurado.
    """
    try:
        # Lógica do chatbot a ser implementada aqui
        return ChatOutput(
            response="Funcionalidade de chatbot em desenvolvimento. Requer Ollama configurado."
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
