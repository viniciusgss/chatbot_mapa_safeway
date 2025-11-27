import requests
from typing import Optional, Tuple, List, Dict

class RoutingService:
    """Serviço para cálculo de rotas (Lógica copiada do seu rotas.py)"""
    
    NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
    OSRM_URL = "https://routing.openstreetmap.de/routed-car/route/v1/driving"
    
    def __init__(self):
        self.headers = {
            "User-Agent": "PreditorAPI/1.0" # Mantenha um User-Agent para a API Nominatim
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
            # OSRM espera (lon, lat)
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
                # Converter para (lat, lon) para Folium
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
