import json
import os
import asyncio
from pathlib import Path
from sqlalchemy import select
from app.models import SystemSetting

BASE_DIR = Path(__file__).resolve().parent.parent.parent
SETTINGS_FILE = BASE_DIR / "data" / "system_settings_cache.json"

class SettingsCache:
    _cache: dict = {}

    @classmethod
    async def refresh(cls, db):
        # fetch the settings from DB and save to JSON
        result = await db.execute(select(SystemSetting))
        settings = result.scalars().all()
        
        # convert list of objects to key value dict
        cache_data = {s.key: s.value for s in settings}
        
        # update the in-memory cache
        cls._cache = cache_data
        
        # dump it to the JSON file without blocking the event loop
        def write_cache():
            SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
            with open(SETTINGS_FILE, "w") as f:
                json.dump(cache_data, f, indent=4)
                
        await asyncio.to_thread(write_cache)
        print("System settings cache refreshed from the database")   
    
    @classmethod
    def get(cls, key: str, default = None):
        # prioritize in-memory cache
        if cls._cache:
            return cls._cache.get(key, default)

        # if key doesnt exist return the default that will be passed 
        if not SETTINGS_FILE.exists():
            return default
        
        # open the file, load the JSON into cache, return the value of the key 
        with open(SETTINGS_FILE, "r") as f:
            data = json.load(f)
            cls._cache = data
            return data.get(key, default)     