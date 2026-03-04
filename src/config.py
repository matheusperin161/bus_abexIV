import os

# Configuração de Chaves de API
# Use variáveis de ambiente para não expor segredos no código-fonte
GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY", "YOUR_GOOGLE_MAPS_API_KEY")

# Chave secreta do Flask (sessões)
SECRET_KEY = os.environ.get("SECRET_KEY", "change-me-in-production")

# Coordenadas padrão para a rota (Origem e Destino)
ROUTE_ORIGIN_LAT = float(os.environ.get("ROUTE_ORIGIN_LAT", -27.10597))
ROUTE_ORIGIN_LON = float(os.environ.get("ROUTE_ORIGIN_LON", -52.61336))
ROUTE_DEST_LAT = float(os.environ.get("ROUTE_DEST_LAT", -27.07171))
ROUTE_DEST_LON = float(os.environ.get("ROUTE_DEST_LON", -52.63635))
