import os
from dotenv import load_dotenv
from vanna import Agent, AgentConfig
from vanna.core.registry import ToolRegistry
from vanna.core.user import UserResolver, User, RequestContext
from vanna.tools import RunSqlTool, VisualizeDataTool
from vanna.tools.agent_memory import SaveQuestionToolArgsTool, SearchSavedCorrectToolUsesTool
from vanna.integrations.sqlite import SqliteRunner
from vanna.integrations.local.agent_memory import DemoAgentMemory
from vanna.integrations.google import GeminiLlmService

load_dotenv()

# 1. User Resolver (Default user for the API)
# 1. User Resolver (Default user for the API)
class SingleUserResolver(UserResolver):
    async def resolve_user(self, context: RequestContext) -> User:  # <--- Added 'async'
        return User(id="default_user")

def get_vanna_agent():
    # 2. Initialize LLM Service with Gemini
    llm = GeminiLlmService(api_key=os.getenv("GOOGLE_API_KEY"), model="gemini-2.5-flash")
    
    # 3. Initialize SQLite Runner and Memory
    runner = SqliteRunner(database_path="clinic.db")
    memory = DemoAgentMemory()
    
    # 4. Register Tools
    # 4. Register Tools
    registry = ToolRegistry()
    registry.register_local_tool(RunSqlTool(sql_runner=runner), access_groups=[])
    registry.register_local_tool(VisualizeDataTool(), access_groups=[])
    registry.register_local_tool(SaveQuestionToolArgsTool(), access_groups=[])
    registry.register_local_tool(SearchSavedCorrectToolUsesTool(), access_groups=[])
    # 5. Build Agent
    config = AgentConfig()
    agent = Agent(
        config=config,
        llm_service=llm,
        tool_registry=registry,
        agent_memory=memory,
        user_resolver=SingleUserResolver()
    )
    return agent