# Calculator Agent

A smart calculator agent powered by LangGraph and OpenAI that understands natural language math queries in Vietnamese and English.

## Features

- **Natural Language Processing** — understands user queries in Vietnamese/English and extracts math expressions
- **Advanced Math Support** — supports basic arithmetic (+, -, *, /, **, %) and advanced functions (sqrt, sin, cos, tan, log, abs, floor, ceil)
- **LLM-Powered Responses** — uses GPT-3.5 to generate friendly, natural Vietnamese explanations
- **Safe Evaluation** — uses restricted eval() namespace to prevent code injection

## Setup

### Prerequisites

```bash
pip install langchain-openai langgraph genai-session requests
```

Or using `uv`:
```bash
uv pip install langchain-openai langgraph genai-session requests
```

### Environment Variables

Set these before running the agent:

```powershell
# Required
$env:OPENAI_API_KEY = "sk-your-api-key-here"

# Optional (defaults included, set to override)
$env:AGENT_JWT = "your-jwt-token"
```

## Running the Agent

### Standalone Mode

```bash
python calculator.py
```

The agent will start and register with the GenAI backend. Once connected, it will be available in the web UI.

### Via GenAI Interface

1. Start the calculator agent (see above)
2. Go to http://localhost:3000 (GenAI dashboard)
3. Select "Calculator" from the agent dropdown
4. Type your math question (e.g., "2 + 2 bằng bao nhiêu?", "sqrt(16) là bao nhiêu?")
5. Agent will return the result in natural Vietnamese

## Supported Operations

### Basic Arithmetic
- Addition: `5 + 3`
- Subtraction: `10 - 4`
- Multiplication: `6 * 7`
- Division: `20 / 4`
- Power: `2 ** 3` or `2 ^ 3`
- Modulo: `10 % 3`

### Advanced Functions
- Square root: `sqrt(16)`
- Trigonometric: `sin(0)`, `cos(0)`, `tan(45)`
- Logarithm: `log(100)`, `log10(1000)`
- Exponential: `exp(1)`
- Absolute: `abs(-5)`
- Rounding: `floor(3.7)`, `ceil(3.2)`
- Constants: `pi`, `e`

## Example Queries

| Query | Agent Response |
|-------|---|
| "2 + 2 bằng bao nhiêu?" | "2 + 2 bằng 4" |
| "Tính 10 nhân 5" | "10 nhân 5 bằng 50" |
| "Căn bậc hai của 16" | "Căn bậc hai của 16 là 4" |
| "2 mũ 10" | "2 mũ 10 bằng 1024" |
| "Tính log cơ số 10 của 1000" | "log cơ số 10 của 1000 bằng 3" |

## Architecture

The agent uses a LangGraph state machine with 3 nodes:

1. **extract_expression** — LLM extracts math expression from user query
2. **evaluate** — safely computes the result
3. **generate_response** — LLM creates a natural Vietnamese response

## Error Handling

If the agent encounters an error:
- Invalid expression detected → "Không thể nhận diện biểu thức toán học hợp lệ"
- Calculation error → "Xin lỗi, Lỗi tính toán: [error details]"
- LLM error → "Xin lỗi, có lỗi khi xử lý kết quả tính toán"

## Troubleshooting

### `ModuleNotFoundError: No module named 'genai_session'`
```bash
pip install genai-session
```

### `ModuleNotFoundError: No module named 'langchain_openai'`
```bash
pip install langchain-openai
```

### Missing Microsoft C++ Build Tools (Windows)
If you see errors about zstandard/cffi build failures:
1. Download from: https://visualstudio.microsoft.com/visual-cpp-build-tools/
2. Install "Desktop development with C++" workload
3. Restart terminal and try again

### Agent not appearing in UI
- Ensure OPENAI_API_KEY is set
- Check that backend/router is running (http://localhost:8000)
- Verify agent started successfully (look for "Calculator agent started" log)

## License

MIT
