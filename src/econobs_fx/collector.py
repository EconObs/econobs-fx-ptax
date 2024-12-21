
"""
EconObs - FX PTAX Collector
MVP 0.1.0

Responsabilidade:
Consultar a API PTAX do Banco Central e armazenar
a resposta HTTP original em formato JSON.

Sem transformação ou processamento dos dados.
"""

import argparse
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


# ---------------------------------------------------------
# 1. CONFIGURAÇÕES
# ---------------------------------------------------------

BASE_URL = (
    "https://olinda.bcb.gov.br/olinda/servico/"
    "PTAX/versao/v1/odata/"
    "CotacaoMoedaPeriodo("
    "moeda=@moeda,"
    "dataInicial=@dataInicial,"
    "dataFinalCotacao=@dataFinalCotacao)"
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / "data" / "raw"

TIMEOUT = 30

SUPPORTED_CURRENCIES = ("USD", "EUR")


# ---------------------------------------------------------
# 2. CONSTRUÇÃO DA CONSULTA
# ---------------------------------------------------------

def build_url(currency, start_date, end_date):
    """
    Constrói a URL da API PTAX.

    Função pura:
    - Não acessa a rede.
    - Não altera arquivos.
    - Sempre produz a mesma URL para os mesmos argumentos.
    """

    currency = currency.upper()

    if currency not in SUPPORTED_CURRENCIES:
        raise ValueError(
            f"Moeda não suportada: {currency}. "
            f"Disponíveis: {', '.join(SUPPORTED_CURRENCIES)}"
        )

    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")
    except ValueError as exc:
        raise ValueError(
            "Datas devem utilizar o formato YYYY-MM-DD."
        ) from exc

    if start > end:
        raise ValueError(
            "A data inicial deve ser anterior ou igual à final."
        )

    # A API PTAX exige MM-DD-YYYY entre aspas simples.
    params = {
        "@moeda": f"'{currency}'",
        "@dataInicial": f"'{start.strftime('%m-%d-%Y')}'",
        "@dataFinalCotacao": f"'{end.strftime('%m-%d-%Y')}'",
        "$format": "json",
    }

    return f"{BASE_URL}?{urlencode(params)}"


# ---------------------------------------------------------
# 3. COLETA DOS DADOS
# ---------------------------------------------------------

def fetch_raw(url):
    """
    Executa a requisição HTTP GET.

    Retorna os bytes originais recebidos da API.
    Não interpreta nem modifica o JSON.
    """

    request = Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "EconObs-FX-PTAX/0.1.0",
        },
        method="GET",
    )

    try:
        with urlopen(request, timeout=TIMEOUT) as response:

            if response.status != 200:
                raise RuntimeError(
                    f"Resposta HTTP inesperada: {response.status}"
                )

            return response.read()

    except HTTPError as exc:
        error_body = exc.read().decode(
            "utf-8",
            errors="replace",
        )

        raise RuntimeError(
            f"Erro HTTP {exc.code}: {exc.reason}\n"
            f"URL: {exc.url}\n"
            f"Resposta do servidor: {error_body}"
        ) from exc

    except URLError as exc:
        raise RuntimeError(
            f"Falha de comunicação com o Banco Central: "
            f"{exc.reason}"
        ) from exc


# ---------------------------------------------------------
# 4. IDENTIFICAÇÃO DO SNAPSHOT
# ---------------------------------------------------------

def build_filename(currency, start_date, end_date, collected_at):
    """
    Gera um nome identificador para o arquivo bruto.

    O timestamp evita sobrescrever coletas anteriores.
    """

    timestamp = collected_at.strftime("%Y%m%dT%H%M%SZ")

    return (
        f"ptax_{currency}_"
        f"{start_date}_{end_date}_"
        f"{timestamp}.json"
    )


# ---------------------------------------------------------
# 5. PERSISTÊNCIA
# ---------------------------------------------------------

def save_raw(content, filename):
    """
    Persiste os bytes recebidos da API.

    O modo 'xb' impede sobrescrever um snapshot existente.
    """

    RAW_DIR.mkdir(parents=True, exist_ok=True)

    filepath = RAW_DIR / filename

    with filepath.open("xb") as file:
        file.write(content)

    return filepath


# ---------------------------------------------------------
# 6. ORQUESTRAÇÃO
# ---------------------------------------------------------

def collect(currency, start_date, end_date):
    """
    Coordena o processo de coleta.

    Esta função possui efeitos colaterais porque:
    - acessa a API externa;
    - grava um arquivo no sistema local.
    """

    currency = currency.upper()

    # Constrói a URL.
    url = build_url(currency, start_date, end_date)

    # Recupera a resposta original.
    raw_response = fetch_raw(url)

    # Registra o momento da coleta em UTC.
    collected_at = datetime.now(timezone.utc)

    # Define o nome do snapshot.
    filename = build_filename(
        currency,
        start_date,
        end_date,
        collected_at,
    )

    # Persiste a resposta original.
    filepath = save_raw(raw_response, filename)

    return filepath


# ---------------------------------------------------------
# 7. INTERFACE DE LINHA DE COMANDO
# ---------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="EconObs - BCB PTAX Raw Collector"
    )

    parser.add_argument(
        "--currency",
        choices=SUPPORTED_CURRENCIES,
        default="USD",
        help="Moeda a consultar (default: USD)",
    )

    parser.add_argument(
        "--start",
        required=True,
        help="Data inicial no formato YYYY-MM-DD",
    )

    parser.add_argument(
        "--end",
        required=True,
        help="Data final no formato YYYY-MM-DD",
    )

    args = parser.parse_args()

    try:
        filepath = collect(
            args.currency,
            args.start,
            args.end,
        )

        print(f"Snapshot salvo: {filepath}")

    except (ValueError, RuntimeError, OSError) as exc:
        parser.exit(
            status=1,
            message=f"Erro na coleta: {exc}\n",
        )


if __name__ == "__main__":
    main()
