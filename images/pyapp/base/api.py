# SPDX-License-Identifier: BSD-2-Clause
"""Small FastAPI reference service for exercising the Python runtime."""

import sqlite3

from fastapi import FastAPI
from fastapi.responses import ORJSONResponse

app = FastAPI(default_response_class=ORJSONResponse)


@app.get("/square/{n}")
def square(n: int):
    with sqlite3.connect(":memory:") as db:
        return {"value": db.execute("select ? * ?", (n, n)).fetchone()[0]}
