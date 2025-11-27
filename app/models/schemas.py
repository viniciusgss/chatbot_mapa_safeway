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
