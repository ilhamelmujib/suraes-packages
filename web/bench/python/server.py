import os
import uvicorn

host, port = os.environ.get("ADDR", "127.0.0.1:8080").rsplit(":", 1)
uvicorn.run("app:app", host=host, port=int(port), workers=1, loop="uvloop",
            http="httptools", log_level="warning", access_log=False, backlog=1024)
