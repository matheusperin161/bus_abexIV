# 🚀 Guia Rápido - Sistema de Rastreamento de Ônibus

## ⚡ Início Rápido (3 passos)

### 1️⃣ Instalar Dependências
```bash
cd bus_abexIV-main
sudo pip3 install flask flask-sqlalchemy flask-cors flask-socketio python-socketio
```

### 2️⃣ Inicializar e Iniciar
```bash
# Criar banco de dados
python3 init_db.py

# Iniciar servidor
python3 src/main.py
```

### 3️⃣ Testar (em outro terminal)
```bash
# Executar simulador
cd bus_abexIV-main
python3 simulate_bus.py
```

### 4️⃣ Acessar
Abra o navegador em: **http://localhost:8080**

---

## 📋 O que foi implementado?

### ✅ Movimento Animado
- Ônibus se move suavemente no mapa
- Animação fluida com 50 passos
- Mapa acompanha automaticamente

### ✅ Tempo Estimado (ETA)
- Cada ponto de parada mostra tempo de chegada
- Atualiza em tempo real
- Labels verdes nos marcadores

### ✅ Velocidade
- Calculada automaticamente
- Baseada em GPS e tempo
- Exibida no painel

### ✅ Painel de Informações
- Status do ônibus
- Velocidade atual
- Próxima parada
- Tempo estimado

---

## 🎯 Como Usar

1. **Selecione uma linha** (ex: Linha 01)
2. **Clique em "Acompanhar"** em qualquer horário
3. **Observe**:
   - Ônibus se movendo no mapa
   - Velocidade atualizando
   - ETAs nos pontos de parada
   - Próxima parada mudando

---

## 📁 Arquivos Principais

| Arquivo | Descrição |
|---------|-----------|
| `src/static/acompanhamento.html` | Interface do usuário |
| `src/routes/tracking.py` | Lógica de rastreamento |
| `src/models/user.py` | Modelo BusLocation |
| `simulate_bus.py` | Simulador de movimento |
| `init_db.py` | Inicialização do banco |

---

## 🔍 Verificar se está Funcionando

### No Terminal do Servidor
Você deve ver:
```
* Running on http://127.0.0.1:8080
* Debugger is active!
```

### No Terminal do Simulador
Você deve ver:
```
[Ponto 1/28] ✓ Localização atualizada: lat=-27.10597, lon=-52.61336
  Velocidade: 0.0 km/h
[Ponto 2/28] ✓ Localização atualizada: lat=-27.10550, lon=-52.61450
  Velocidade: 222.5 km/h
```

### No Navegador
Você deve ver:
- ✅ Ônibus se movendo no mapa
- ✅ Velocidade no painel (valores altos são normais no simulador)
- ✅ Próxima parada atualizando
- ✅ Tempo estimado mudando
- ✅ Labels verdes nos pontos de parada

---

## 🐛 Problemas Comuns

### Porta 8080 em uso
```bash
# Matar processo na porta 8080
lsof -ti:8080 | xargs kill -9
```

### Banco de dados com erro
```bash
# Recriar banco
rm -f src/database/app.db
python3 init_db.py
```

### Socket.IO não conecta
- Verifique se o servidor está rodando
- Abra o console do navegador (F12)
- Procure por erros de conexão

---

## 📊 Dados Técnicos

### Fórmula de Velocidade
```
velocidade (km/h) = distância (km) / tempo (horas)
```

### Fórmula de ETA
```
tempo (min) = (distância (km) / velocidade (km/h)) × 60
```

### Animação
- **Passos**: 50
- **Delay**: 20ms
- **Duração**: ~1 segundo

---

## 📚 Documentação Completa

Para mais detalhes, consulte:
- `README_ATUALIZACAO.md` - Visão geral completa
- `INSTRUCOES_RASTREAMENTO.md` - Detalhes técnicos

---

## 🎉 Pronto!

Seu sistema de rastreamento está funcionando com:
- ✅ Movimento animado
- ✅ Cálculo de velocidade
- ✅ Tempo estimado de chegada
- ✅ Atualização em tempo real

**Divirta-se testando!** 🚍💨
