from fastapi import FastAPI, File, UploadFile
import fitz
import io
import requests
import os


app = FastAPI()

@app.get("/")
def read_root():
    return{"status": "API do Resumidor de Curriculos rodando com sucesso!"}

@app.post("/extrair-texto/")
async def extrair_texto(file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        return{"erro": "Envie um arquivo PDF válido."}
    
    conteudo = await file.read()
    texto_extraido = ""

    with fitz.open(stream=conteudo, filetype="pdf") as pdf:
        for pagina in pdf:
            texto_extraido += pagina.get_text()

        return{"texto": texto_extraido[:1000]}
    

@app.post("/resumir-curriculo/", summary="Extrai e resume currículo em PDF")
async def resumir_curriculo(file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        return{"erro": "Envie um arquivo PDF Válido. "}
    
    conteudo = await file.read()
    texto_extraido = ""
    with fitz.open(stream=conteudo, filetype="pdf") as pdf:
        for pagina in pdf:
            texto_extraido += pagina.get_text()

        texto_limitado = texto_extraido[:1000]

        resumo = resumir_texto(texto_limitado)

        return{
            "resumo": resumo
        }


HUGGINGFACE_API_TOKEN = "SEU_TOKEN_AQUI"

def resumir_texto(texto: str) -> str:
    url = "https://api-inference.huggingface.co/models/facebook/bart-large-cnn"
    headers = {
        "Authorization": f"Bearer {HUGGINGFACE_API_TOKEN}"
    }
    payload = {
        "inputs": texto,
        "parameters": {"max_length": 130, "min_length": 30, "do_sample": False}
    }

    response = requests.post(url, headers=headers, json=payload)

    if response.status_code == 200:
        resultado = response.json()
        return resultado[0]["summary_text"]
    else:
        return f"Erro na API da Hugging Face {response.status_code}"
    

