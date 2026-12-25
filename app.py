import json
import os

from fastapi import FastAPI, Path, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, StrictInt

from service import ReservationService


class Reservation(BaseModel):
    id: str = Field(pattern=r'^[A-Za-z0-9_-]+$')
    sku: str
    quantity: StrictInt


def create_app():
    path = os.getenv('APP_CONFIG', 'examples/config.json')
    with open(path, encoding='utf-8') as file:
        config = json.load(file)

    service = ReservationService(config['stock'])
    app = FastAPI()

    @app.post('/reservations', status_code=201)
    async def reserve(data: Reservation):
        status, body = service.reserve(data.id, data.sku, data.quantity)
        return JSONResponse(status_code=status, content=body)

    @app.delete('/reservations/{id}', status_code=204)
    async def cancel(id: str = Path(pattern=r'^[A-Za-z0-9_-]+$')):
        status, body = service.cancel(id)
        if status == 204:
            return Response(status_code=204)
        return JSONResponse(status_code=status, content=body)

    @app.get('/state')
    async def state():
        return service.state()

    return app


app = create_app()
