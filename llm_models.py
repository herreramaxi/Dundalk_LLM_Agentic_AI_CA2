from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_deepseek import ChatDeepSeek
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI

models = {
    # Groq Models
    "qwen/qwen3-32b": ChatGroq(model="qwen/qwen3-32b", temperature=0),
    "qwen/qwen3-32b/fast": ChatGroq(model="qwen/qwen3-32b", temperature=0, reasoning_effort="none"),
    "llama-3.1-8b-instant": ChatGroq(model="llama-3.1-8b-instant", temperature=0),
    "llama-3.3-70b-versatile": ChatGroq(model="llama-3.3-70b-versatile", temperature=0),    
    "openai/gpt-oss-20b": ChatGroq(model="openai/gpt-oss-20b", temperature=0),
    "openai/gpt-oss-120b": ChatGroq(model="openai/gpt-oss-120b", temperature=0),    

    # DeepSeek Models
    "deepseek-v4-flash": ChatDeepSeek(model="deepseek-v4-flash", temperature=0, extra_body={"thinking": {"type": "disabled"}}),
    "deepseek-v4-pro": ChatDeepSeek(model="deepseek-v4-pro", temperature=0, extra_body={"thinking": {"type": "disabled"}}), 
    
    # OpenAI Models     
    "gpt-5.3-codex": ChatOpenAI(model="gpt-5.3-codex", temperature=0),
    "gpt-4.1-mini": ChatOpenAI(model="gpt-4.1-mini", temperature=0),
    "gpt-5.4": ChatOpenAI(model="gpt-5.4", temperature=0),
    "gpt-5.5": ChatOpenAI(model="gpt-5.5", temperature=0),
    

    # Gemini Models
    "gemini-2.5-pro": ChatGoogleGenerativeAI(model="gemini-2.5-pro", temperature=0),
    "gemini-2.5-flash": ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0),
    "gemini-2.5-flash-lite": ChatGoogleGenerativeAI(model="gemini-2.5-flash-lite", temperature=0),
    "gemini-3.1-pro-preview": ChatGoogleGenerativeAI(model="gemini-3.1-pro-preview", temperature=0),
    "gemini-3.1-flash-lite": ChatGoogleGenerativeAI(model="gemini-3.1-flash-lite", temperature=0),
    "gemini-3.1-flash-lite-preview": ChatGoogleGenerativeAI(model="gemini-3.1-flash-lite-preview", temperature=0),
}

def get_llm(model_name):
    return models.get(model_name)
