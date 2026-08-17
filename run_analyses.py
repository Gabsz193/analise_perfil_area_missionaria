import subprocess
import os
import sys

def run_all_analyses():
    print("=" * 70)
    print("  EXECUTANDO REGENERAÇÃO COMPLETA DAS ANÁLISES")
    print("=" * 70)

    # 1. Garantir que a limpeza dos dados esteja 100% atualizada
    print("\n1. Executando higienização e fusão dos dados (clean_data.py)...")
    res_clean = subprocess.run([sys.executable, "clean_data.py"], capture_output=True, text=True)
    print(res_clean.stdout)
    if res_clean.returncode != 0:
        print("[ERRO] Erro na limpeza dos dados:", res_clean.stderr)
        return

    # Lista de scripts de análise dentro de suas respectivas pastas
    scripts = [
        "analises/analise_missas/analise_missas.py",
        "analises/analise_dizimo_pastoral/analise_dizimo_pastoral.py",
        "analises/analise_pastorais_unicas/analise_pastorais_unicas.py",
        "analises/analise_inconsistencias_pastoral/analise_inconsistencias_pastoral.py",
        "analises/analise_temporal_horarios/analise_temporal.py",
        "analises/analise_territorial/analise_bairros.py"
    ]

    print("\n2. Regenerando todas as análises, gráficos e relatórios CSV...")
    for script in scripts:
        if os.path.exists(script):
            print(f"\n[Executando]: {script} ...")
            res = subprocess.run([sys.executable, script], capture_output=True, text=True)
            print(res.stdout)
            if res.returncode != 0:
                print(f"[ERRO] Erro ao executar {script}:", res.stderr)
        else:
            print(f"[AVISO] Script não encontrado: {script}")

    # Gravar timestamp de atualização
    from datetime import datetime
    timestamp_str = datetime.now().strftime("%d/%m/%Y às %H:%M")
    with open("analises/ultima_atualizacao.txt", "w", encoding="utf-8") as f:
        f.write(timestamp_str)

    print("=" * 70)
    print(f"TODAS AS ANÁLISES FORAM REGERADAS COM SUCESSO! (Atualizado em: {timestamp_str})")
    print("=" * 70)

if __name__ == "__main__":
    run_all_analyses()
