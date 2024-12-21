[EN](./README.md)  | [PT](./README.pt.md)

[![Licença](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)

# EconObs FX PTAX

**Coletor minimalista de dados PTAX do Banco Central do Brasil (BCB)**

Um coletor em Python, focado em armazenamento local, para recuperar e preservar cotações de taxas de câmbio publicadas pelo Banco Central do Brasil (BCB).

Parte do **EconObs — Inteligência Financeira e Observação Econômica**, uma iniciativa de pesquisa independente voltada para a coleta automatizada de dados econômicos e a observação reprodutível.

## Funcionalidades

- Recupera cotações de taxas de câmbio para USD e EUR.
- Utiliza a API OData oficial de PTAX do BCB.
- Preserva as respostas originais da API como *snapshots* (registros) em formato JSON.
- Gera arquivos de coleta com registro de data e hora (*timestamp*).
- Não requer dependências Python de terceiros.

## Requisitos

- Python 3.9+
- Conexão com a internet

## Uso

Coletar cotações de USD:

```bash
PYTHONPATH=src python3 -m econobs_fx.collector \
--currency USD \
--start 2026-12-01 \
--end 2026-12-18
```

Coletar cotações de EUR:

```bash
PYTHONPATH=src python3 -m econobs_fx.collector \
--currency EUR \
--start 2026-12-01 \
--end 2026-12-18
```

As datas devem seguir o formato `AAAA-MM-DD`.

## Saída

Os *snapshots* em JSON bruto são armazenados em:

```text
data/raw/
```

Cada coleta gera um arquivo individual identificado pela moeda, pelo período solicitado e pelo *timestamp* (data e hora) da coleta em UTC. ## Fonte de Dados

[API PTAX do BCB — Documentação Oficial](https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/swagger-ui3)

## :microscope: Pesquisa

Consulte [RESEARCH.md](RESEARCH.md) para obter informações sobre o contexto da pesquisa, metodologia, arquitetura, contrato de dados e roteiro de desenvolvimento.

## :balance_scale: Licença

Código: Apache 2.0
Documentação: CC BY 4.0

<br />

---

**EconObs — Inteligência Financeira e Observação Econômica**

<div align="center">
<a href="https://github.com/EconObs"><img alt="Static Badge" src="https://img.shields.io/badge/-GitHub?style=social&logo=github&logoSize=auto&label=EconObs&link=https%3A%2F%2Fgithub.com%2FEconObs"></a>
<a href="https://gitlab.com/EconObs"><img alt="Static Badge" src="https://img.shields.io/badge/-GitLab?style=social&logo=gitlab&logoSize=auto&label=EconObs&link=https%3A%2F%2Fgitlab.com%2FEconObs"></a>
</div>
