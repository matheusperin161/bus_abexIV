# Sincronização de Linhas de Ônibus

## 📋 Resumo da Implementação

Este documento descreve a implementação da sincronização de linhas de ônibus entre o módulo de **Acompanhamento de Ônibus** e os módulos de **Gerenciar Motorista**, **Gerenciar Frota** e **Avaliação**.

## 🎯 Objetivo

Garantir que todas as linhas disponíveis nos módulos de gerenciamento sejam as mesmas que aparecem no acompanhamento de ônibus, usando o banco de dados como fonte única de verdade.

## 🔧 Alterações Realizadas

### 1. Banco de Dados

A tabela `BusRoute` já existia no banco de dados e foi utilizada para armazenar as linhas. Estrutura:

```python
class BusRoute(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    route_number = db.Column(db.String(20), nullable=False)
    route_name = db.Column(db.String(100), nullable=False)
    origin = db.Column(db.String(100), nullable=False)
    destination = db.Column(db.String(100), nullable=False)
    fare = db.Column(db.Float, nullable=False)
    active = db.Column(db.Boolean, default=True)
```

### 2. Linhas Cadastradas

As seguintes linhas foram cadastradas no banco de dados:

| Número | Nome                  | Origem                       | Destino              | Tarifa |
|--------|-----------------------|------------------------------|----------------------|--------|
| 01     | Cristo Rei            | Terminal Urbano de Chapecó   | Cristo Rei           | R$ 4,50|
| 02     | Tomazelli             | Terminal Urbano de Chapecó   | Tomazelli            | R$ 4,50|
| 03     | Parque das Palmeiras  | Terminal Urbano de Chapecó   | Parque das Palmeiras | R$ 4,50|
| 04     | Vila Real             | Terminal Urbano de Chapecó   | Vila Real            | R$ 4,50|

### 3. Acompanhamento de Ônibus (`acompanhamento.html`)

**Antes:** As linhas estavam hardcoded no HTML.

**Depois:** As linhas são carregadas dinamicamente do banco de dados via endpoint `/api/routes`.

**Principais mudanças:**
- Removido HTML estático das 4 linhas
- Adicionado container dinâmico: `<div id="linhas-grid">`
- Implementada função `loadBusLines()` que:
  - Faz requisição GET para `/api/routes`
  - Renderiza cards de linhas dinamicamente
  - Aplica cores diferentes para cada linha
  - Atualiza ícones com Feather Icons

### 4. Gerenciar Motorista (`add-driver.html`)

**Status:** ✅ Já estava implementado corretamente

O módulo já carregava linhas dinamicamente através da função `loadBusLines()` que faz requisição para `/api/routes`.

### 5. Gerenciar Frota (`add-vehicle.html`)

**Status:** ✅ Já estava implementado corretamente

O módulo já carregava linhas dinamicamente através da função `loadBusLines()` que faz requisição para `/api/routes`.

### 6. Avaliação (`rating.html`)

**Status:** ✅ Já estava implementado corretamente

O módulo já carregava linhas dinamicamente através da função `loadBusLines()` que faz requisição para `/api/routes`.

## 📡 Endpoint de API

**Endpoint:** `GET /api/routes`

**Localização:** `/src/routes/user.py`

**Código:**
```python
@user_bp.route('/routes', methods=['GET'])
def get_bus_routes():
    routes = BusRoute.query.filter_by(active=True).all()
    return jsonify([route.to_dict() for route in routes])
```

**Resposta JSON:**
```json
[
  {
    "id": 6,
    "route_number": "01",
    "route_name": "Cristo Rei",
    "origin": "Terminal Urbano de Chapecó",
    "destination": "Cristo Rei",
    "fare": 4.5,
    "active": true
  },
  ...
]
```

## 🛠️ Scripts Utilitários

### 1. `populate_bus_lines.py`

**Função:** Adiciona ou atualiza as linhas do acompanhamento no banco de dados.

**Uso:**
```bash
python3.11 populate_bus_lines.py
```

### 2. `cleanup_and_sync_lines.py`

**Função:** Remove linhas antigas e mantém apenas as 4 linhas do acompanhamento ativas.

**Uso:**
```bash
python3.11 cleanup_and_sync_lines.py
```

**Ações:**
- Desativa linhas antigas (preserva histórico)
- Atualiza ou cria as 4 linhas do acompanhamento
- Lista linhas ativas no final

## ✅ Benefícios da Implementação

1. **Fonte Única de Verdade:** Todas as linhas vêm do banco de dados
2. **Consistência:** Mesmas linhas em todos os módulos
3. **Facilidade de Manutenção:** Adicionar/remover linhas apenas no banco
4. **Escalabilidade:** Fácil adicionar novas linhas sem modificar código
5. **Histórico:** Linhas antigas são desativadas, não deletadas

## 🔄 Como Adicionar Novas Linhas

### Opção 1: Via Script Python

Edite `populate_bus_lines.py` e adicione a nova linha no array `bus_lines`:

```python
{
    'route_number': '05',
    'route_name': 'Nova Linha',
    'origin': 'Terminal Urbano de Chapecó',
    'destination': 'Destino',
    'fare': 4.50,
    'active': True
}
```

Execute:
```bash
python3.11 populate_bus_lines.py
```

### Opção 2: Via Python Interativo

```python
from src.models.user import db, BusRoute
from src.main import app

with app.app_context():
    new_line = BusRoute(
        route_number='05',
        route_name='Nova Linha',
        origin='Terminal Urbano de Chapecó',
        destination='Destino',
        fare=4.50,
        active=True
    )
    db.session.add(new_line)
    db.session.commit()
```

### Opção 3: Via Interface Admin (Futuro)

Pode-se criar uma interface administrativa para gerenciar linhas diretamente pelo navegador.

## 🧪 Testes

Para verificar se a sincronização está funcionando:

1. **Verificar linhas no banco:**
```bash
python3.11 -c "
from src.models.user import db, BusRoute
from src.main import app
with app.app_context():
    routes = BusRoute.query.filter_by(active=True).all()
    for r in routes:
        print(f'{r.route_number} - {r.route_name}')
"
```

2. **Testar endpoint:**
```bash
# Inicie o servidor
python3.11 -m src.main

# Em outro terminal
curl http://localhost:5000/api/routes
```

3. **Testar interface:**
   - Acesse `acompanhamento.html` - deve mostrar as 4 linhas
   - Acesse `add-driver.html` - dropdown deve ter as 4 linhas
   - Acesse `add-vehicle.html` - dropdown deve ter as 4 linhas
   - Acesse `rating.html` - dropdown deve ter as 4 linhas

## 📝 Notas Importantes

- As linhas antigas foram **desativadas**, não deletadas, para preservar o histórico
- O campo `active` controla quais linhas aparecem nos dropdowns
- Todas as consultas usam `.filter_by(active=True)` para retornar apenas linhas ativas
- Os módulos já estavam preparados para carregar linhas dinamicamente
- Apenas o `acompanhamento.html` precisou ser modificado

## 🚀 Próximos Passos (Opcional)

1. Criar interface administrativa para gerenciar linhas
2. Adicionar validação de duplicatas no backend
3. Implementar soft delete com timestamp
4. Adicionar logs de auditoria para mudanças em linhas
5. Criar testes automatizados para o endpoint `/api/routes`

---

**Data da Implementação:** 02/12/2025  
**Desenvolvido por:** Manus AI Assistant
