"""Calculator agent integrated with GenAI session (for UI)."""
import asyncio
import os
import logging
import re
import math
from typing import TypedDict, Annotated, Dict, Any
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage
from genai_session.session import GenAISession
from genai_session.utils.context import GenAIContext

logger = logging.getLogger(__name__)

# Environment-configured secrets
AGENT_JWT = os.environ.get("AGENT_JWT", "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiI2NDNmYjMyYy00NWNhLTQ1YTMtYjBkNy0xYjE4MmE4YzU3ZTQiLCJleHAiOjI1MzQwMjMwMDc5OSwidXNlcl9pZCI6IjUyMjlkZjFiLTdlYjctNDY2Ny1iYTM0LTMyYjJlMGQ0NzJiYyJ9.J1EReZ1fV_tWeyaVGKuW-fnWLkOBpF3LUkhkt_h8E90")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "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")

if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY is required. Set it in the environment before running the agent.")

llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.0, api_key=OPENAI_API_KEY)


# State definition
class CalculatorState(TypedDict):
    messages: Annotated[list, "Lịch sử tin nhắn"]
    user_query: str
    math_expression: str
    calculation_result: Any
    error_message: str
    final_answer: str


def extract_expression(state: CalculatorState) -> CalculatorState:
    """Extract math expression from user query using LLM."""
    query = state["user_query"]

    prompt = f"""
    Từ câu hỏi sau, hãy trích xuất biểu thức toán học.
    Chỉ trả về biểu thức toán học (ví dụ: "2 + 3", "10 * 5", "sqrt(16)", "2**3"), không giải thích gì thêm.
    Hỗ trợ các phép toán: +, -, *, /, **, % (modulo), sqrt, sin, cos, tan, log, abs, floor, ceil
    Nếu không thể trích xuất biểu thức hợp lệ, trả về "INVALID"

    Câu hỏi: {query}

    Biểu thức toán học:
    """.strip()

    response = llm.invoke([HumanMessage(content=prompt)])
    expression = response.content.strip()

    state["math_expression"] = expression
    state["messages"].append(AIMessage(content=f"Đã nhận diện biểu thức: {expression}"))

    return state


def evaluate_expression(state: CalculatorState) -> CalculatorState:
    """Evaluate the extracted math expression safely."""
    expression = state["math_expression"]
    
    if expression == "INVALID" or not expression:
        state["error_message"] = "Không thể nhận diện biểu thức toán học hợp lệ"
        state["calculation_result"] = None
        return state

    try:
        # Build safe eval namespace with math functions
        safe_dict = {
            "sqrt": math.sqrt,
            "sin": math.sin,
            "cos": math.cos,
            "tan": math.tan,
            "log": math.log,
            "log10": math.log10,
            "exp": math.exp,
            "abs": abs,
            "floor": math.floor,
            "ceil": math.ceil,
            "pi": math.pi,
            "e": math.e,
        }
        
        # Evaluate expression
        result = eval(expression, {"__builtins__": {}}, safe_dict)
        state["calculation_result"] = result
        state["error_message"] = ""
        
        logger.debug(f"Evaluated expression '{expression}' = {result}")
        
    except Exception as e:
        state["error_message"] = f"Lỗi tính toán: {str(e)}"
        state["calculation_result"] = None
        logger.error(f"Calculation error for '{expression}': {str(e)}")

    return state


def generate_response(state: CalculatorState) -> CalculatorState:
    """Generate natural Vietnamese response using LLM."""
    query = state["user_query"]
    expression = state["math_expression"]
    result = state["calculation_result"]
    error = state["error_message"]

    if error:
        answer = f"Xin lỗi, {error}"
    else:
        try:
            # Format result nicely
            if isinstance(result, float):
                # Round to reasonable precision
                if result == int(result):
                    result_str = str(int(result))
                else:
                    result_str = f"{result:.10g}"
            else:
                result_str = str(result)

            prompt = f"""
            Dựa trên thông tin tính toán sau, hãy trả lời câu hỏi của người dùng một cách tự nhiên, thân thiện.

            Câu hỏi: {query}
            Biểu thức: {expression}
            Kết quả: {result_str}

            Yêu cầu:
            - Trả lời bằng tiếng Việt, ngắn gọn và dễ hiểu
            - Có thể giải thích kết quả nếu cần
            - Không cần liệt kê chi tiết các bước tính

            Trả lời:
            """.strip()

            response = llm.invoke([HumanMessage(content=prompt)])
            answer = response.content.strip()

        except Exception as e:
            answer = f"Xin lỗi, có lỗi khi xử lý kết quả tính toán: {str(e)}"

    state["final_answer"] = answer
    state["messages"].append(AIMessage(content=answer))

    return state


def create_calculator_agent():
    """Build the LangGraph state machine for calculator."""
    graph = StateGraph(CalculatorState)

    graph.add_node("extract_expression", extract_expression)
    graph.add_node("evaluate", evaluate_expression)
    graph.add_node("generate_response", generate_response)

    graph.set_entry_point("extract_expression")
    graph.add_edge("extract_expression", "evaluate")
    graph.add_edge("evaluate", "generate_response")
    graph.add_edge("generate_response", END)

    return graph.compile()


calculator_agent = create_calculator_agent()


def ask_calculator(query: str) -> str:
    """Process a calculation request."""
    initial_state = {
        "messages": [HumanMessage(content=query)],
        "user_query": query,
        "math_expression": "",
        "calculation_result": None,
        "error_message": "",
        "final_answer": ""
    }

    result = calculator_agent.invoke(initial_state)
    logger.debug(f"Câu hỏi: {query}")
    logger.debug(f"Biểu thức: {result['math_expression']}")
    logger.debug(f"Kết quả: {result['calculation_result']}")
    logger.debug(f"Trả lời: {result['final_answer']}")
    
    return result["final_answer"]


# GenAI session wrapper
session = GenAISession(jwt_token=AGENT_JWT)


@session.bind(name="calculator", description="Calculator agent using LangGraph + LLM for math expressions")
async def calculator_agent_handler(agent_context: GenAIContext, message: str = ""):
    """Handler for calculator agent invoked from UI."""
    try:
        answer = ask_calculator(message)
        return {"type": "agent_response", "response": {"is_success": True, "response": answer}}
    except Exception as e:
        logger.exception(f"Calculator agent error: {e}")
        return {"type": "agent_error", "response": {"is_success": False, "error": str(e)}}


async def main():
    print("Calculator agent started")
    await session.process_events(send_logs=False)


if __name__ == "__main__":
    asyncio.run(main())
