# Research — EconObs FX PTAX

## 1. Background

EconObs FX PTAX is an experimental research project within **EconObs — Financial Intelligence & Economic Observation**.

The project investigates the engineering of automated systems for collecting, preserving, and processing economic and financial indicators from public data sources.

Foreign exchange rates are fundamental macro-financial indicators. Their systematic collection provides a practical starting point for studying data acquisition, historical consistency, source traceability, and reproducible observation.

The Brazilian Central Bank (BCB) provides historical exchange rate quotations through its PTAX OData service, making it a suitable source for an initial local research implementation.

## 2. Research Objective

The primary objective is to establish a minimal and reproducible process for collecting foreign exchange rate data from the BCB PTAX API.

The initial research question is:

**How can publicly available financial data be collected and preserved in a transparent, traceable, and reproducible manner using a minimal software architecture?**

The project initially focuses on:

- Automated data acquisition.
- Preservation of original source responses.
- Identification of collection events.
- Separation between raw data and processed data.
- Foundations for subsequent data validation and standardization.

## 3. Scope of the Initial MVP

The first implementation deliberately limits its responsibilities to two operations:

1. Retrieving exchange rate quotations from the BCB API.
2. Persisting the original HTTP response as a local JSON snapshot.

Supported currencies:

| Currency | ISO Code |
|---|---|
| US Dollar | USD |
| Euro | EUR |

The initial implementation does not perform normalization, deduplication, aggregation, or analytical processing.

This restriction is intentional: the first objective is to establish a reliable acquisition and preservation mechanism before introducing additional processing complexity.

## 4. Data Source

**Provider:** Banco Central do Brasil (BCB)

**Service:** PTAX OData API

**Endpoint:** `CotacaoMoedaPeriodo`

Official documentation:

https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/swagger-ui3

The endpoint accepts a currency identifier and a date interval, returning the corresponding quotation records in JSON format.

Relevant fields include:

| Field | Description |
|---|---|
| `cotacaoCompra` | Purchase quotation |
| `cotacaoVenda` | Selling quotation |
| `dataHoraCotacao` | Quotation timestamp |
| `tipoBoletim` | Bulletin classification |

The complete API response is preserved, including its OData metadata and returned records.

## 5. Collection Methodology

The collection process follows four distinct steps.

### 5.1 Request construction

The collector builds the API request using:

- Currency code.
- Initial date.
- Final quotation date.
- JSON response format.

### 5.2 Data acquisition

An HTTP GET request retrieves the response from the BCB service.

The implementation uses Python's standard library and a configurable request timeout.

### 5.3 Snapshot identification

Each collection receives a filename containing:

- Currency.
- Requested date interval.
- Collection timestamp in UTC.

This allows multiple collection events for the same historical period to coexist without overwriting previous snapshots.

### 5.4 Raw persistence

The response is written directly to the local filesystem as a JSON snapshot.

The collector preserves the original response bytes rather than parsing and serializing the payload again.

This approach avoids unnecessary modifications to the source representation.

## 6. Architecture

The initial implementation follows a deliberately minimal architecture.

```text
                 BCB PTAX API
                      |
                      v
                build_url()
                      |
                      v
                fetch_raw()
                      |
                      v
              build_filename()
                      |
                      v
                save_raw()
                      |
                      v
                data/raw/
                 JSON files
```

The implementation separates deterministic operations from external side effects.

| Function | Responsibility | Pure |
|---|---|---|
| `build_url()` | Construct API URL | Yes |
| `fetch_raw()` | Retrieve HTTP response | No |
| `build_filename()` | Generate snapshot filename | Yes |
| `save_raw()` | Persist response bytes | No |
| `collect()` | Coordinate collection | No |

This separation facilitates independent testing and future extension.


### 6.1 Project Structure

```text
econobs-fx-ptax/
├── README.md
├── RESEARCH.md
├── requirements.txt
├── .gitignore
├── src/
│   └── econobs_fx/
│       ├── __init__.py
│       └── collector.py
└── data/
    └── raw/
```

## 7. Raw Data Preservation

The raw layer is the first stage of the proposed data architecture.

Its primary responsibility is to preserve source information before any transformation takes place.

Initial storage:

```text
data/
└── raw/
    ├── ptax_USD_*.json
    └── ptax_EUR_*.json
```

Snapshots are treated as immutable collection artifacts.

The collector uses exclusive file creation to prevent accidental overwriting.

Future versions may introduce additional metadata, integrity hashes, and collection manifests.

## 8. Shared Data Contract

The broader EconObs ecosystem requires standardized interfaces between independent projects.

The proposed shared artifact is:

`econobs-indicators-schema`

The initial PTAX indicator is:

`fx_ptax_usd_brl`

The future Silver layer is expected to expose a standardized dataset containing:

- `dataHoraCotacao`
- `cotacaoCompra`
- `cotacaoVenda`
- `source_snapshot`
- `ingested_at`

The contract will define field types, required attributes, timestamp semantics, and versioning rules.

The EconObs collector will be responsible for producing standardized indicators. Downstream projects, such as CoinSnark, will consume those indicators without modifying the original dataset.

The contract is a planned integration and is not implemented in the initial MVP.

## 9. Technical Constraints and Limitations

The initial implementation has the following limitations:

- No automatic scheduling.
- No retry or backoff mechanism.
- No OData pagination.
- No automatic date-range chunking.
- No data normalization.
- No deduplication.
- No integrity validation.
- No database integration.
- No Bronze or Silver layers.
- No automated cross-source correlation.

Large historical queries must be treated carefully until pagination and response completeness are implemented.

The timestamp semantics returned by the BCB must also be verified before defining a standardized UTC representation in the Silver layer.

## 10. Development Roadmap

| Version | Research and Engineering Objective |
|---|---|
| 0.1 | Raw API collection and JSON persistence |
| 0.2 | Bronze layer and structural validation |
| 0.3 | Silver layer and shared data contract |
| 0.4 | Integrity, consistency, and reproducibility tests |
| 0.5 | Exploratory notebooks and indicator analysis |
| 0.6 | Additional macro-financial data sources |

Each stage should introduce new capabilities without compromising the preservation of previously collected raw data.

## 11. Research Principles

The project follows these principles:

- **Reproducibility:** Collection procedures should be documented and repeatable.
- **Traceability:** Processed indicators should remain traceable to their original source snapshots.
- **Transparency:** Data transformations and assumptions should be explicit.
- **Minimalism:** Architectural complexity should be introduced only when justified.
- **Resilience:** Collection systems should account for external API changes and availability issues as the project matures.
- **Interoperability:** Standardized indicators should be consumable by independent research and software projects.

## 12. Expected Outcome

The initial expected outcome is a small, functional, and reproducible data collector.

Beyond the software itself, the project establishes the foundations for studying automated financial observation pipelines and the relationship between raw source evidence, standardized indicators, and analytical outputs.

---

**EconObs — Financial Intelligence & Economic Observation**

Independent research in automated data collection, financial indicators, and reproducible economic observation.
