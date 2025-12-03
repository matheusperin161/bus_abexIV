# 🚍 Sistema de Rastreamento de Ônibus em Tempo Real - Atualização

## 📋 Resumo das Implementações

Este projeto foi atualizado com funcionalidades avançadas de rastreamento em tempo real de ônibus, incluindo:

### ✨ Principais Funcionalidades

1. **Movimento Animado do Ônibus** 🎬
   - Animação suave e fluida do ícone do ônibus ao longo da rota
   - 50 passos de interpolação para movimento natural
   - Mapa acompanha automaticamente o ônibus

2. **Tempo Estimado de Chegada (ETA)** ⏱️
   - Cálculo dinâmico do tempo até cada parada
   - Baseado na velocidade atual e distância
   - Atualização em tempo real conforme o ônibus se move
   - Labels visuais nos pontos de parada

3. **Cálculo de Velocidade** 🚀
   - Velocidade calculada automaticamente
   - Baseada em GPS e tempo decorrido
   - Exibida em tempo real no painel

4. **Painel de Informações Completo** 📊
   - Status do ônibus (Em Rota)
   - Velocidade atual
   - Próxima parada
   - Tempo estimado até a próxima parada

## 🔧 Arquivos Modificados

### Backend (Python)

#### `src/models/user.py`
- ✅ Atualizado modelo `BusLocation` com:
  - Campo `bus_id` para identificação única
  - Campo `speed` para velocidade
  - Campo `timestamp` para rastreamento temporal
  - Campos opcionais para compatibilidade

#### `src/models/bus_location.py`
- ✅ Mantido modelos `Route` e `StopPoint`
- ✅ Método `to_dict()` atualizado para incluir ETA

#### `src/routes/tracking.py`
- ✅ Função `calculate_speed()` - Calcula velocidade do ônibus
- ✅ Função `calculate_eta()` - Calcula tempo estimado de chegada
- ✅ Função `find_next_stops_with_eta()` - Encontra paradas e calcula ETA
- ✅ Endpoint `/update_location` completamente reescrito
- ✅ Socket.IO configurado para emissão em tempo real

#### `src/main.py`
- ✅ Configuração do Socket.IO
- ✅ Registro de handlers de eventos
- ✅ Flag `allow_unsafe_werkzeug` para desenvolvimento

### Frontend (HTML/JavaScript)

#### `src/static/acompanhamento.html`
- ✅ Função `animateBusMovement()` - Anima movimento do ônibus
- ✅ Função `updateStopETAs()` - Atualiza labels de ETA
- ✅ Novo campo "Tempo Estimado" no painel
- ✅ Labels de ETA nos marcadores de parada
- ✅ Atualização em tempo real via Socket.IO
- ✅ Estilos CSS para labels de ETA

### Arquivos Novos

#### `simulate_bus.py`
- ✅ Simulador de movimento do ônibus
- ✅ 28 pontos ao longo da rota
- ✅ Atualização a cada 2 segundos
- ✅ Logs detalhados de cada atualização

#### `init_db.py`
- ✅ Script para inicializar banco de dados
- ✅ Cria todas as tabelas necessárias

#### `INSTRUCOES_RASTREAMENTO.md`
- ✅ Documentação técnica completa
- ✅ Instruções de uso
- ✅ Detalhes de implementação

## 🚀 Como Usar

### 1. Instalar Dependências

```bash
cd bus_abexIV-main
sudo pip3 install flask flask-sqlalchemy flask-cors flask-socketio python-socketio
```

### 2. Inicializar Banco de Dados

```bash
python3 init_db.py
```

### 3. Iniciar o Servidor

```bash
python3 src/main.py
```

O servidor estará disponível em: `http://localhost:8080`

### 4. Executar o Simulador (em outro terminal)

```bash
python3 simulate_bus.py
```

### 5. Acessar a Interface

1. Abra o navegador em `http://localhost:8080`
2. Navegue até "Acompanhamento de Ônibus"
3. Selecione uma linha (ex: Linha 01)
4. Clique em "Acompanhar" em qualquer horário
5. Observe o ônibus se movendo e os ETAs sendo atualizados!

## 📊 Estrutura de Dados

### Atualização de Localização (Socket.IO)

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
    }
  ]
}
```

## 🎯 Detalhes Técnicos

### Cálculo de Velocidade

```python
velocidade (km/h) = (distância em km) / (tempo em horas)
```

Utiliza a fórmula de Haversine para calcular distância precisa entre coordenadas GPS.

### Cálculo de ETA

```python
tempo (minutos) = (distância em km / velocidade em km/h) * 60
```

- Se velocidade = 0, usa velocidade padrão de 30 km/h
- Calcula distância acumulada até cada parada
- Considera ordem das paradas na rota

### Animação do Ônibus

- **Passos**: 50 interpolações lineares
- **Delay**: 20ms entre cada passo
- **Duração total**: ~1 segundo
- **Centralização**: A cada 10 passos

## 🎨 Recursos Visuais

- ✅ Labels de ETA com fundo verde
- ✅ Animação suave do ônibus
- ✅ Indicador pulsante de status
- ✅ Painéis com sombras e bordas arredondadas
- ✅ Gradientes modernos
- ✅ Ícones Feather Icons
- ✅ Suporte a tema escuro

## 📱 Compatibilidade

- ✅ Desktop (tela completa)
- ✅ Tablet (layout adaptado)
- ✅ Mobile (interface otimizada)
- ✅ Tema claro e escuro

## 🔍 O que Observar na Interface

Quando o simulador estiver rodando, você verá:

1. **Ícone do ônibus** se movendo suavemente no mapa
2. **Velocidade** sendo atualizada no painel (valores altos são normais no simulador)
3. **Próxima parada** sendo atualizada conforme o ônibus se aproxima
4. **Tempo estimado** até a próxima parada
5. **Labels verdes** nos pontos de parada mostrando "X min" ou "Chegando"
6. **Mapa** acompanhando o movimento do ônibus

## 🐛 Solução de Problemas

### Ônibus não se move
- Verifique se o simulador está rodando
- Confirme que o servidor está ativo na porta 8080
- Verifique o console do navegador para erros de Socket.IO

### ETA não aparece
- Certifique-se de que há paradas cadastradas na rota
- Verifique se o Socket.IO está conectado (console do navegador)
- Confirme que o backend está enviando `all_stops_eta`

### Velocidade sempre 0
- Aguarde pelo menos 2 atualizações de localização
- Verifique se as coordenadas estão mudando
- Confirme que o timestamp está sendo atualizado

### Erro de banco de dados
- Execute `rm -f src/database/app.db`
- Execute `python3 init_db.py`
- Reinicie o servidor

## 📝 Configurações Personalizáveis

### Intervalo de Atualização
Em `simulate_bus.py`:
```python
time.sleep(2)  # Altere para mudar intervalo
```

### Velocidade Padrão
Em `src/routes/tracking.py`:
```python
speed_kmh = 30.0  # Velocidade padrão quando não há dados
```

### Passos de Animação
Em `src/static/acompanhamento.html`:
```javascript
const steps = 50;  # Mais passos = animação mais suave
const delay = 20;  # Menor delay = animação mais rápida
```

## 🔐 Segurança

- ✅ Validação de dados no backend
- ✅ Sanitização de inputs
- ✅ Proteção contra injeção de dados
- ⚠️ Para produção, adicionar:
  - Rate limiting
  - Autenticação de API
  - HTTPS
  - Servidor WSGI (Gunicorn/uWSGI)

## 📚 Documentação Adicional

Consulte `INSTRUCOES_RASTREAMENTO.md` para:
- Detalhes técnicos completos
- Estrutura de dados detalhada
- Exemplos de código
- Troubleshooting avançado

## 🎉 Conclusão

O sistema agora possui rastreamento em tempo real completo com:
- ✅ Movimento animado e fluido
- ✅ Cálculo automático de velocidade
- ✅ Tempo estimado de chegada dinâmico
- ✅ Interface moderna e responsiva
- ✅ Atualização em tempo real via WebSocket

Tudo pronto para uso e testes!

---

**Desenvolvido com ❤️ para melhorar a mobilidade urbana**
