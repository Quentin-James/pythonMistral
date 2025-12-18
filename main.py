from typing import Optional
import io
import os
import webbrowser
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import StreamingResponse, RedirectResponse

from Service.Shemas import generate_schema
from Service.response import to_plain_text, strip_markdown, text_to_pdf

@asynccontextmanager
async def lifespan(app):
    open_flag = os.getenv("OPEN_SWAGGER_ON_START", "1").lower()
    if open_flag in ("1", "true", "yes", "y"):
        url = os.getenv("SWAGGER_URL", "http://127.0.0.1:8000/swagger")
        # petit délai pour laisser uvicorn binder le port
        await asyncio.sleep(0.5)
        try:
            # exécuter l'ouverture du navigateur dans un thread pour éviter tout blocage
            # Utilise 0 pour ouvrir dans la même fenêtre/onglet au lieu de créer un nouveau
            await asyncio.to_thread(webbrowser.open, url, 0)
        except Exception:
            pass
    yield
    # shutdown (optionnel) après le yield

app = FastAPI(
    title="Schema Service",
    version="0.1.0",
    description="API pour générer un schéma (texte) et un PDF depuis la réponse d'une IA.",
    docs_url="/swagger",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

@app.get("/", include_in_schema=False)
def _root_redirect():
    return RedirectResponse(url="/swagger")

@app.get("/schema/pdf", summary="Génère un PDF du schéma", tags=["schema"])
async def get_schema_pdf(prompt: Optional[str] = Query(None, description="Prompt envoyé à l'IA")):
    try:
        # Récupère la réponse (texte brut ou structure SDK)
        res = await asyncio.to_thread(generate_schema, prompt)
        if res is None:
            raise HTTPException(status_code=502, detail="Aucune réponse valide de l'IA")
        # Assure une conversion vers du texte, puis nettoyage Markdown
        text = to_plain_text(res)
        plain = strip_markdown(text)

        # Génère le PDF en mémoire via reportlab (opération bloquante)
        buf = io.BytesIO()#tampon mémoire
        await asyncio.to_thread(text_to_pdf, plain, buf)
        buf.seek(0)

        return StreamingResponse(
            buf,
            media_type="application/pdf",
            headers={"Content-Disposition": "attachment; filename=scheme.pdf"},
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
