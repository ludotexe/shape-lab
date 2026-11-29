#!/usr/bin/env python3
"""Motor da skill shape-lab. Só biblioteca padrão (Python 3.8+).

Subcomandos: init, perfil, calcular, log, semana, painel, demo.
Escreve apenas dentro de <notas>/Shape-Lab/. Nunca apaga arquivos.
"""
import argparse, json, os, random, sys
from datetime import date, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PASTA = "Shape-Lab"
KCAL_KG_KM = 1.0          # custo bruto da corrida [E17]
KCAL_KG_GORDURA = 7700    # aproximação [E21]
CAMPOS = ["peso_kg", "cintura_cm", "sono_h", "proteina_g", "calorias", "corrida_km", "flexoes_max",
          "rodinha_max", "barra_max", "series_duras", "rir", "dor", "energia", "obs"]

PERFIL = {
    "nome": "", "sexo": "M", "idade": None, "altura_cm": None, "peso_kg": None,
    "gordura_pct": None, "gordura_metodo": "", "cintura_cm": None,
    "inicio": None, "dias": 30, "meta_gordura_pct": 12.0, "taxa_alvo_pct_sem": 0.7,
    "corrida": {"km_semana": None, "longao_km": 10}, "conta_calorias": True,
    "equipamento": ["rodinha de abdominal", "chão (flexões)", "barra fixa (só à noite)"],
    "rotina_atual": {"series_dia": 20, "flexoes_por_serie": 12, "rodinha_por_serie": 12},
}


# ---------- utilidades ----------
def pt(v, d=1):
    return "–" if v is None else f"{v:.{d}f}".replace(".", ",")


def base(args):
    notas = Path(args.notas or os.environ.get("NOTAS_DIR") or "~/notas").expanduser()
    return notas / PASTA


def carregar(b):
    p = b / "_dados" / "dados.json"
    if not p.exists():
        sys.exit(f"Sem dados em {p}. Rode `init` primeiro.")
    return json.loads(p.read_text(encoding="utf-8"))


def salvar(b, d):
    (b / "_dados").mkdir(parents=True, exist_ok=True)
    (b / "_dados" / "dados.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


def escrever(p, txt):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(txt, encoding="utf-8")


def media(v):
    v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else None


def regs_ord(d):
    return sorted(d.get("registros", []), key=lambda r: r["data"])


def ultimos(regs, n=7):
    if not regs:
        return []
    fim = date.fromisoformat(regs[-1]["data"])
    return [r for r in regs if (fim - date.fromisoformat(r["data"])).days < n]


# ---------- cálculo do plano ----------
def calc_plano(p):
    falta = [c for c in ("peso_kg", "altura_cm", "idade") if not p.get(c)]
    if falta:
        return {"erro": "sem dados", "faltando": falta}
    w, h, a = float(p["peso_kg"]), float(p["altura_cm"]), int(p["idade"])
    homem = p.get("sexo", "M") == "M"
    tmb = 10 * w + 6.25 * h - 5 * a + (5 if homem else -161)          # [E22]
    km_sem = float((p.get("corrida") or {}).get("km_semana") or 0)
    run_dia = km_sem * w * KCAL_KG_KM / 7                              # [E17]
    gasto = tmb * 1.3 + run_dia
    taxa = min(float(p.get("taxa_alvo_pct_sem") or 0.7), 1.0)
    deficit = taxa / 100 * w * KCAL_KG_GORDURA / 7                     # [E21]
    avisos = []
    if deficit > 0.25 * gasto:
        deficit = 0.25 * gasto
        avisos.append("Déficit limitado a 25% do gasto total (trava de segurança).")
    kcal = gasto - deficit
    bf = p.get("gordura_pct")
    ffm = w * (1 - bf / 100) if bf else None
    ea = None
    if ffm:
        ea = (kcal - run_dia) / ffm
        if ea < 30:                                                    # [E19]
            kcal = 30 * ffm + run_dia
            deficit = gasto - kcal
            ea = 30.0
            avisos.append("Calorias elevadas para manter disponibilidade de energia ≥30 kcal/kg de massa magra [E19].")
    taxa_ef = deficit * 7 / KCAL_KG_GORDURA / w * 100
    prot_gkg = 2.4 if (bf and bf < 12) else 2.0                        # [E14]
    prot = prot_gkg * w
    gord = 0.25 * kcal / 9
    carb = max(0.0, (kcal - prot * 4 - gord * 9) / 4)
    dias = int(p.get("dias") or 30)
    meta = p.get("meta_gordura_pct")
    via = None
    if ffm and meta:
        peso_meta = ffm / (1 - meta / 100)
        perda = max(0.0, w - peso_meta)
        perda_pct = perda / w * 100
        nec = perda_pct / (dias / 7)
        sem07 = perda_pct / 0.7
        if perda <= 0:
            cls, txt = "ja_na_meta", "Você já está na meta de gordura informada ou abaixo dela."
        elif nec <= 0.8:
            cls, txt = "viavel", (f"Meta de {pt(meta,0)}% de gordura exige perder ≈{pt(perda)} kg ({pt(perda_pct)}% do peso), "
                                  f"≈{pt(nec,2)}%/sem em {dias} dias: dentro do ritmo seguro [E13].")
        elif nec <= 1.0:
            cls, txt = "apertado", (f"Meta de {pt(meta,0)}% exige ≈{pt(nec,2)}%/sem em {dias} dias: no limite superior do ritmo "
                                    f"que preserva massa magra [E13]; sem margem para erro.")
        else:
            cls, txt = "inviavel", (f"Meta de {pt(meta,0)}% exigiria ≈{pt(nec,2)}%/sem em {dias} dias, acima de 1%/sem "
                                    f"[E13]. A 0,7%/sem levaria ≈{sem07:.0f} semanas. Em {dias} dias, espere melhora parcial.")
        via = {"classe": cls, "texto": txt, "peso_meta_kg": round(peso_meta, 1), "perda_kg": round(perda, 1),
               "taxa_necessaria_pct_sem": round(nec, 2), "semanas_a_0_7": round(sem07, 1)}
    else:
        avisos.append("Viabilidade não calculada: informe % de gordura estimado e a meta (ver evidências E20: estimativa tem erro grande).")
    return {"tmb": round(tmb), "gasto_total": round(gasto), "corrida_kcal_dia": round(run_dia), "deficit": round(deficit),
            "calorias_alvo": round(kcal), "proteina_g": round(prot), "proteina_gkg": prot_gkg, "gordura_g": round(gord),
            "carbo_g": round(carb), "taxa_efetiva_pct_sem": round(taxa_ef, 2), "ea_kcal_kg_mm": None if ea is None else round(ea, 1),
            "massa_magra_kg": None if ffm is None else round(ffm, 1), "viabilidade": via, "avisos": avisos}


# ---------- avaliação ----------
def tendencia(regs, janela=14):
    pts = [(date.fromisoformat(r["data"]).toordinal(), r["peso_kg"]) for r in regs if r.get("peso_kg")]
    if len(pts) < 6:
        return None
    ult = pts[-1][0]
    pts = [q for q in pts if q[0] > ult - janela]
    if len(pts) < 6 or pts[-1][0] - pts[0][0] < 7:
        return None
    mx, my = media([q[0] for q in pts]), media([q[1] for q in pts])
    sl = sum((x - mx) * (y - my) for x, y in pts) / sum((x - mx) ** 2 for x, _ in pts)
    return {"kg_sem": sl * 7, "pct_sem": sl * 7 / my * 100}


def avaliar(d):
    p, regs, pl = d["perfil"], regs_ord(d), d.get("plano") or {}
    ini = date.fromisoformat(p["inicio"]) if p.get("inicio") else None
    dias = int(p.get("dias") or 30)
    hoje = date.fromisoformat(regs[-1]["data"]) if regs else date.today()
    dia = max(1, min(dias, (hoje - ini).days + 1)) if ini else 1
    u7 = ultimos(regs, 7)
    pesos7 = media([r.get("peso_kg") for r in u7])
    tr = tendencia(regs)
    al = []
    kp = {"peso_media7": pesos7, "sono_media7": media([r.get("sono_h") for r in u7]),
          "proteina_media7": media([r.get("proteina_g") for r in u7]),
          "km_7d": sum(r.get("corrida_km") or 0 for r in u7), "taxa_pct_sem": None}
    cint = [r["cintura_cm"] for r in regs if r.get("cintura_cm")]
    kp["cintura_delta"] = (cint[-1] - cint[0]) if len(cint) >= 2 else None
    head, det, status, proj = "", "", "poucos_dados", None
    if tr is None:
        n = sum(1 for r in regs if r.get("peso_kg"))
        head = f"Dia {dia} de {dias}: ainda não dá para julgar o ritmo."
        det = f"São necessárias ≥6 pesagens em ≥7 dias para estimar a tendência. Registradas: {n}."
    else:
        perda = -tr["pct_sem"]
        kp["taxa_pct_sem"] = perda
        if pesos7:
            proj = pesos7 - (tr["kg_sem"] * -1) * max(0, dias - dia) / 7
        if 0.5 <= perda <= 1.0:
            status, head = "dentro", f"Dia {dia} de {dias}: perda de {pt(perda,2)}%/semana, dentro do ritmo seguro."
        elif perda > 1.2:
            status, head = "rapido", f"Dia {dia} de {dias}: perda de {pt(perda,2)}%/semana, rápida demais."
        elif perda > 1.0:
            status, head = "limite", f"Dia {dia} de {dias}: perda de {pt(perda,2)}%/semana, no limite superior."
        elif perda >= 0.25:
            status, head = "lento", f"Dia {dia} de {dias}: perda de {pt(perda,2)}%/semana, abaixo do ritmo seguro."
        else:
            status, head = "parado", f"Dia {dia} de {dias}: peso praticamente parado ({pt(perda,2)}%/semana)."
        det = f"Tendência de 14 dias: {pt(-tr['kg_sem'],2)} kg/semana [E13]."
        if proj and pl.get("viabilidade"):
            det += f" Projeção para o dia {dias}: ≈{pt(proj)} kg (peso-meta {pt(pl['viabilidade']['peso_meta_kg'])} kg)."
        elif proj:
            det += f" Projeção para o dia {dias}: ≈{pt(proj)} kg."
    # alertas
    if status == "rapido":
        al.append({"nivel": "bad", "texto": "Ritmo >1,2%/sem: aumentar ~150–250 kcal/dia; risco de perder massa magra.", "fonte": "E13"})
    elif status in ("lento", "parado"):
        al.append({"nivel": "warn", "texto": "Ritmo abaixo de 0,5%/sem: se persistir 2 semanas, reduzir ~150–250 kcal/dia ou conferir erros de registro.", "fonte": "E13"})
    elif status == "dentro":
        al.append({"nivel": "ok", "texto": "Ritmo dentro de 0,5–1,0%/sem: manter calorias.", "fonte": "E13"})
    if kp["sono_media7"] is not None:
        if kp["sono_media7"] < 7:
            al.append({"nivel": "warn", "texto": f"Sono médio de {pt(kp['sono_media7'])} h (<7 h): piora a fração de peso perdida como gordura.", "fonte": "E15"})
        else:
            al.append({"nivel": "ok", "texto": f"Sono médio de {pt(kp['sono_media7'])} h: adequado.", "fonte": "E15"})
    alvo_p = pl.get("proteina_g")
    if alvo_p and kp["proteina_media7"] is not None and kp["proteina_media7"] < 0.9 * alvo_p:
        al.append({"nivel": "warn", "texto": f"Proteína média {pt(kp['proteina_media7'],0)} g contra alvo de {alvo_p} g.", "fonte": "E14"})
    dores = [r.get("dor") for r in regs[-3:] if r.get("dor") is not None]
    if len(dores) == 3 and min(dores) >= 4:
        al.append({"nivel": "bad", "texto": "Dor ≥4/10 por 3 registros seguidos: pare o exercício envolvido e procure avaliação profissional.", "fonte": "metricas"})
    for campo, nome in (("flexoes_max", "flexões"), ("rodinha_max", "rodinha"), ("barra_max", "barra")):
        v = [r[campo] for r in regs if r.get(campo)]
        if len(v) >= 3 and v[-1] <= 0.9 * v[-3] and v[-2] < v[-3]:
            al.append({"nivel": "warn", "texto": f"Teste de {nome} caiu ≥10% em dois testes seguidos: dormir/comer mais e 2–3 dias leves antes de cortar mais calorias.", "fonte": "E19"})
    bf, ffm = d["perfil"].get("gordura_pct"), pl.get("massa_magra_kg")
    cal7 = media([r.get("calorias") for r in u7])
    if ffm and cal7:
        run7 = sum(r.get("corrida_km") or 0 for r in u7) * float(p["peso_kg"]) * KCAL_KG_KM / 7
        ea = (cal7 - run7) / ffm
        kp["ea"] = ea
        if ea < 30:
            al.append({"nivel": "bad", "texto": f"Disponibilidade de energia ≈{pt(ea,0)} kcal/kg MM/dia (<30): aumentar calorias.", "fonte": "E19"})
    if not al:
        al.append({"nivel": "ok", "texto": "Sem alertas com os dados disponíveis.", "fonte": ""})
    return {"dia": dia, "status": status, "headline": head, "detalhe": det, "alertas": al, "kpis": kp, "projecao_peso_final": proj}


# ---------- escrita de notas ----------
def nota_diaria(b, r, av):
    fm = ["---", "tipo: diario", f"data: {r['data']}"] + [f"{k}: {r[k]}" for k in CAMPOS if r.get(k) not in (None, "") and k != "obs"] + ["---"]
    corpo = [f"# Diário {r['data']}", "",
             f"- Peso: {pt(r.get('peso_kg'),1)} kg | Cintura: {pt(r.get('cintura_cm'),1)} cm | Sono: {pt(r.get('sono_h'),1)} h",
             f"- Proteína: {pt(r.get('proteina_g'),0)} g | Calorias: {pt(r.get('calorias'),0)} | Corrida: {pt(r.get('corrida_km'),1)} km",
             f"- Testes: flexões {r.get('flexoes_max') or '–'} | rodinha {r.get('rodinha_max') or '–'} | barra {r.get('barra_max') or '–'}",
             f"- Séries duras: {r.get('series_duras') or '–'} (RIR {r.get('rir') if r.get('rir') is not None else '–'}) | Dor {r.get('dor') if r.get('dor') is not None else '–'}/10 | Energia {r.get('energia') if r.get('energia') is not None else '–'}/10",
             "", "## Leitura do dia", f"{av['headline']} {av['detalhe']}".strip(), ""]
    corpo += [f"- {a['texto']} [{a['fonte']}]" if a["fonte"] else f"- {a['texto']}" for a in av["alertas"]]
    if r.get("obs"):
        corpo += ["", "## Observações", r["obs"]]
    escrever(b / "Diario" / f"{r['data']}.md", "\n".join(fm + corpo) + "\n")


def painel_md(b, d, av):
    pl = d.get("plano") or {}
    k = av["kpis"]
    t = ["---", "tipo: painel", f"atualizado: {date.today().isoformat()}", "---", "# Painel — Definição em 30 dias", "",
         "[Abrir Painel.html](Painel.html) (clique com o botão direito e abra no navegador)", "",
         f"**{av['headline']}**", av["detalhe"], "",
         "| Métrica | Valor |", "|---|---|",
         f"| Peso (média 7 d) | {pt(k['peso_media7'],1)} kg |", f"| Taxa recente | {pt(k['taxa_pct_sem'],2)} %/sem |",
         f"| Sono (média 7 d) | {pt(k['sono_media7'],1)} h |", f"| Proteína (média 7 d) | {pt(k['proteina_media7'],0)} g |",
         f"| Corrida (7 d) | {pt(k['km_7d'],1)} km |", f"| Calorias alvo | {pt(pl.get('calorias_alvo'),0)} |",
         "", "## Alertas"] + [f"- ({a['nivel']}) {a['texto']}" for a in av["alertas"]]
    if d.get("demo"):
        t.insert(5, "> Dados de exemplo. Não são seus.")
    escrever(b / "Painel.md", "\n".join(t) + "\n")


def plano_md(b, d, pl):
    p = d["perfil"]
    if pl.get("erro"):
        escrever(b / "Plano.md", f"# Plano\n\nSem dados: faltam {', '.join(pl['faltando'])}. Rode `perfil` e depois `calcular`.\n")
        return
    v = pl.get("viabilidade")
    t = ["---", "tipo: plano", f"inicio: {p.get('inicio')}", "---", "# Plano de 30 dias", "", "## Veredito",
         v["texto"] if v else "Sem % de gordura informado: não afirmo viabilidade. " + " ".join(pl["avisos"]), "",
         "## Números de partida (calibrar pelo peso real em 10–14 dias [E21])",
         "| Item | Valor |", "|---|---|",
         f"| TMB (Mifflin-St Jeor) [E22] | {pl['tmb']} kcal |", f"| Corrida (≈1 kcal/kg/km) [E17] | {pl['corrida_kcal_dia']} kcal/dia |",
         f"| Gasto total estimado | {pl['gasto_total']} kcal |", f"| Déficit | {pl['deficit']} kcal/dia (≈{pt(pl['taxa_efetiva_pct_sem'],2)} %/sem) [E13] |",
         f"| **Calorias alvo** | **{pl['calorias_alvo']} kcal** |", f"| Proteína [E14] | {pl['proteina_g']} g ({pt(pl['proteina_gkg'])} g/kg) |",
         f"| Gordura / Carboidrato | {pl['gordura_g']} g / {pl['carbo_g']} g |",
         f"| Disponibilidade de energia [E19] | {pt(pl['ea_kcal_kg_mm'],0)} kcal/kg MM |", ""]
    t += [f"- {a}" for a in pl["avisos"]]
    t += ["", "## Semana-modelo", "Ver `references/protocolo-treino.md` (Ter/Qui/Sáb calistenia; Seg/Qua/Sex/Dom corrida)."]
    escrever(b / "Plano.md", "\n".join(t) + "\n")


# ---------- comandos ----------
def cmd_init(a):
    b = base(a)
    for s in ("Diario", "Semanal", "_dados"):
        (b / s).mkdir(parents=True, exist_ok=True)
    if (b / "_dados" / "dados.json").exists() and not a.forcar:
        print("dados.json já existe; nada alterado (use --forcar para recriar).")
    else:
        pf = json.loads(json.dumps(PERFIL))
        pf["inicio"] = date.today().isoformat()
        salvar(b, {"perfil": pf, "plano": {}, "registros": []})
        print(f"Criado {b}")
    print("Próximo passo: `perfil` com peso, altura, idade, sexo, gordura estimada, meta e km/semana.")


def cmd_perfil(a):
    b = base(a)
    d = carregar(b)
    p = d["perfil"]
    m = {"peso": "peso_kg", "altura": "altura_cm", "idade": "idade", "sexo": "sexo", "gordura": "gordura_pct",
         "metodo": "gordura_metodo", "meta_gordura": "meta_gordura_pct", "inicio": "inicio", "dias": "dias", "taxa": "taxa_alvo_pct_sem"}
    for k, dest in m.items():
        v = getattr(a, k)
        if v is not None:
            p[dest] = v
    if a.km_semana is not None:
        p["corrida"]["km_semana"] = a.km_semana
    if a.longao is not None:
        p["corrida"]["longao_km"] = a.longao
    if a.conta_calorias is not None:
        p["conta_calorias"] = a.conta_calorias == "sim"
    salvar(b, d)
    print(json.dumps(p, ensure_ascii=False, indent=1))


def cmd_calcular(a):
    b = base(a)
    d = carregar(b)
    d["plano"] = calc_plano(d["perfil"])
    salvar(b, d)
    plano_md(b, d, d["plano"])
    print(json.dumps(d["plano"], ensure_ascii=False, indent=1))


def cmd_log(a):
    b = base(a)
    d = carregar(b)
    dia = a.data or date.today().isoformat()
    novo = {"data": dia}
    for c in CAMPOS:
        v = getattr(a, c, None)
        if v is not None:
            novo[c] = v
    regs = d.setdefault("registros", [])
    ex = next((r for r in regs if r["data"] == dia), None)
    if ex:
        ex.update(novo)
        novo = ex
    else:
        regs.append(novo)
    d["avaliacao"] = avaliar(d)
    salvar(b, d)
    nota_diaria(b, novo, d["avaliacao"])
    painel_md(b, d, d["avaliacao"])
    print(d["avaliacao"]["headline"], d["avaliacao"]["detalhe"])
    for al in d["avaliacao"]["alertas"]:
        print(f"[{al['nivel']}] {al['texto']}")


def cmd_semana(a):
    b = base(a)
    d = carregar(b)
    regs = regs_ord(d)
    if not regs:
        sys.exit("Sem registros.")
    ini = date.fromisoformat(d["perfil"]["inicio"])
    sem = lambda r: (date.fromisoformat(r["data"]) - ini).days // 7 + 1
    n = a.semana or sem(regs[-1])
    atual = [r for r in regs if sem(r) == n]
    ant = [r for r in regs if sem(r) == n - 1]
    av = avaliar(d)
    d["avaliacao"] = av
    salvar(b, d)
    campos = [("peso_kg", "Peso médio (kg)", 1), ("cintura_cm", "Cintura (cm)", 1), ("sono_h", "Sono (h)", 1),
              ("proteina_g", "Proteína (g)", 0), ("calorias", "Calorias", 0)]
    t = ["---", "tipo: semanal", f"semana: {n}", "---", f"# Semana {n}", "", f"**{av['headline']}** {av['detalhe']}", "",
         "| Métrica | Esta semana | Anterior |", "|---|---|---|"]
    for k, nome, dec in campos:
        t.append(f"| {nome} | {pt(media([r.get(k) for r in atual]),dec)} | {pt(media([r.get(k) for r in ant]),dec)} |")
    t.append(f"| Corrida (km) | {pt(sum(r.get('corrida_km') or 0 for r in atual),1)} | {pt(sum(r.get('corrida_km') or 0 for r in ant),1)} |")
    for k, nome in (("flexoes_max", "Flexões (máx)"), ("rodinha_max", "Rodinha (máx)"), ("barra_max", "Barra (máx)")):
        t.append(f"| {nome} | {max([r.get(k) or 0 for r in atual] or [0]) or '–'} | {max([r.get(k) or 0 for r in ant] or [0]) or '–'} |")
    t += ["", "## Decisões da semana"] + [f"- ({x['nivel']}) {x['texto']} [{x['fonte']}]" for x in av["alertas"]]
    escrever(b / "Semanal" / f"Semana-{n}.md", "\n".join(t) + "\n")
    painel_md(b, d, av)
    print("\n".join(t))


def cmd_painel(a):
    b = base(a)
    d = carregar(b)
    if not d.get("plano"):
        d["plano"] = calc_plano(d["perfil"])
    d["avaliacao"] = avaliar(d)
    salvar(b, d)
    tpl = (RAIZ / "assets" / "painel_template.html").read_text(encoding="utf-8")
    js = json.dumps(d, ensure_ascii=False).replace("</", "<\\/")
    escrever(b / "Painel.html", tpl.replace("__DADOS__", js))
    painel_md(b, d, d["avaliacao"])
    print(f"Painel gerado: {b / 'Painel.html'}")


def cmd_demo(a):
    random.seed(7)
    b = base(a)
    hoje = date.today()
    ini = hoje - timedelta(days=16)
    p = json.loads(json.dumps(PERFIL))
    p.update({"nome": "Exemplo", "idade": 28, "altura_cm": 177, "peso_kg": 70.4, "gordura_pct": 16.0,
              "gordura_metodo": "estimativa visual", "inicio": ini.isoformat(), "meta_gordura_pct": 12.0})
    p["corrida"]["km_semana"] = 30
    regs = []
    for i in range(17):
        dt = ini + timedelta(days=i)
        r = {"data": dt.isoformat(), "peso_kg": round(70.4 - 0.075 * i + random.uniform(-0.35, 0.35), 1),
             "sono_h": round(random.uniform(5.6, 7.9), 1), "proteina_g": random.randint(112, 152),
             "calorias": random.randint(2050, 2350), "energia": random.randint(5, 8), "dor": random.randint(0, 3),
             "series_duras": random.choice([0, 0, 9, 10, 12])}
        r["corrida_km"] = 10 if i % 7 == 6 else (random.choice([5, 6, 6.5, 8]) if i % 2 == 0 else 0)
        if i in (0, 7, 14):
            r.update({"cintura_cm": [83.0, 82.2, 81.4][i // 7], "flexoes_max": [32, 36, 38][i // 7],
                      "rodinha_max": [10, 12, 14][i // 7], "barra_max": [9, 9, 10][i // 7]})
        regs.append(r)
    d = {"perfil": p, "registros": regs, "demo": True}
    d["plano"] = calc_plano(p)
    salvar(b, d)
    plano_md(b, d, d["plano"])
    for r in regs:
        nota_diaria(b, r, avaliar({**d, "registros": [x for x in regs if x["data"] <= r["data"]]}))
    cmd_painel(a)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--notas", default=None, help="caminho da pasta notas do Obsidian (ou NOTAS_DIR)")
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("init"); s.add_argument("--forcar", action="store_true")
    s = sp.add_parser("perfil")
    for k, t in (("peso", float), ("altura", float), ("idade", int), ("sexo", str), ("gordura", float), ("metodo", str),
                 ("meta_gordura", float), ("inicio", str), ("dias", int), ("taxa", float), ("km_semana", float), ("longao", float)):
        s.add_argument("--" + k.replace("_", "-"), dest=k, type=t)
    s.add_argument("--conta-calorias", dest="conta_calorias", choices=["sim", "nao"])
    sp.add_parser("calcular")
    s = sp.add_parser("log"); s.add_argument("--data")
    for c in CAMPOS:
        s.add_argument("--" + c.replace("_", "-").replace("-kg", "").replace("-cm", "").replace("-h", "").replace("-g", ""),
                       dest=c, type=str if c == "obs" else float)
    s = sp.add_parser("semana"); s.add_argument("--semana", type=int)
    sp.add_parser("painel")
    sp.add_parser("demo")
    a = ap.parse_args()
    {"init": cmd_init, "perfil": cmd_perfil, "calcular": cmd_calcular, "log": cmd_log, "semana": cmd_semana,
     "painel": cmd_painel, "demo": cmd_demo}[a.cmd](a)


if __name__ == "__main__":
    main()
