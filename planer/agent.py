import os
import configparser
from langgraph.prebuilt import create_react_agent
from langchain_openai import ChatOpenAI


def load_llm_config(config_path: str = "/app/config/llm.ini"):
    config = configparser.ConfigParser()
    if os.path.exists(config_path):
        config.read(config_path)
        if "llm" in config:
            return {
                "api_key": config.get("llm", "API_KEY", fallback=None),
                "base_url": config.get("llm", "BASE_URL", fallback=None),
                "model": config.get("llm", "MODEL", fallback="gpt-4o-mini"),
            }
    return {}


def create_planer_agent(config_path: str = "/app/config/llm.ini"):
    llm_config = load_llm_config(config_path)
    llm = ChatOpenAI(
        model=llm_config.get("model", "gpt-4o-mini"),
        api_key=llm_config.get("api_key"),
        base_url=llm_config.get("base_url"),
    )
    tools = []
    agent = create_react_agent(llm, tools)
    return agent
