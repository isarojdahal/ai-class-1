from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(
    title="AI Models API",
    description="Simple FastAPI service providing health check (`/ping`) and a list of AI models (`/models`).",
    version="0.1.0",
)


class PingResponse(BaseModel):
    message: str = Field(..., examples=["api is working"])


class AIModel(BaseModel):
    id: str = Field(..., examples=["gemini-3.5-flash-lite"])
    name: str = Field(..., examples=["Gemini 3.5 Flash-Lite"])
    provider: str = Field(..., examples=["Google"])
    category: str = Field(..., examples=["LLM"])


class ModelsResponse(BaseModel):
    count: int = Field(..., examples=[6])
    models: list[AIModel]


AI_MODELS: list[AIModel] = [
    AIModel(id="gemini-3.5-flash-lite", name="Gemini 3.5 Flash-Lite", provider="Google", category="LLM"),
    AIModel(id="gemini-3.5-flash", name="Gemini 3.5 Flash", provider="Google", category="LLM"),
    AIModel(id="claude-sonnet-5-5", name="Claude Sonnet 5.5", provider="Anthropic", category="LLM"),
    AIModel(id="claude-haiku-5-5", name="Claude Haiku 5.5", provider="Anthropic", category="LLM"),
    AIModel(id="amazon.nova-lite-v1:0", name="Amazon Nova Lite", provider="Amazon Bedrock", category="LLM"),
    AIModel(id="llama3.2:latest", name="Llama 3.2", provider="Meta (Ollama)", category="LLM"),
    AIModel(id="nomic-embed-text:latest", name="Nomic Embed Text", provider="Nomic (Ollama)", category="Embeddings"),
]


@app.get(
    "/ping",
    response_model=PingResponse,
    tags=["Health"],
    summary="Health check",
    description="Returns a confirmation message indicating that the API is working.",
)
def ping() -> PingResponse:
    return PingResponse(message="api is working")


@app.get(
    "/models",
    response_model=ModelsResponse,
    tags=["Models"],
    summary="List AI models",
    description="Returns the list of available AI models with provider and category metadata.",
)
def list_models() -> ModelsResponse:
    return ModelsResponse(count=len(AI_MODELS), models=AI_MODELS)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
