import os
import sys

import boto3
from botocore.exceptions import ClientError
from dotenv import load_dotenv


def invoke_bedrock(
    prompt: str,
    model_id: str | None = None,
    region: str | None = None,
    max_tokens: int = 512,
    temperature: float | None = None,
) -> dict:
    """Send a prompt to Amazon Bedrock using the Converse API."""
    load_dotenv()

    if not os.getenv("AWS_BEARER_TOKEN_BEDROCK"):
        raise RuntimeError(
            "AWS_BEARER_TOKEN_BEDROCK is not set. Add it to your .env file or shell environment."
        )

    region_name = region or os.getenv("AWS_REGION", "us-east-2")
    target_model = model_id or os.getenv("BEDROCK_MODEL_ID", "global.anthropic.claude-sonnet-5-5")

    client = boto3.client(service_name="bedrock-runtime", region_name=region_name)

    inference_config: dict = {"maxTokens": max_tokens}
    if temperature is not None:
        inference_config["temperature"] = temperature

    response = client.converse(
        modelId=target_model,
        messages=[
            {
                "role": "user",
                "content": [{"text": prompt}],
            }
        ],
        inferenceConfig=inference_config,
    )

    text = response["output"]["message"]["content"][0]["text"]
    usage = response.get("usage", {})
    return {"text": text, "usage": usage, "model_id": target_model, "region": region_name}


def main() -> None:
    prompt = (
        " ".join(sys.argv[1:])
        if len(sys.argv) > 1
        else "Explain Amazon Bedrock in two concise sentences."
    )

    try:
        result = invoke_bedrock(prompt)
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
            f"\nTokens — input: {usage.get('inputTokens', 0)}, "
            f"output: {usage.get('outputTokens', 0)}, "
            f"total: {usage.get('totalTokens', 0)}"
        )


if __name__ == "__main__":
    main()
