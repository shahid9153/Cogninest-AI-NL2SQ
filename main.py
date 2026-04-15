from vanna.servers.fastapi import VannaFastAPIServer
from vanna_setup import get_vanna_agent

# 1. Get your configured agent
agent = get_vanna_agent()

# 2. Create the Vanna Server (This automatically builds the Web UI!)
vanna_server = VannaFastAPIServer(agent=agent)

# 3. Extract the underlying FastAPI app so Uvicorn can run it
app = vanna_server.create_app()

# 4. Add the custom health route requested by the assignment
@app.get("/health")
async def health_check():
    return {"status": "ok", "database": "connected"}