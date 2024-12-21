# Pesquisa — EconObs FX PTAX

## 1. Contexto

O EconObs FX PTAX é um projeto de pesquisa experimental no âmbito do **EconObs — Inteligência Financeira e Observação Econômica**.

O projeto investiga a engenharia de sistemas automatizados para a coleta, preservação e processamento de indicadores econômicos e financeiros provenientes de fontes de dados públicas.

As taxas de câmbio são indicadores macrofinanceiros fundamentais. Sua coleta sistemática oferece um ponto de partida prático para o estudo da aquisição de dados, consistência histórica, rastreabilidade da fonte e observação reproduzível.

O Banco Central do Brasil (BCB) disponibiliza cotações históricas de taxas de câmbio por meio de seu serviço PTAX OData, tornando-o uma fonte adequada para uma implementação inicial de pesquisa local.

## 2. Objetivo da Pesquisa

O objetivo principal é estabelecer um processo mínimo e reproduzível para a coleta de dados de taxas de câmbio a partir da API PTAX do BCB.

A pergunta de pesquisa inicial é:

**Como dados financeiros disponíveis publicamente podem ser coletados e preservados de maneira transparente, rastreável e reproduzível, utilizando uma arquitetura de software mínima?**

O projeto foca, inicialmente, em:

- Aquisição automatizada de dados.
- Preservação das respostas originais da fonte.
- Identificação de eventos de coleta.
- Separação entre dados brutos e dados processados.
- Bases para a posterior validação e padronização dos dados.

## 3. Escopo do MVP Inicial

A primeira implementação limita suas responsabilidades, de forma deliberada, a duas operações:

1. Obtenção de cotações de taxas de câmbio a partir da API do BCB.
2. Persistência da resposta HTTP original como um *snapshot* (instantâneo) em formato JSON.

Moedas suportadas:

| Moeda | Código ISO |
|---|---|
| Dólar Americano | USD |
| Euro | EUR |

A implementação inicial não realiza normalização, desduplicação, agregação ou processamento analítico.

Essa restrição é intencional: o objetivo primordial é estabelecer um mecanismo confiável de aquisição e preservação antes de introduzir complexidades adicionais de processamento. ## 4. Fonte de Dados

**Provedor:** Banco Central do Brasil (BCB)

**Serviço:** API OData PTAX

**Endpoint:** `CotacaoMoedaPeriodo`

Documentação oficial:

https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/swagger-ui3

O endpoint aceita um identificador de moeda e um intervalo de datas, retornando os registros de cotação correspondentes no formato JSON.

Os campos relevantes incluem:

| Campo | Descrição |
|---|---|
| `cotacaoCompra` | Cotação de compra |
| `cotacaoVenda` | Cotação de venda |
| `dataHoraCotacao` | Data e hora da cotação |
| `tipoBoletim` | Classificação do boletim |

A resposta completa da API é preservada, incluindo seus metadados OData e os registros retornados.

## 5. Metodologia de Coleta

O processo de coleta segue quatro etapas distintas.

### 5.1 Construção da requisição

O coletor constrói a requisição à API utilizando:

- Código da moeda.
- Data inicial.
- Data final da cotação.
- Formato de resposta JSON.

### 5.2 Aquisição de dados

Uma requisição HTTP GET obtém a resposta do serviço do BCB.

A implementação utiliza a biblioteca padrão do Python e um tempo limite (timeout) configurável para a requisição.

### 5.3 Identificação do snapshot

Cada coleta recebe um nome de arquivo contendo:

- Moeda.
- Intervalo de datas solicitado.
- Data e hora da coleta em UTC.

Isso permite que múltiplas coletas referentes ao mesmo período histórico coexistam sem sobrescrever snapshots anteriores.

### 5.4 Persistência dos dados brutos

A resposta é gravada diretamente no sistema de arquivos local como um snapshot em formato JSON.

O coletor preserva os bytes originais da resposta, em vez de realizar o processamento (parsing) e a serialização do conteúdo novamente.

Essa abordagem evita modificações desnecessárias na representação original dos dados.

## 6. Arquitetura

A implementação inicial segue uma arquitetura deliberadamente minimalista.

```text
API PTAX do BCB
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
Arquivos JSON
```

A implementação separa operações determinísticas de efeitos colaterais externos.

| Função | Responsabilidade | Pura |
|---|---|---|
| `build_url()` | Construir a URL da API | Sim |
| `fetch_raw()` | Obter a resposta HTTP | Não |
| `build_filename()` | Gerar o nome do arquivo de snapshot | Sim |
| `save_raw()` | Persistir os bytes da resposta | Não |
| `collect()` | Coordenar a coleta | Não |

Essa separação facilita testes independentes e futuras expansões.

### 6.1 Estrutura do Projeto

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

## 7. Preservação de Dados Brutos

A camada de dados brutos (*raw layer*) é o primeiro estágio da arquitetura de dados proposta.

Sua responsabilidade principal é preservar as informações da fonte antes que qualquer transformação ocorra.

Armazenamento inicial:

```text
data/
└── raw/
├── ptax_USD_*.json
└── ptax_EUR_*.json
```

Os *snapshots* são tratados como artefatos de coleta imutáveis.

O coletor utiliza a criação exclusiva de arquivos para evitar sobrescritas acidentais.

Versões futuras poderão incluir metadados adicionais, *hashes* de integridade e manifestos de coleta.

## 8. Contrato de Dados Compartilhado

O ecossistema mais amplo da EconObs exige interfaces padronizadas entre projetos independentes. O artefato compartilhado proposto é:

`econobs-indicators-schema`

O indicador PTAX inicial é:

`fx_ptax_usd_brl`

Espera-se que a futura camada *Silver* exponha um conjunto de dados padronizado contendo:

- `dataHoraCotacao`
- `cotacaoCompra`
- `cotacaoVenda`
- `source_snapshot`
- `ingested_at`

O contrato definirá os tipos de campos, atributos obrigatórios, semântica de *timestamp* (marcas temporais) e regras de versionamento.

O coletor *EconObs* será responsável por produzir indicadores padronizados. Projetos subsequentes (*downstream*), como o *CoinSnark*, consumirão esses indicadores sem modificar o conjunto de dados original.

O contrato faz parte de uma integração planejada e não está implementado no MVP inicial.

## 9. Restrições e Limitações Técnicas

A implementação inicial apresenta as seguintes limitações:

- Ausência de agendamento automático.
- Ausência de mecanismos de *retry* (tentativa de reexecução) ou *backoff*.
- Ausência de paginação via OData.
- Ausência de segmentação (*chunking*) automática por intervalo de datas.
- Ausência de normalização de dados.
- Ausência de desduplicação.
- Ausência de validação de integridade.
- Ausência de integração com banco de dados.
- Ausência de camadas *Bronze* ou *Silver*.
- Ausência de correlação automatizada entre diferentes fontes.

Consultas históricas de grande volume devem ser tratadas com cautela até que a paginação e a completude das respostas sejam implementadas.

A semântica dos *timestamps* retornados pelo BCB também deve ser verificada antes de definir uma representação padronizada em UTC na camada *Silver*.

## 10. Roteiro de Desenvolvimento (*Roadmap*)

| Versão | Objetivo de Pesquisa e Engenharia |
|---|---|
| 0.1 | Coleta de dados brutos da API e persistência em JSON |
| 0.2 | Camada *Bronze* e validação estrutural |
| 0.3 | Camada *Silver* e contrato de dados compartilhado |
| 0.4 | Testes de integridade, consistência e reprodutibilidade |
| 0.5 | *Notebooks* exploratórios e análise de indicadores |
| 0.6 | Fontes adicionais de dados macrofinanceiros |

Cada etapa deve introduzir novas funcionalidades sem comprometer a preservação dos dados brutos coletados anteriormente.

## 11. Princípios de Pesquisa

O projeto segue estes princípios:

- **Reprodutibilidade:** Os procedimentos de coleta devem ser documentados e passíveis de repetição.
- **Rastreabilidade:** Os indicadores processados ​​devem permanecer rastreáveis ​​até os registros (snapshots) de sua fonte original.
- **Transparência:** As transformações de dados e as premissas adotadas devem ser explícitas.
- **Minimalismo:** A complexidade arquitetural só deve ser introduzida quando justificada.
- **Resiliência:** À medida que o projeto amadurece, os sistemas de coleta devem ser capazes de lidar com alterações em APIs externas e problemas de disponibilidade.
- **Interoperabilidade:** Os indicadores padronizados devem poder ser utilizados por outros projetos de pesquisa ou de software, de forma independente.

## 12. Resultado Esperado

O resultado inicial esperado é um coletor de dados de pequeno porte, funcional e reprodutível.

Para além do software em si, o projeto estabelece as bases para o estudo de fluxos automatizados de observação financeira, bem como da relação entre evidências brutas, indicadores padronizados e resultados analíticos.

---

**EconObs — Inteligência Financeira e Observação Econômica**

Pesquisa independente em coleta automatizada de dados, indicadores financeiros e observação econômica reprodutível.
