
from typing import Any, List

from supabase import Client, create_client

try:

    from app.config import config

    from app.database import DatabaseManager

except ModuleNotFoundError:

    from config import config

    from database import DatabaseManager

class SyncEngine:

    def __init__(self, db_manager: DatabaseManager):

        self.db = db_manager

        self.client: Any = None

        self._init_client()

    def _init_client(self) -> None:

        if (

            config.SUPABASE_URL

            and "your-project-id" not in config.SUPABASE_URL

            and config.SUPABASE_KEY

            and "placeholder" not in config.SUPABASE_KEY

        ):

            try:

                self.client = create_client(config.SUPABASE_URL, config.SUPABASE_KEY)

            except Exception:

                self.client = None

    def sync(self) -> bool:

        if not self.client:

            return False

        try:

            # 1. Sync Transactions

            unsynced = self.db.get_unsynced_transactions()

            if unsynced:

                push_payload: List[dict] = []

                synced_ids: List[str] = []

                for item in unsynced:

                    push_payload.append(

                        {

                            "id": item["id"],

                            "amount": item["amount"],

                            "type": item["type"],

                            "category": item["category"],

                            "sub_category": item.get("sub_category"),

                            "sub_detail": item.get("sub_detail"),

                            "custom_reason": item.get("custom_reason"),

                            "counterparty": item.get("counterparty"),

                            "location": item.get("location"),

                            "payment_mode": item.get("payment_mode", "UPI"),

                            "date": item["date"],

                            "created_at": item["created_at"],

                            "is_settled": bool(item.get("is_settled", 0)),

                        }

                    )

                    synced_ids.append(item["id"])

                self.client.table("transactions").upsert(push_payload).execute()

                self.db.mark_transactions_synced(synced_ids)

            response = (

                self.client.table("transactions")

                .select("*")

                .order("date", desc=True)

                .execute()

            )

            if response and hasattr(response, "data") and response.data:

                self.db.merge_remote_transactions(response.data)

            # 2. Sync Preferences (Dark/Light Mode)

            local_theme = self.db.get_preference("theme_mode", "LIGHT")

            self.client.table("preferences").upsert([{"key": "theme_mode", "value": local_theme}]).execute()

            pref_res = self.client.table("preferences").select("*").eq("key", "theme_mode").execute()

            if pref_res and hasattr(pref_res, "data") and pref_res.data:

                remote_theme = pref_res.data[0].get("value")

                if remote_theme and remote_theme != local_theme:

                    self.db.set_preference("theme_mode", remote_theme)

            return True

        except Exception:

            return False

