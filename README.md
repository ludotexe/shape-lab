# Shape Lab

[![CI](https://github.com/ludotexe/shape-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/ludotexe/shape-lab/actions/workflows/ci.yml)

> Skill de coach baseado em evidências para definição muscular — calistenia + corrida, rastreamento diário e painel HTML. Funciona com qualquer editor de texto ou app de notas, sem dependências externas.

![Shape Lab dashboard preview](preview.jpg)

## O que faz

| Subcomando | O que produz |
|---|---|
| `init` | Cria a estrutura de pastas em `<pasta>/Shape-Lab/` |
| `perfil` | Salva dados do usuário em `_dados/dados.json` |
| `calcular` | Gera `Plano.md` com calorias, déficit e proteína |
| `log` | Cria `Diario/AAAA-MM-DD.md` com frontmatter YAML |
| `semana` | Gera `Semanal/Semana-N.md` com médias e decisões |
| `painel` | Regenera `Painel.html` + `Painel.md` com gráficos SVG |

## Instalação

```bash
cp -r shape-lab ~/.agents/skills/shape-lab
```

A partir daí, o Antigravity ativa a skill automaticamente quando você mencionar treino, calistenia, corrida, peso ou definição muscular em qualquer conversa.

## Uso rápido

```bash
# Inicializar (qualquer pasta)
python3 scripts/definicao.py --notas ~/minha-pasta init

# Configurar perfil
python3 scripts/definicao.py --notas ~/minha-pasta perfil \
  --peso 70 --altura 177 --idade 28 --sexo M --gordura 16 --km-semana 30

# Check-in diário
python3 scripts/definicao.py --notas ~/minha-pasta log \
  --peso 70.4 --sono 7 --proteina 140 --corrida-km 6

# Painel HTML (abre no navegador)
python3 scripts/definicao.py --notas ~/minha-pasta painel

# Visualizar com dados fictícios
python3 scripts/definicao.py --notas /tmp/demo demo
```

> O caminho padrão é `~/notas`. Mude com `--notas <caminho>` ou variável de ambiente `NOTAS_DIR`.

## Estrutura de saída

```
<pasta>/Shape-Lab/
├── Painel.md            # resumo em texto com KPIs e alertas
├── Painel.html          # dashboard visual autocontido (sem servidor)
├── Plano.md             # plano numérico e semana-modelo
├── Diario/
│   └── AAAA-MM-DD.md   # nota diária com frontmatter YAML
├── Semanal/
│   └── Semana-N.md     # revisão semanal com decisões
└── _dados/
    └── dados.json      # fonte única de verdade
```

Arquivos `.md` legíveis em qualquer editor. `Painel.html` abre direto no navegador — sem servidor, sem instalação.

## Arquivos da skill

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

- Python 3.8+ (sem dependências externas)
- Antigravity (para ativação automática da skill em conversa)

## Licença

MIT
