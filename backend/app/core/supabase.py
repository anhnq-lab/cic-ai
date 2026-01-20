from supabase import create_client, Client
from app.core.config import settings

# Supabase client singleton
supabase: Client = create_client(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_KEY)

def get_supabase() -> Client:
    """Dependency to get Supabase client"""
    return supabase
