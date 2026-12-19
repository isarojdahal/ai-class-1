# AWS Bedrock Python Client (`uv`)

A minimal Python client for invoking **Amazon Bedrock** foundation models via the unified **Converse API**, managed with [`uv`](https://docs.astral.sh/uv/).

## Project Structure

- `main.py` — Loads environment variables from `.env` and invokes Amazon Bedrock via `boto3` (`bedrock-runtime` Converse API).
- `langchain_bedrock.py` — Invokes Amazon Bedrock via LangChain's `ChatBedrockConverse` (`langchain-aws`).
- `.env` — Local environment variables (gitignored).
- `.env.example` — Template for required environment variables.
- `pyproject.toml` / `uv.lock` — Project metadata and locked dependencies (`boto3`, `langchain-aws`, `python-dotenv`).

## Setup

1. **Install dependencies with `uv`:**
   ```bash
   uv sync
   ```

2. **Configure environment variables:**
   Copy `.env.example` to `.env` and fill in your values:
   ```bash
   cp .env.example .env
   ```

   | Variable | Description | Default |
   | --- | --- | --- |
   | `AWS_BEARER_TOKEN_BEDROCK` | Amazon Bedrock short-term or long-term API key | *(required)* |
   | `AWS_REGION` | AWS Region where Bedrock models are invoked | `us-east-2` |
   | `BEDROCK_MODEL_ID` | Bedrock model ID or inference profile ID | `global.anthropic.claude-sonnet-5-5` |

## Usage

### Direct `boto3` Converse API
```bash
uv run python main.py
uv run python main.py "Give me 3 ideas for a local-first AI app."
```

### LangChain (`ChatBedrockConverse`)
```bash
uv run python langchain_bedrock.py
uv run python langchain_bedrock.py "Give me 3 ideas for a local-first AI app."
```

## Troubleshooting

- **`ValidationException: Operation not allowed`**: Your API key authenticated successfully, but AWS is blocking model invocation on the account. Check the following in the AWS Console:
  1. **AWS Billing / Payment Method**: Ensure a valid payment method is verified and the AWS account is fully activated for Bedrock.
  2. **Bedrock Model Access**: Open **Amazon Bedrock -> Model access** (or **Model catalog**) in your target region and confirm access / use-case approval for the model.
  3. **IAM / Organization Policies**: Verify no Service Control Policy (SCP) or permissions boundary restricts `bedrock:InvokeModel`.
