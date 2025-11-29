from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query, Request, WebSocket, WebSocketDisconnect

from ..schemas import RecordResponse

router = APIRouter()


def get_storage(request: Request):
    return request.app.state.storage


@router.get("/records", response_model=List[RecordResponse])
async def list_records(limit: int = Query(50, le=200), storage=Depends(get_storage)):
    return storage.list_records(limit=limit)


@router.get("/record/{record_id}", response_model=RecordResponse)
async def get_record(record_id: int, storage=Depends(get_storage)):
    record = storage.get_record(record_id)
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")
    return record


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    manager = websocket.app.state.ws_manager  # type: ignore[attr-defined]
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        await manager.disconnect(websocket)

