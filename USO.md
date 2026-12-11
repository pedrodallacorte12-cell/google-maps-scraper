# Google Maps Leads — uso

Ferramenta para achar negócios locais no Google Maps (nome, telefone, site, endereço, nota, avaliações) para a **prospecção da Zenith Solutions**. Nunca misturar com a Mega Caminhões.

O repositório original (github.com/omkarcloud/google-maps-scraper) só tem documentação. O programa de verdade é o app oficial gratuito **Google Maps Extractor** (Omkar Cloud, feito com Botasaurus Desktop), que roda no computador do Alfred (box) e abre uma API local documentada em http://127.0.0.1:8765/.

## Onde está

| O quê | Onde |
|---|---|
| Script `gmaps.py` e este guia | box: `/workspace/ferramentas/google-maps-scraper/` · GitHub: `pedrodallacorte12-cell/google-maps-scraper` · Mac: `~/Alfred/Código/google-maps-scraper/` |
| App Google Maps Extractor (Linux, já extraído) | box: `/workspace/ferramentas/google-maps-extractor-app/` (binário em `x/opt/Google Maps Extractor/googlemapsextractor`, dados em `home/`) |
| Teste | box: `/workspace/ferramentas/google-maps-teste.csv` |

O app é para Linux e fica só no box. No Mac fica o código/guia; para rodar, use o box.

## Como rodar (no box)

```bash
cd /workspace/ferramentas/google-maps-scraper
python3 gmaps.py "pizzaria em Canoas RS" --max 20 --saida /workspace/prospeccao/pizzarias-canoas.csv
```

Opções:
- `--max N`: máximo de resultados por busca (padrão 20).
- `--saida ARQ.csv`: arquivo de saída.
- `--modo rapido|detalhado`: rápido (padrão) ou detalhado.
- `--emails`: também procura e-mails e redes sociais nos sites dos negócios (recurso grátis do app, porém mais lento).
- `--json`: salva também um .json.
- `--tempo-limite SEG`: espera máxima (padrão 900 s).

O script confere `/health`; se o app não estiver rodando, ele inicia sozinho em modo API (`--only-start-api --port 8765`), cria a tarefa, espera terminar e baixa o CSV.

## API local (documentada pelo próprio app)

- `GET  /health` — `{"status":"ok"}` quando está no ar.
- `POST /tasks/create-task-async` — corpo `{"data": {...entrada...}, "scraper_name": "google_maps_scraper"}`. Devolve a tarefa principal (`is_all_task: true`) e uma subtarefa por busca.
- `GET  /tasks/<id>` — status: `pending`, `in_progress`, `completed`, `failed`, `aborted`.
- `POST /tasks/<id>/results` — resultados em JSON.
- `POST /tasks/<id>/download` — corpo `{"format": "csv"}`, baixa o CSV.
- Chamada direta: `GET /google-maps-scraper` (roda na hora, sem tarefa).

Entrada usada pelo script (busca por link do Google Maps):
```json
{"business_types": ["pizzaria em Canoas RS"], "search_method": "links",
 "search_links": ["https://www.google.com/maps/search/pizzaria+em+Canoas+RS"],
 "countries": [], "states": [], "cities": [],
 "extraction_method": "fastest", "max_results": 20,
 "enable_website_contacts": false, "enable_reviews_extraction": false,
 "enable_photos_extraction": false, "lang": "pt"}
```
Também existe a busca por cidade (`search_method: "city"` com `countries`, `states`, `cities`).

## Campos do CSV

`place_id`, `name`, `description`, `link` (Google Maps), `reviews`, `rating`, `website`, `phone`, `phone_international`, `main_category`, `categories`, `workday_timing`, `status`, `address`, `detailed_address`, `coordinates`, `plus_code`, `hours`, `menu`, `featured_reviews`, `query` e outros (55 colunas no teste).
E-mails e redes sociais (`emails`, `instagrams`, `facebooks`...) só aparecem quando a busca de contatos nos sites está ligada (`--emails`); sem isso, o resultado não traz e-mail.

## Limites e regras

- Plano grátis: **200 buscas por mês**, sem cartão. Cada execução do script gasta buscas; use `--max` pequeno em testes.
- Conta Omkar Cloud só é necessária para enriquecimento pago/Pro. Não criar conta, não pagar e não usar chave sem o OK do Pedro.
- Não descompilar, alterar ou contornar limites do app.
- Dados só para a Zenith Solutions; nunca misturar com a Mega Caminhões.
- Nada é enviado, postado ou disparado a partir dos resultados sem o OK do Pedro. E-mails de prospecção da Zenith saem de contato@ ou contato2@, um destinatário por e-mail, com o texto fixo aprovado.
