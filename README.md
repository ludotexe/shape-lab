# Shape Lab

> Antigravity skill para definição muscular baseada em evidências — calistenia + corrida, rastreamento diário e painel HTML integrado ao Obsidian.

## O que faz

| Subcomando | O que produz |
|---|---|
| `init` | Cria a estrutura de pastas em `~/notas/Shape-Lab/` |
| `perfil` | Salva dados do usuário em `_dados/dados.json` |
| `calcular` | Gera `Plano.md` com calorias, déficit e proteína |
| `log` | Cria `Diario/AAAA-MM-DD.md` (frontmatter p/ Dataview) |
| `semana` | Gera `Semanal/Semana-N.md` com médias e decisões |
| `painel` | Regenera `Painel.html` + `Painel.md` com gráficos SVG |

## Instalação

```bash
cp -r shape-lab ~/.agents/skills/shape-lab
```

## Uso rápido

```bash
# Inicializar
python3 ~/.agents/skills/shape-lab/scripts/definicao.py --notas ~/notas init

# Configurar perfil
python3 ~/.agents/skills/shape-lab/scripts/definicao.py --notas ~/notas perfil \
  --peso 70 --altura 177 --idade 28 --sexo M --gordura 16 --km-semana 30

# Check-in diário
python3 ~/.agents/skills/shape-lab/scripts/definicao.py --notas ~/notas log \
  --peso 70.4 --sono 7 --proteina 140 --corrida-km 6

# Painel
python3 ~/.agents/skills/shape-lab/scripts/definicao.py --notas ~/notas painel
```

## Estrutura

```
shape-lab/
├── SKILL.md                       # instruções para o agente
├── scripts/definicao.py           # motor Python 3.8+, zero dependências
├── references/                    # base de evidências (E1–E22)
│   ├── evidencias.md
│   ├── protocolo-treino.md
│   ├── nutricao-e-sono.md
│   ├── metricas-e-checkins.md
│   ├── corrida-integracao.md
│   └── expectativas-realistas.md
└── assets/painel_template.html    # template do dashboard
```

## Regras

1. **Honestidade brutal** — veredito de 1–3 frases antes de qualquer plano.
2. **Só afirma o que tem fonte** — toda afirmação cita `[E#]` com nível A/B/C.
3. **Dados do usuário mandam** — sem dados = sem número, sempre pede.
4. **Segurança** — déficit máximo 25% do gasto, disponibilidade de energia ≥ 30 kcal/kg MM.

## Requisitos

- Python 3.8+
- Obsidian (opcional, para leitura das notas)
- Antigravity (para ativação automática da skill)

## Licença

MIT
