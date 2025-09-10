from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings
import logging
import os

logger = logging.getLogger(__name__)

# MongoDB client
client = None
database = None

async def init_db():
    """Initialize MongoDB connection"""
    global client, database
    
    try:
        # Create MongoDB client
        client = AsyncIOMotorClient(settings.MONGODB_URL)
        database = client.get_default_database()
        
        # Test connection
        await client.admin.command('ping')
        logger.info("MongoDB connection successful")
        
    except Exception as e:
        logger.warning(f"MongoDB connection failed: {e}")
        logger.info("Continuing without database - using in-memory storage")

def get_database():
    """Get database instance"""
    return database

async def close_db():
    """Close database connection"""
    if client:
        client.close()
