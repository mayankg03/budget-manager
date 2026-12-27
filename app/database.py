class DatabaseManager:
    def __init__(self, db_path: Optional[str] = None):
        if db_path is None:
            base_dir = (
                os.environ.get("FLET_APP_STORAGE_DATA")
                or os.environ.get("HOME")
                or os.path.expanduser("~")
            )
            data_dir = os.path.join(base_dir, ".budget_manager")
            try:
                os.makedirs(data_dir, exist_ok=True)
                test_file = os.path.join(data_dir, ".write_test")
                with open(test_file, "w") as f:
                    f.write("1")
                os.remove(test_file)
            except Exception:
                data_dir = os.path.abspath(os.path.dirname(__file__))
            self.db_path = os.path.join(data_dir, "budget_manager.db")
        else:
            self.db_path = db_path
        self._init_tables()
        self._run_migrations()
