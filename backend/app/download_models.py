"""Downloads both models. The Docker build runs this, so that the server starts without it."""

from huggingface_hub import hf_hub_download

from app.rag.onnx_model import MODEL_FILE


def download(repository: str) -> None:
    for file in ("tokenizer.json", MODEL_FILE):
        hf_hub_download(repository, file)


if __name__ == "__main__":
    from app.config import settings

    download(settings.embedding_model)
    download(settings.reranker_model)
