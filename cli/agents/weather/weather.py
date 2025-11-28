"""Weather agent integrated with GenAI session (for UI)."""
import asyncio
import os
import requests
import logging
from typing import TypedDict, Annotated, Dict, Any
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage
from genai_session.session import GenAISession
from genai_session.utils.context import GenAIContext

logger = logging.getLogger(__name__)

# Environment-configured secrets
AGENT_JWT = os.environ.get("AGENT_JWT", "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJkODNiMTQ0ZC1hNDRlLTQ5NTMtOTNjMC1iMzg0NDNlYjI1N2EiLCJleHAiOjI1MzQwMjMwMDc5OSwidXNlcl9pZCI6IjUyMjlkZjFiLTdlYjctNDY2Ny1iYTM0LTMyYjJlMGQ0NzJiYyJ9.GkQxCUsrfi-OBvoINKmEqcpkzZ7ustJszBNF_iNyfbA")
WEATHER_API_KEY = os.environ.get("WEATHER_API_KEY", "f6c488309ebf49eeb0941626252611")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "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")

if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY is required. Set it in the environment before running the agent.")

llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0.0, api_key=OPENAI_API_KEY)


# State definition
class WeatherState(TypedDict):
    messages: Annotated[list, "Lịch sử tin nhắn"]
    user_query: str
    location: str
    weather_data: Dict[str, Any]
    final_answer: str


def extract_location(state: WeatherState) -> WeatherState:
    query = state["user_query"]

    prompt = f"""
    Từ câu hỏi sau, hãy trích xuất tên địa điểm chính xác nhất.
    Chỉ trả về tên địa điểm, không giải thích gì thêm.
    Nếu có quốc gia, ưu tiên định dạng: City, CountryCode (ví dụ: Hanoi, VN)
    Nếu không rõ địa điểm, trả về "UNKNOWN"

    Câu hỏi: {query}

    Địa điểm:
    """.strip()

    response = llm.invoke([HumanMessage(content=prompt)])
    location = response.content.strip()

    state["location"] = location
    state["messages"].append(AIMessage(content=f"Đang tra thời tiết tại: {location}"))

    return state


def fetch_weather_data(state: WeatherState) -> WeatherState:
    location = state["location"]

    if not location or location == "UNKNOWN":
        state["weather_data"] = {"error": "Không xác định được địa điểm"}
        return state

    url = "http://api.weatherapi.com/v1/current.json"
    params = {"key": WEATHER_API_KEY, "q": location, "aqi": "no"}

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        state["weather_data"] = response.json()
    except requests.RequestException as e:
        state["weather_data"] = {"error": f"Lỗi kết nối API: {str(e)}"}

    return state


def generate_response(state: WeatherState) -> WeatherState:
    data = state["weather_data"]
    query = state["user_query"]

    if "error" in data:
        answer = f"Xin lỗi, mình không thể lấy thông tin thời tiết. Lý do: {data['error']}"
    else:
        try:
            loc = data["location"]
            cur = data["current"]
            info = {
                "city": loc["name"],
                "region": loc.get("region", ""),
                "country": loc["country"],
                "localtime": loc["localtime"],
                "temp_c": cur["temp_c"],
                "feels_like": cur["feelslike_c"],
                "condition": cur["condition"]["text"],
                "humidity": cur["humidity"],
                "wind_kph": cur["wind_kph"],
            }

            prompt = f"""
            Dựa trên dữ liệu thời tiết sau, hãy trả lời câu hỏi của người dùng một cách tự nhiên, thân thiện.

            Câu hỏi: {query}
            Địa điểm: {info['city']}, {info['country']}
            Nhiệt độ: {info['temp_c']}°C (cảm giác {info['feels_like']}°C)
            Thời tiết: {info['condition']}
            Độ ẩm: {info['humidity']}%, Gió: {info['wind_kph']} km/h
            Giờ địa phương: {info['localtime']}

            Yêu cầu:
            - Trả lời bằng ngôn ngữ của người dùng (Tiếng Việt hoặc Tiếng Anh)
            - Ngắn gọn, dễ hiểu, có thể thêm lời khuyên nhỏ nếu phù hợp
            - Không liệt kê dữ liệu thô

            Trả lời:
            """.strip()

            response = llm.invoke([HumanMessage(content=prompt)])
            answer = response.content.strip()

        except Exception:
            answer = "Xin lỗi, có lỗi khi xử lý thông tin thời tiết."

    state["final_answer"] = answer
    state["messages"].append(AIMessage(content=answer))

    return state


def create_weather_agent():
    graph = StateGraph(WeatherState)

    graph.add_node("extract_location", extract_location)
    graph.add_node("fetch_weather", fetch_weather_data)
    graph.add_node("generate_response", generate_response)

    graph.set_entry_point("extract_location")
    graph.add_edge("extract_location", "fetch_weather")
    graph.add_edge("fetch_weather", "generate_response")
    graph.add_edge("generate_response", END)

    return graph.compile()


weather_agent = create_weather_agent()


def ask_weather(query: str) -> str:
    initial_state = {
        "messages": [HumanMessage(content=query)],
        "user_query": query,
        "location": "",
        "weather_data": {},
        "final_answer": ""
    }

    result = weather_agent.invoke(initial_state)
    logger.debug(f"Câu hỏi: {query}")
    logger.debug(f"Trả lời: {result['final_answer']}")
    return result["final_answer"]


# GenAI session wrapper
session = GenAISession(jwt_token=AGENT_JWT)


@session.bind(name="weather", description="Weather agent using LangGraph + LLM + WeatherAPI")
async def weather_agent_handler(agent_context: GenAIContext, message: str = ""):
    try:
        answer = ask_weather(message)
        return {"type": "agent_response", "response": {"is_success": True, "response": answer}}
    except Exception as e:
        return {"type": "agent_error", "response": {"is_success": False, "error": str(e)}}


async def main():
    print("Weather agent started")
    await session.process_events(send_logs=False)


if __name__ == "__main__":
    asyncio.run(main())
