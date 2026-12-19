import os
import sys

from botocore.exceptions import ClientError
from dotenv import load_dotenv
from langchain_aws import ChatBedrockConverse
from langchain_core.messages import HumanMessage, SystemMessage


def invoke_langchain_bedrock(
    prompt: str,
    model_id: str | None = None,
    region: str | None = None,
    max_tokens: int = 512,
    temperature: float | None = None,
) -> dict:
    """Invoke Amazon Bedrock via LangChain's ChatBedrockConverse."""
    load_dotenv()

    if not os.getenv("AWS_BEARER_TOKEN_BEDROCK"):
        raise RuntimeError(
            "AWS_BEARER_TOKEN_BEDROCK is not set. Add it to your .env file or shell environment."
        )

    region_name = region or os.getenv("AWS_REGION", "us-east-2")
    target_model = model_id or os.getenv("BEDROCK_MODEL_ID", "global.anthropic.claude-sonnet-5-5")

    llm_kwargs = {
        "model": target_model,
        "region_name": region_name,
        "max_tokens": max_tokens,
    }
    if temperature is not None:
        llm_kwargs["temperature"] = temperature

    llm = ChatBedrockConverse(**llm_kwargs)

    messages = [
        SystemMessage(content="You are a concise, helpful assistant."),
        HumanMessage(content=prompt),
    ]

    response = llm.invoke(messages)

    return {
        "text": response.content,
        "usage": response.usage_metadata or {},
        "model_id": target_model,
        "region": region_name,
    }


def main() -> None:
    prompt = (
        " ".join(sys.argv[1:])
        if len(sys.argv) > 1
        else "Explain Amazon Bedrock with LangChain in two concise sentences."
    )

    try:
        result = invoke_langchain_bedrock(prompt)
    except ClientError as exc:
        error = exc.response.get("Error", {})
        print(
            f"Bedrock API error ({error.get('Code', 'Unknown')}): {error.get('Message', exc)}",
            file=sys.stderr,
        )
        sys.exit(1)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    print(f"Model: {result['model_id']} ({result['region']})\n")
    print(result["text"])

    usage = result["usage"]
    if usage:
        print(
            f"\nTokens — input: {usage.get('input_tokens', 0)}, "
            f"output: {usage.get('output_tokens', 0)}, "
            f"total: {usage.get('total_tokens', 0)}"
        )


if __name__ == "__main__":
    main()
