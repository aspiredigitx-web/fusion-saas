"""
Database routes
"""
from fastapi import APIRouter
from app.services.database import database_service
from app.core.models import (
    DatabaseQueryRequest,
    DatabaseInsertRequest,
    DatabaseUpdateRequest,
    DatabaseDeleteRequest
)

router = APIRouter(prefix="/db", tags=["database"])


@router.post("/query")
async def query_database(request: DatabaseQueryRequest):
    """Query data from a table."""
    result = await database_service.select(
        table=request.table,
        columns=request.columns,
        filters=request.filters,
        order_by=request.order_by,
        limit=request.limit,
        offset=request.offset
    )
    return {"data": result, "count": len(result)}


@router.post("/insert")
async def insert_data(request: DatabaseInsertRequest):
    """Insert data into a table."""
    result = await database_service.insert(
        table=request.table,
        data=request.data
    )
    return {"data": result, "count": len(result)}


@router.put("/update")
async def update_data(request: DatabaseUpdateRequest):
    """Update data in a table."""
    result = await database_service.update(
        table=request.table,
        data=request.data,
        filters=request.filters
    )
    return {"data": result, "count": len(result)}


@router.delete("/delete")
async def delete_data(request: DatabaseDeleteRequest):
    """Delete data from a table."""
    result = await database_service.delete(
        table=request.table,
        filters=request.filters
    )
    return {"data": result, "count": len(result)}


@router.get("/{table}/count")
async def count_rows(table: str):
    """Count rows in a table."""
    result = await database_service.count(
        table=table,
        filters=None
    )
    return {"count": result}


@router.get("/{table}/{id}")
async def get_by_id(table: str, id: str, id_column: str = "id"):
    """Get a single row by ID."""
    result = await database_service.get_by_id(
        table=table,
        id_value=id,
        id_column=id_column
    )
    if result:
        return {"data": result}
    from fastapi import HTTPException, status
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Record not found"
    )

