"""
Base CRUD service for all resources
"""
from typing import List, Optional, Dict, Any, Type
from fastapi import HTTPException, status
from app.core.database import DatabaseService
from app.core.event_logger import event_logger
from app.utils.logger import logger
from pydantic import BaseModel


class CRUDBase:
    """Base CRUD service class"""
    
    def __init__(self, db: DatabaseService, table_name: str):
        self.db = db
        self.table_name = table_name
    
    async def create(
        self,
        user_id: str,
        data: Dict[str, Any],
        create_model: Optional[Type[BaseModel]] = None
    ) -> Dict[str, Any]:
        """Create a new record"""
        try:
            # Insert record
            result = self.db.get_table(self.table_name).insert(data).execute()
            
            if not result.data or len(result.data) == 0:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"Failed to create {self.table_name}"
                )
            
            created = result.data[0]
            
            # Log event
            await event_logger.log_create(
                user_id,
                self.table_name,
                created.get("id"),
                {"data": data}
            )
            
            logger.info(f"Created {self.table_name}: {created.get('id')}")
            return created
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error creating {self.table_name}: {str(e)}")
            await event_logger.log_error(user_id, self.table_name, "create", str(e))
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create {self.table_name}: {str(e)}"
            )
    
    async def get_by_id(
        self,
        user_id: str,
        record_id: str
    ) -> Optional[Dict[str, Any]]:
        """Get a record by ID"""
        try:
            result = self.db.get_table(self.table_name).select("*").eq("id", record_id).execute()
            
            if not result.data or len(result.data) == 0:
                return None
            
            record = result.data[0]
            
            # Log event
            await event_logger.log_read(user_id, self.table_name, record_id)
            
            return record
            
        except Exception as e:
            logger.error(f"Error getting {self.table_name} by ID: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get {self.table_name}"
            )
    
    async def get_all(
        self,
        user_id: str,
        filters: Optional[Dict[str, Any]] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
        order_by: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get all records with optional filters"""
        try:
            query = self.db.get_table(self.table_name).select("*")
            
            # Apply filters
            if filters:
                for key, value in filters.items():
                    query = query.eq(key, value)
            
            # Apply ordering
            if order_by:
                query = query.order(order_by)
            
            # Apply pagination
            if limit:
                query = query.limit(limit)
            if offset:
                query = query.offset(offset)
            
            result = query.execute()
            
            # Log event
            await event_logger.log_read(user_id, self.table_name, None, {"filters": filters})
            
            return result.data or []
            
        except Exception as e:
            logger.error(f"Error getting all {self.table_name}: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to get {self.table_name} records"
            )
    
    async def update(
        self,
        user_id: str,
        record_id: str,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update a record"""
        try:
            # Check if record exists
            existing = await self.get_by_id(user_id, record_id)
            if not existing:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"{self.table_name} not found"
                )
            
            # Update record
            result = self.db.get_table(self.table_name).update(data).eq("id", record_id).execute()
            
            if not result.data or len(result.data) == 0:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=f"Failed to update {self.table_name}"
                )
            
            updated = result.data[0]
            
            # Log event
            await event_logger.log_update(
                user_id,
                self.table_name,
                record_id,
                {"data": data}
            )
            
            logger.info(f"Updated {self.table_name}: {record_id}")
            return updated
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error updating {self.table_name}: {str(e)}")
            await event_logger.log_error(user_id, self.table_name, "update", str(e))
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to update {self.table_name}: {str(e)}"
            )
    
    async def delete(
        self,
        user_id: str,
        record_id: str
    ) -> bool:
        """Delete a record"""
        try:
            # Check if record exists
            existing = await self.get_by_id(user_id, record_id)
            if not existing:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"{self.table_name} not found"
                )
            
            # Delete record
            result = self.db.get_table(self.table_name).delete().eq("id", record_id).execute()
            
            # Log event
            await event_logger.log_delete(
                user_id,
                self.table_name,
                record_id
            )
            
            logger.info(f"Deleted {self.table_name}: {record_id}")
            return True
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error deleting {self.table_name}: {str(e)}")
            await event_logger.log_error(user_id, self.table_name, "delete", str(e))
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to delete {self.table_name}: {str(e)}"
            )

