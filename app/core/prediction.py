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
        # self.load_model_and_mappings() # Descomente após colocar os arquivos .pkl e .json na pasta data
    
    def load_model_and_mappings(self):
        """Carrega o modelo e os mapeamentos (Ajuste os caminhos)"""
        try:
            # ATENÇÃO: Você deve copiar os arquivos preditor.pkl e label_encoder_mappings.json para a pasta app/data/
            with open("app/data/preditor.pkl", "rb") as f:
                self.model = pickle.load(f)
            
            with open("app/data/label_encoder_mappings.json", "r") as f:
                self.label_encoder_mappings = json.load(f)
                
        except FileNotFoundError as e:
            # Simulação de erro para que o código compile sem os arquivos
            print(f"AVISO: Arquivo não encontrado: {e}. O serviço de predição não funcionará sem os arquivos.")
            self.model = None
            self.label_encoder_mappings = {}
        except Exception as e:
            raise Exception(f"Erro ao carregar modelo: {e}")
    
    def encode_input(self, feature: str, value: str) -> int:
        """Codifica um valor categórico (Lógica copiada do seu interface.py)"""
        if feature in self.label_encoder_mappings:
            try:
                # Se o modelo não foi carregado, retorna 0
                if not self.label_encoder_mappings:
                    return 0
                return self.label_encoder_mappings[feature].index(value)
            except ValueError:
                return 0
        return value
    
    def predict(self, data: dict) -> float:
        """Realiza a predição de acidentes (Lógica copiada do seu interface.py)"""
        if not self.model:
            raise Exception("Modelo de predição não carregado. Verifique se os arquivos .pkl e .json estão na pasta app/data/.")
            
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
            # Converte a string de data para objeto date se necessário (Pydantic já faz isso se o input for JSON)
            if isinstance(data_obj, str):
                data_obj = datetime.strptime(data_obj, "%Y-%m-%d").date()
                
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
