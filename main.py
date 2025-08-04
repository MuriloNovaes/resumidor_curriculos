from fastapi import FastAPI, File, UploadFile
import fitz
import io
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