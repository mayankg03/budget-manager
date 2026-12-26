import os


class AppConfig:
    def __init__(self):
        # Bind your Supabase credentials here or via environment variables
        self.SUPABASE_URL: str = os.getenv(
            "SUPABASE_URL", "https://wizfelltxoiuwbrsuzch.supabase.co"
        )
        self.SUPABASE_KEY: str = os.getenv(
            "SUPABASE_KEY", "sb_publishable_or_anon_jwt_key_placeholder"
        )
        self.DEFAULT_BUDGET_CAP: float = 10000.0
        self.APP_TITLE: str = "Budget Manager"


config = AppConfig()
