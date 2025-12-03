# Sistema de Rastreamento de Ônibus em Tempo Real

## 🚀 Funcionalidades Implementadas

### 1. Movimento Animado do Ônibus
- O ícone do ônibus agora se move suavemente ao longo do traçado da rota
- Animação fluida com 50 passos de interpolação
- O mapa acompanha o movimento do ônibus automaticamente

### 2. Tempo Estimado de Chegada (ETA)
- Cada ponto de parada em verde exibe o tempo estimado de chegada
- O tempo é calculado baseado na:
  - Distância do ônibus até a parada
  - Velocidade atual do ônibus
  - Distância acumulada entre paradas
- Atualização em tempo real conforme o ônibus se move

### 3. Cálculo de Velocidade
- A velocidade é calculada automaticamente baseada em:
  - Posição anterior e atual do ônibus
  - Tempo decorrido entre as atualizações
- Exibida no painel de informações em km/h

### 4. Painel de Informações Atualizado
- **Status**: Em Rota (com indicador pulsante)
- **Velocidade**: Velocidade atual em km/h
- **Próxima Parada**: Nome da parada mais próxima
- **Tempo Estimado**: Tempo até a próxima parada

## 📋 Alterações nos Arquivos

### Backend (Python)

#### `src/models/bus_location.py`
- Adicionado campo `speed` ao modelo `BusLocation`
- Atualizado método `to_dict()` do modelo `StopPoint` para incluir ETA

#### `src/routes/tracking.py`
- Função `calculate_speed()`: Calcula velocidade baseada em distância e tempo
- Função `calculate_eta()`: Calcula tempo estimado de chegada em minutos
- Função `find_next_stops_with_eta()`: Encontra próximas paradas e calcula ETA para cada uma
- Endpoint `/update_location` atualizado para:
  - Calcular velocidade do ônibus
  - Calcular ETA para todas as paradas
  - Enviar dados completos via Socket.IO

### Frontend (HTML/JavaScript)

#### `src/static/acompanhamento.html`
- Função `animateBusMovement()`: Anima o movimento do ônibus entre posições
- Função `updateStopETAs()`: Atualiza os labels de ETA nos marcadores
- Novo campo no painel: "Tempo Estimado"
- Labels de ETA nos marcadores de parada (verde)
- Atualização em tempo real de todos os dados

## 🧪 Como Testar

### 1. Iniciar o Servidor

```bash
cd /home/ubuntu/bus_abexIV-main
python3 src/main.py
```

### 2. Executar o Simulador de Ônibus

Em outro terminal:

```bash
cd /home/ubuntu/bus_abexIV-main
python3 simulate_bus.py
```

O simulador irá:
- Enviar atualizações de localização a cada 2 segundos
- Simular o movimento do ônibus ao longo da rota
- Calcular automaticamente a velocidade
- Permitir que o backend calcule os ETAs

### 3. Acessar a Interface

1. Abra o navegador em `http://localhost:5000`
2. Faça login (se necessário)
3. Acesse "Acompanhamento de Ônibus"
4. Selecione uma linha (ex: Linha 01)
5. Clique em "Acompanhar" em qualquer horário

### 4. O que Observar

- ✅ Ícone do ônibus se movendo suavemente no mapa
- ✅ Velocidade sendo atualizada no painel
- ✅ Próxima parada sendo atualizada
- ✅ Tempo estimado até a próxima parada
- ✅ Labels verdes nos pontos de parada mostrando "X min"
- ✅ Mapa acompanhando o movimento do ônibus

## 🎯 Detalhes Técnicos

### Cálculo de Velocidade

```python
velocidade (km/h) = (distância em km) / (tempo em horas)
```

Usa a fórmula de Haversine para calcular distância entre coordenadas GPS.

### Cálculo de ETA

```python
tempo (minutos) = (distância em km / velocidade em km/h) * 60
```

Se a velocidade for 0 ou não disponível, usa velocidade padrão de 30 km/h.

### Animação do Ônibus

- 50 passos de interpolação linear
- 20ms de delay entre cada passo
- Total de ~1 segundo para completar a animação
- Centralização suave do mapa a cada 10 passos

### Atualização de ETA

- Calcula distância acumulada do ônibus até cada parada
- Considera a ordem das paradas na rota
- Atualiza apenas paradas que ainda não foram passadas
- Exibe "Chegando" quando ETA < 1 minuto

## 🔧 Configurações

### Intervalo de Atualização
No `simulate_bus.py`:
```python
time.sleep(2)  # 2 segundos entre atualizações
```

### Velocidade Padrão
No `tracking.py`:
```python
speed_kmh = 30.0  # Velocidade média padrão
```

### Passos de Animação
No `acompanhamento.html`:
```javascript
const steps = 50;  // Número de passos
const delay = 20;  // Delay em ms
```

## 📱 Responsividade

O sistema funciona em:
- Desktop (tela completa)
- Tablet (layout adaptado)
- Mobile (interface otimizada)

## 🌙 Modo Escuro

Suporte completo ao tema escuro com:
- Painéis adaptados
- Cores ajustadas
- Contraste otimizado

## 🐛 Solução de Problemas

### Ônibus não se move
- Verifique se o simulador está rodando
- Confirme que o servidor está ativo
- Verifique o console do navegador para erros

### ETA não aparece
- Certifique-se de que há paradas cadastradas na rota
- Verifique se o Socket.IO está conectado
- Confirme que o backend está enviando `all_stops_eta`

### Velocidade sempre 0
- Aguarde pelo menos 2 atualizações de localização
- Verifique se as coordenadas estão mudando
- Confirme que o timestamp está sendo atualizado

## 📊 Estrutura de Dados

### Location Update (Socket.IO)
```json
{
  "bus_id": 1,
  "latitude": -27.10597,
  "longitude": -52.61336,
  "speed": 35.5,
  "timestamp": "2025-11-25T17:00:00",
  "next_stop": {
    "id": 2,
    "name": "P283 - Praça Central",
    "latitude": -27.103,
    "longitude": -52.618,
    "order": 2,
    "eta_minutes": 3.5
  },
  "distance_to_stop": 450.5,
  "all_stops_eta": [
    {
      "id": 2,
      "name": "P283 - Praça Central",
      "latitude": -27.103,
      "longitude": -52.618,
      "order": 2,
      "eta_minutes": 3.5,
      "distance_meters": 450.5
    },
    ...
  ]
}
```

## 🎨 Melhorias Visuais

- Labels de ETA com fundo verde
- Animação suave do ônibus
- Indicador pulsante de status
- Painéis com sombras e bordas arredondadas
- Gradientes modernos
- Ícones Feather Icons

## 🚦 Próximos Passos (Sugestões)

1. Adicionar histórico de trajeto
2. Mostrar paradas já visitadas em cor diferente
3. Alertas quando o ônibus está próximo
4. Gráfico de velocidade ao longo do tempo
5. Previsão de atraso/adiantamento
6. Notificações push para usuários

## 📝 Notas Importantes

- O sistema usa Socket.IO para comunicação em tempo real
- As atualizações são enviadas apenas quando há mudança de posição
- O cálculo de ETA considera a velocidade atual do ônibus
- Se não houver velocidade disponível, usa 30 km/h como padrão
- A animação é cancelada se uma nova atualização chegar antes de terminar

## 🔐 Segurança

- Validação de dados no backend
- Sanitização de inputs
- Proteção contra injeção de dados
- Rate limiting recomendado para produção

## 📞 Suporte

Para dúvidas ou problemas:
1. Verifique os logs do servidor
2. Inspecione o console do navegador
3. Confirme que todas as dependências estão instaladas
4. Teste com o simulador primeiro

---

**Desenvolvido com ❤️ para melhorar a mobilidade urbana**
