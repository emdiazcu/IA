"""RAG sencillo para consultar comentarios_no_todos_pueden_votar.csv.

La recuperación usa TF-IDF y similitud coseno. La generación es opcional y
se realiza contra Ollama, si hay un modelo local disponible.
"""

import argparse
import json
from urllib.error import URLError
from urllib.request import Request, urlopen

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


CSV_PATH = "comentarios_no_todos_pueden_votar.csv"
OLLAMA_URL = "http://localhost:11434/api/generate"


def cargar_documentos(csv_path: str) -> tuple[pd.DataFrame, TfidfVectorizer, object]:
    datos = pd.read_csv(csv_path).fillna("")
    campos = [
        "comentario",
        "categoria",
        "sentimiento",
        "puede_votar",
        "cuenta_verificada",
        "voto",
    ]
    datos["documento"] = datos.apply(
        lambda fila: " | ".join(
            f"{campo}: {fila[campo]}" for campo in campos if campo in datos
        ),
        axis=1,
    )
    vectorizador = TfidfVectorizer(strip_accents="unicode", lowercase=True, ngram_range=(1, 2))
    matriz = vectorizador.fit_transform(datos["documento"])
    return datos, vectorizador, matriz


def recuperar(
    consulta: str,
    datos: pd.DataFrame,
    vectorizador: TfidfVectorizer,
    matriz: object,
    top_k: int,
) -> pd.DataFrame:
    vector_consulta = vectorizador.transform([consulta])
    puntuaciones = cosine_similarity(vector_consulta, matriz).ravel()
    indices = puntuaciones.argsort()[::-1][:top_k]
    resultados = datos.iloc[indices].copy()
    resultados.insert(0, "relevancia", puntuaciones[indices])
    return resultados


def construir_contexto(resultados: pd.DataFrame) -> str:
    lineas = []
    for _, fila in resultados.iterrows():
        lineas.append(
            "[id={id}, relevancia={relevancia:.3f}] comentario={comentario}; "
            "categoria={categoria}; sentimiento={sentimiento}; puede_votar={puede_votar}; "
            "cuenta_verificada={cuenta_verificada}; voto={voto}".format(
                id=fila["id"],
                relevancia=fila["relevancia"],
                comentario=fila["comentario"],
                categoria=fila["categoria"],
                sentimiento=fila["sentimiento"],
                puede_votar=fila["puede_votar"],
                cuenta_verificada=fila["cuenta_verificada"],
                voto=fila["voto"],
            )
        )
    return "\n".join(lineas)


def generar_con_ollama(consulta: str, contexto: str, modelo: str) -> str:
    prompt = f"""Responde en español usando únicamente el contexto proporcionado.
Si el contexto no permite responder, dilo explícitamente. No inventes cifras.
Incluye los ids de los comentarios usados como evidencia.

Pregunta: {consulta}

Contexto:
{contexto}
"""
    cuerpo = json.dumps({"model": modelo, "prompt": prompt, "stream": False}).encode()
    solicitud = Request(
        OLLAMA_URL,
        data=cuerpo,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(solicitud, timeout=120) as respuesta:
            return json.loads(respuesta.read())[
                "response"
            ].strip()
    except (URLError, TimeoutError, KeyError, json.JSONDecodeError) as error:
        raise RuntimeError(
            "No se pudo consultar Ollama. Inicia Ollama y verifica el modelo "
            f"'{modelo}', o usa --no-llm. Detalle: {error}"
        ) from error


def main() -> None:
    parser = argparse.ArgumentParser(description="Consulta RAG sobre un CSV de comentarios.")
    parser.add_argument("consulta", help="Pregunta que quieres responder")
    parser.add_argument("--csv", default=CSV_PATH, help="Ruta al CSV")
    parser.add_argument("--top-k", type=int, default=5, help="Comentarios recuperados")
    parser.add_argument("--model", default="llama3.2:3b", help="Modelo de Ollama")
    parser.add_argument("--no-llm", action="store_true", help="Solo muestra documentos recuperados")
    argumentos = parser.parse_args()

    datos, vectorizador, matriz = cargar_documentos(argumentos.csv)
    resultados = recuperar(
        argumentos.consulta, datos, vectorizador, matriz, argumentos.top_k
    )
    contexto = construir_contexto(resultados)

    if argumentos.no_llm:
        print(contexto)
        return

    print(generar_con_ollama(argumentos.consulta, contexto, argumentos.model))
    print("\nEvidencia recuperada:\n" + contexto)


if __name__ == "__main__":
    main()