"""Ponto de entrada do worker de análise. Escreve o relatório em JSON na saída padrão.

Uso: python -m analise CAMINHO --limite-bytes N --aapt aapt --apksigner apksigner --clamscan clamscan
"""

import argparse
import json
import sys

from analise.passos import analisar


def main(argumentos=None):
    parser = argparse.ArgumentParser(description="Análise técnica de um APK, sem o executar.")
    parser.add_argument("caminho")
    parser.add_argument("--limite-bytes", type=int, required=True)
    parser.add_argument("--aapt", required=True)
    parser.add_argument("--apksigner", required=True)
    parser.add_argument("--clamscan", required=True)
    parser.add_argument("--bd-clamav", default=None)
    parser.add_argument("--timeout", type=int, default=120)
    args = parser.parse_args(argumentos)

    relatorio = analisar(
        args.caminho,
        limite_bytes=args.limite_bytes,
        aapt=args.aapt,
        apksigner=args.apksigner,
        clamscan=args.clamscan,
        base_de_dados=args.bd_clamav,
        timeout=args.timeout,
    )
    json.dump(relatorio, sys.stdout, ensure_ascii=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
