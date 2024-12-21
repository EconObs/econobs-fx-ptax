[EN](./README.md)  |  [PT](./README.pt.md)

[![Licença](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)

# EconObs FX PTAX

**Minimal BCB PTAX Data Collector**

A local-first Python collector for retrieving and preserving foreign exchange rate quotations published by the Brazilian Central Bank (BCB).

Part of **EconObs — Financial Intelligence & Economic Observation**, an independent research initiative focused on automated economic data collection and reproducible observation.

## Features

- Retrieves USD and EUR exchange rate quotations.
- Uses the official BCB PTAX OData API.
- Preserves original API responses as JSON snapshots.
- Generates timestamped collection files.
- Requires no third-party Python dependencies.

## Requirements

- Python 3.9+
- Internet connectivity

## Usage

Collect USD quotations:

```bash
PYTHONPATH=src python3 -m econobs_fx.collector \
    --currency USD \
    --start 2026-12-01 \
    --end 2026-12-18
```

Collect EUR quotations:

```bash
PYTHONPATH=src python3 -m econobs_fx.collector \
    --currency EUR \
    --start 2026-12-01 \
    --end 2026-12-18
```

Dates must use the `YYYY-MM-DD` format.

## Output

Raw JSON snapshots are stored in:

```text
data/raw/
```

Each collection generates an individual file identified by currency, requested period, and UTC collection timestamp.

## Data Source

[BCB PTAX API — Official Documentation](https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/swagger-ui3)

## :microscope: Research

See [RESEARCH.md](RESEARCH.md) for the research background, methodology, architecture, data contract, and development roadmap.

## :balance_scale: Licença

Code: Apache 2.0  
Documentation: CC BY 4.0

<br />

---

**EconObs — Financial Intelligence & Economic Observation**

<div align="center">
  <a href="https://github.com/EconObs"><img alt="Static Badge" src="https://img.shields.io/badge/-GitHub?style=social&logo=github&logoSize=auto&label=EconObs&link=https%3A%2F%2Fgithub.com%2FEconObs"></a>
  <a href="https://gitlab.com/EconObs"><img alt="Static Badge" src="https://img.shields.io/badge/-GitLab?style=social&logo=gitlab&logoSize=auto&label=EconObs&link=https%3A%2F%2Fgitlab.com%2FEconObs"></a>
</div>
