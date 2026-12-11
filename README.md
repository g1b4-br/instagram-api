# instagram-api

API para instagram downloader — extrai o link direto de vídeos a partir da URL.

## Stack

FastAPI · yt-dlp · Pydantic · Uvicorn

## Rodar localmente

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

## Endpoints

- `POST /extract` — corpo `{"url": "<link do vídeo>"}`; retorna `{"download_url": "..."}`.
- `GET /download-file?url=<link direto>` — proxy que força o download do arquivo no dispositivo.

Front-end irmão: [instapulse](https://github.com/g1b4-br/instapulse).
