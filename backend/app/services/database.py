"""
Supabase Database Helper Functions
"""
from typing import Optional, Dict, Any, List
from supabase import Client
from app.core.supabase_client import supabase
from app.utils.logger import logger
from fastapi import HTTPException, status


class DatabaseService:
    """Service for handling database operations with Supabase."""
    
    def __init__(self, client: Optional[Client] = None):
        self.client = client or supabase
    
    async def select(
        self,
        table: str,
        columns: Optional[str] = "*",
        filters: Optional[Dict[str, Any]] = None,
        order_by: Optional[str] = None,
        limit: Optional[int] = None,
        offset: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Select data from a table.
        
        Args:
            table: Table name
            columns: Columns to select (default: "*")
            filters: Dictionary of filters (e.g., {"id": 1, "name": "test"})
            order_by: Column to order by (e.g., "created_at.desc")
            limit: Maximum number of rows to return
            offset: Number of rows to skip
            
        Returns:
            List of dictionaries containing row data
            
        Raises:
            HTTPException: If query fails
        """
        try:
            query = self.client.table(table).select(columns)
            
            # Apply filters
            if filters:
                for key, value in filters.items():
                    if isinstance(value, dict):
                        # Handle operators like {"gte": 10}
                        for op, op_value in value.items():
                            query = getattr(query, op)(key, op_value)
                    elif isinstance(value, list):
                        # Handle IN queries
                        query = query.in_(key, value)
                    else:
                        # Simple equality
                        query = query.eq(key, value)
            
            # Apply ordering
            if order_by:
                if "." in order_by:
                    col, direction = order_by.split(".", 1)
                    if direction.lower() == "desc":
                        query = query.order(col, desc=True)
                    else:
                        query = query.order(col, desc=False)
                else:
                    query = query.order(order_by)
            
            # Apply limit and offset
            if limit:
                query = query.limit(limit)
            if offset:
                query = query.offset(offset)
            
            response = query.execute()
            return response.data if response.data else []
        except Exception as e:
            logger.error(f"Select error for table {table}: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Database query failed: {str(e)}"
            )
    
    async def insert(
        self,
        table: str,
        data: Dict[str, Any] | List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Insert data into a table.
        
        Args:
            table: Table name
            data: Single dictionary or list of dictionaries to insert
            
        Returns:
            List of inserted rows
            
        Raises:
            HTTPException: If insert fails
        """
        try:
            response = self.client.table(table).insert(data).execute()
            
            if not response.data:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Failed to insert data"
                )
            
            logger.info(f"Inserted {len(response.data)} row(s) into {table}")
            return response.data
        except Exception as e:
            logger.error(f"Insert error for table {table}: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Database insert failed: {str(e)}"
            )
    
    async def update(
        self,
        table: str,
        data: Dict[str, Any],
        filters: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Update data in a table.
        
        Args:
            table: Table name
            data: Dictionary of fields to update
            filters: Dictionary of filters to identify rows to update
            
        Returns:
            List of updated rows
            
        Raises:
            HTTPException: If update fails
        """
        try:
            query = self.client.table(table).update(data)
            
            # Apply filters
            for key, value in filters.items():
                query = query.eq(key, value)
            
            response = query.execute()
            
            if not response.data:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="No rows found to update"
                )
            
            logger.info(f"Updated {len(response.data)} row(s) in {table}")
            return response.data
        except Exception as e:
            logger.error(f"Update error for table {table}: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Database update failed: {str(e)}"
            )
    
    async def delete(
        self,
        table: str,
        filters: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Delete data from a table.
        
        Args:
            table: Table name
            filters: Dictionary of filters to identify rows to delete
            
        Returns:
            List of deleted rows
            
        Raises:
            HTTPException: If delete fails
        """
        try:
            query = self.client.table(table).delete()
            
            # Apply filters
            for key, value in filters.items():
                query = query.eq(key, value)
            
            response = query.execute()
            
            if not response.data:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="No rows found to delete"
                )
            
            logger.info(f"Deleted {len(response.data)} row(s) from {table}")
            return response.data
        except Exception as e:
            logger.error(f"Delete error for table {table}: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Database delete failed: {str(e)}"
            )
    
    async def get_by_id(
        self,
        table: str,
        id_value: Any,
        id_column: str = "id"
    ) -> Optional[Dict[str, Any]]:
        """
        Get a single row by ID.
        
        Args:
            table: Table name
            id_value: ID value to search for
            id_column: Name of the ID column (default: "id")
            
        Returns:
            Dictionary containing row data or None if not found
            
        Raises:
            HTTPException: If query fails
        """
        try:
            response = self.client.table(table).select("*").eq(id_column, id_value).execute()
            
            if response.data and len(response.data) > 0:
                return response.data[0]
            return None
        except Exception as e:
            logger.error(f"Get by ID error for table {table}: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Database query failed: {str(e)}"
            )
    
    async def count(
        self,
        table: str,
        filters: Optional[Dict[str, Any]] = None
    ) -> int:
        """
        Count rows in a table.
        
        Args:
            table: Table name
            filters: Optional dictionary of filters
            
        Returns:
            Number of rows matching the filters
            
        Raises:
            HTTPException: If query fails
        """
        try:
            query = self.client.table(table).select("*", count="exact")
            
            # Apply filters
            if filters:
                for key, value in filters.items():
                    query = query.eq(key, value)
            
            response = query.execute()
            return response.count if hasattr(response, 'count') and response.count else 0
        except Exception as e:
            logger.error(f"Count error for table {table}: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Database count failed: {str(e)}"
            )
    
    async def upsert(
        self,
        table: str,
        data: Dict[str, Any] | List[Dict[str, Any]],
        on_conflict: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Insert or update data (upsert).
        
        Args:
            table: Table name
            data: Single dictionary or list of dictionaries to upsert
            on_conflict: Column name to use for conflict resolution
            
        Returns:
            List of upserted rows
            
        Raises:
            HTTPException: If upsert fails
        """
        try:
            query = self.client.table(table).upsert(data)
            
            if on_conflict:
                query = query.on_conflict(on_conflict)
            
            response = query.execute()
            
            if not response.data:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Failed to upsert data"
                )
            
            logger.info(f"Upserted {len(response.data)} row(s) into {table}")
            return response.data
        except Exception as e:
            logger.error(f"Upsert error for table {table}: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Database upsert failed: {str(e)}"
            )


# Create a singleton instance
database_service = DatabaseService()

