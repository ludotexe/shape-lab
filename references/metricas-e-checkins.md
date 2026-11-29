# Métricas, check-ins e regras de decisão

## Como medir (mesmas condições sempre)
- **Peso**: ao acordar, após urinar, antes de comer; todo dia. Use média móvel de 7 dias, não o valor do dia.
- **Cintura**: na altura do umbigo, relaxado, ao expirar; 3 medidas, média; 1×/semana (mesmo dia/hora).
- **Fotos**: frente/lado/costas, mesma luz, distância e horário, a cada 7 dias. Luz e pose mudam a aparência tanto quanto a gordura [E20].
- **Força**: testes semanais estritos (flexões, rodinha controlada, pull-ups) no mesmo horário.
- **Sono, proteína, calorias, dor (0–10), energia (0–10)**: diário, só o que o usuário informar.
- % de gordura: estimativa com erro grande; use como referência, não como placar [E20].

## Regras semanais (aplique com ≥10 dias de dados)
| Situação | Decisão |
|---|---|
| Taxa 0,5–1,0%/sem | Manter [E13] |
| Taxa <0,25%/sem por 2 semanas | Reduzir ~150–250 kcal/dia (prática, C) ou conferir erro de registro; não aumentar corrida de uma vez [E18] |
| Taxa >1,2%/sem | Aumentar ~150–250 kcal/dia: risco de perder massa magra [E13] |
| Peso cai mas cintura não muda por 2 semanas | Esperar e re-medir: água/glicogênio e erro de medida confundem |
| Testes de força −10% em 2 semanas seguidas | Comer mais/dormir mais; 2–3 dias leves antes de cortar mais calorias [E19] |
| Sono médio <7 h | Prioridade nº 1; piora a perda de gordura e a retenção de massa magra [E15] |
| EA <30 kcal/kg MM/dia | Aumentar calorias [E19] |
| Dor ≥4/10 por 3 dias, dor aguda, dormência | Parar o exercício; avaliação profissional |
| Longão >10% acima da maior corrida dos últimos 30 dias | Reduzir [E18] |

## Sinais para encaminhar a profissional (médico/nutricionista/psicólogo)
Obsessão com números, restrição extrema, compulsão/purgação, tontura/síncope, fadiga persistente, queda de libido/humor, lesões recorrentes. Nesses casos, **pare de dar metas numéricas de dieta**.

## Limites de segurança que o `definicao.py` aplica
Déficit ≤25% do gasto total; taxa-alvo máx. 1,0%/sem; EA ≥30 kcal/kg MM/dia (se % de gordura informado); proteína 1,8–2,7 g/kg.
