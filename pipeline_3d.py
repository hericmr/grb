#!/usr/bin/env python3
"""Orquestrador CLI da pipeline Cartografia Social -> Nano Banana -> Santos3D."""

from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
CSV_PATH = BASE / "locais_cartografia_3d.csv"
MARCOS_DIR = BASE / "marcos_3d"
NB_DIR = BASE / "referencias" / "nano_banana"
ESTILO_REF = BASE / "Cine-Arte-Posto-4.png"
FILA = BASE / "fila_locais.json"
ESTADOS = ("para aprovar", "refazer", "na fila", "falta foto", "pronto")
# Já entraram no jogo por outro caminho, mas o CSV ainda os mostra como pendentes.
PRONTOS_FORA_DO_CSV = {"ponte-pensil-de-sao-vicente", "ilha-urubuquecaba"}
# O site é público: acolhimento, violência, HIV e residências terapêuticas não viram lugar do jogo.
SENSIVEL = re.compile(r"acolh|abrigo|albergue|viol[eê]n|v[ií]tima|\bHIV\b|aids|residência terapêutica|rep[úu]blica|CREAS|centro pop|seacolhe|seabrigo", re.I)


def ler_csv() -> list[dict]:
    with CSV_PATH.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def cmd_status(_args) -> None:
    rows = ler_csv()
    print(f"Total de locais no CSV: {len(rows)}")
    print("  status_nano_banana:", dict(Counter(r["status_nano_banana"] for r in rows)))
    print("  status_3d:         ", dict(Counter(r["status_3d"] for r in rows)))
    print("  prioridade:        ", dict(Counter(r["prioridade"] for r in rows)))
    print("\nMarcos declarativos em marcos_3d/:")
    for p in sorted(MARCOS_DIR.glob("*.json")):
        print("  -", p.name)
    print("\nNo jogo (status_3d=ja_no_jogo):")
    for r in rows:
        if r["status_3d"] == "ja_no_jogo":
            print(f"  #{r['id_cartografia']:>3} {r['titulo']:<44} -> {r['arquivo_modelo_3d']}")


def cmd_selecionar(args) -> None:
    rows = ler_csv()
    filtrados = [
        r for r in rows
        if r["elegivel_3d"] == "sim"
        and r["status_3d"] == "pendente"
        and (not args.prioridade or r["prioridade"] == args.prioridade)
        and (not args.com_foto or r["tem_foto_ref"] == "sim")
    ]
    for r in filtrados[: args.limite]:
        print(
            f"#{r['id_cartografia']:>3} | {r['slug_asset']:<36} | {r['bairro']:<18} | "
            f"foto={r['tem_foto_ref']} | {r['largura_m']}x{r['profundidade_m']}x{r['altura_m']}m ({r['fonte_dimensoes']})"
        )
    print(f"\nExibindo {min(len(filtrados), args.limite)} de {len(filtrados)} elegíveis pendentes.")


def ler_fila() -> dict:
    return json.loads(FILA.read_text(encoding="utf-8")) if FILA.exists() else {}


def gravar_fila(fila: dict) -> None:
    FILA.write_text(json.dumps(fila, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def cmd_fila(args) -> None:
    """Atualiza a fila com os marcos e lugares de cultura do CSV e mostra a lista."""
    fila = ler_fila()
    for r in ler_csv():
        slug, no_jogo = r["slug_asset"], r["status_3d"] == "ja_no_jogo" or r["slug_asset"] in PRONTOS_FORA_DO_CSV
        if slug in fila or r["elegivel_3d"] != "sim" or r["prioridade"][:1] not in "12":
            continue
        if r["categoria"] in ("assistencia", "saude", "comunidades") and SENSIVEL.search(r["titulo"] + " " + r["resumo_descricao"]):
            continue
        fila[slug] = {"nome": r["titulo"], "estado": "pronto" if no_jogo else "na fila" if r["tem_foto_ref"] == "sim" else "falta foto", "nota": ""}
    for p in sorted(MARCOS_DIR.glob("*.json")):
        if p.stem not in fila:
            fila[p.stem] = {"nome": json.loads(p.read_text(encoding="utf-8"))["titulo"], "estado": "pronto", "nota": ""}
    gravar_fila(fila)
    for estado in ESTADOS:
        itens = [(s, i) for s, i in fila.items() if i["estado"] == estado]
        if itens and (args.tudo or estado not in ("pronto", "falta foto")):
            print(f"\n{estado.upper()} ({len(itens)})")
            for s, i in itens:
                print(f"  {i['nome']}  [{s}]" + (f"\n      {i['nota']}" if i["nota"] else ""))
    print("\n" + ", ".join(f"{n} {e}" for e, n in Counter(i["estado"] for i in fila.values()).most_common()))


def item_da_fila(fila: dict, slug: str) -> dict:
    if slug not in fila:
        raise SystemExit(f"{slug} não está na fila. Rode: python3 pipeline_3d.py fila --tudo")
    return fila[slug]


def cmd_aprovar(args) -> None:
    fila = ler_fila()
    item = item_da_fila(fila, args.slug)
    if item["estado"] != "para aprovar":
        raise SystemExit(f"{item['nome']} está como \"{item['estado']}\". Só dá para aprovar o que já foi mostrado.")
    item.update(estado="pronto", nota="")
    gravar_fila(fila)
    print(item["nome"], "aprovado.")


def cmd_refazer(args) -> None:
    fila = ler_fila()
    item = item_da_fila(fila, args.slug)
    item.update(estado="refazer", nota=" ".join(args.nota))
    gravar_fila(fila)
    print(item["nome"], "volta para a fila:", item["nota"])


def cmd_entregar(args) -> None:
    """Depois de compilar e testar: põe o lugar para a pessoa aprovar."""
    if not (MARCOS_DIR / f"{args.slug}.json").exists():
        raise SystemExit(f"Falta marcos_3d/{args.slug}.json")
    fila = ler_fila()
    item_da_fila(fila, args.slug).update(estado="para aprovar", nota=" ".join(args.nota))
    gravar_fila(fila)


def cmd_guardar(args) -> None:
    """Antes de refazer: guarda o modelo atual como versão no editor de monumentos."""
    atual = MARCOS_DIR / f"{args.slug}.json"
    spec = json.loads(atual.read_text(encoding="utf-8"))
    pasta = MARCOS_DIR / "versoes" / args.slug
    pasta.mkdir(parents=True, exist_ok=True)
    n = 1
    while (pasta / f"antiga-{n}.json").exists():
        n += 1
    (pasta / f"antiga-{n}.json").write_text(json.dumps({"titulo": f"Antiga {n}", "pecas": spec["pecas"], "colisao": spec.get("colisao", [])}, ensure_ascii=False), encoding="utf-8")
    print(f"Guardado em marcos_3d/versoes/{args.slug}/antiga-{n}.json")


def cmd_plantas(args) -> None:
    subprocess.run([sys.executable, str(BASE / "gerar_planta_local.py"), *args.ids], check=True)


def cmd_brief(args) -> None:
    rows = ler_csv()
    alvo = [r for r in rows if r["id_cartografia"] == args.id or r["slug_asset"] == args.id]
    if not alvo:
        raise SystemExit(f"Local não encontrado: {args.id}")
    r = alvo[0]
    planta = NB_DIR / f"{r['slug_asset']}-planta.png"
    print(f"=== #{r['id_cartografia']} — {r['titulo']} ({r['bairro']}) ===")
    print(f"Posição no jogo: X={r['x_jogo']} Y={r['y_jogo']} Z={r['z_jogo']} | frente={r['frente_graus']}° ({r['rua_proxima']})")
    print(f"Dimensões:       {r['largura_m']} × {r['profundidade_m']} × {r['altura_m']} m ({r['fonte_dimensoes']})")
    print("Referências recomendadas para Nano Banana:")
    print(f"  1) Foto real:    {r['fotos_ref'] or '(sem foto — usar ' + r['url_mapillary'] + ')'}")
    print(f"  2) Planta/mapa:  {planta} ({'OK' if planta.exists() else 'rode: python3 pipeline_3d.py plantas ' + r['id_cartografia']})")
    print(f"  3) Estilo jogo:  {ESTILO_REF}")
    print(f"Saída esperada:  {BASE / r['arquivo_ref_nb']}")
    print("\nPrompt base do CSV:\n" + r["prompt_nano_banana"])


def cmd_compilar(_args) -> None:
    subprocess.run([sys.executable, str(BASE / "compilar_marcos.py")], check=True)


def cmd_validar(_args) -> None:
    subprocess.run(["make", "-C", str(BASE), "santos"], check=True)
    subprocess.run(["make", "-C", str(BASE), "teste"], check=True)
    subprocess.run(["make", "-C", str(BASE), "teste-grafico"], check=True)


def main() -> None:
    p = argparse.ArgumentParser(description="Pipeline 3D Santos3D")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status", help="Mostra resumo do CSV e dos marcos no jogo").set_defaults(func=cmd_status)

    ps = sub.add_parser("selecionar", help="Lista próximos candidatos elegíveis")
    ps.add_argument("--prioridade", default="1_marco_iconico")
    ps.add_argument("--com-foto", action="store_true")
    ps.add_argument("--limite", type=int, default=15)
    ps.set_defaults(func=cmd_selecionar)

    pf = sub.add_parser("fila", help="Mostra a fila de lugares para fazer, refazer e aprovar")
    pf.add_argument("--tudo", action="store_true", help="inclui os prontos e os que não têm foto")
    pf.set_defaults(func=cmd_fila)
    for nome, func, ajuda in (("aprovar", cmd_aprovar, "Aprova um lugar mostrado"), ("guardar", cmd_guardar, "Guarda o modelo atual antes de refazer"),
                              ("refazer", cmd_refazer, "Devolve um lugar à fila, com o que está errado"), ("entregar", cmd_entregar, "Põe um lugar pronto para aprovação")):
        px = sub.add_parser(nome, help=ajuda)
        px.add_argument("slug")
        if nome in ("refazer", "entregar"):
            px.add_argument("nota", nargs="*")
        px.set_defaults(func=func)

    pp = sub.add_parser("plantas", help="Gera plantas técnicas e mapas de contexto")
    pp.add_argument("ids", nargs="+")
    pp.set_defaults(func=cmd_plantas)

    pb = sub.add_parser("brief", help="Mostra referências e prompt prontos para Nano Banana")
    pb.add_argument("id")
    pb.set_defaults(func=cmd_brief)

    sub.add_parser("compilar", help="Compila marcos_3d/*.json -> marcos_gerados.h + texturas + CSV").set_defaults(func=cmd_compilar)
    sub.add_parser("validar", help="Executa make santos, make teste e make teste-grafico").set_defaults(func=cmd_validar)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
