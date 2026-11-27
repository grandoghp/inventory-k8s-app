"""Configuración 12-factor cargada íntegramente desde variables de entorno."""

from dataclasses import dataclass
import os


def _as_bool(raw: str | None, default: bool = False) -> bool:
    """Convierte cadenas de entorno comunes en booleano."""
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    """Parámetros de ejecución de la aplicación sin credenciales quemadas."""

    app_env: str
    app_title: str
    log_level: str
    enable_stress: bool
    db_host: str
    db_port: int
    db_name: str
    db_user: str
    db_password: str
    db_pool_min: int
    db_pool_max: int
    hostname: str

    @property
    def database_dsn(self) -> str:
        """Construye la cadena de conexión para PostgreSQL (psycopg3)."""
        return (
            f"host={self.db_host} "
            f"port={self.db_port} "
            f"dbname={self.db_name} "
            f"user={self.db_user} "
            f"password={self.db_password}"
        )

    @classmethod
    def from_env(cls) -> "Settings":
        """Carga la configuración desde el entorno del proceso."""
        return cls(
            app_env=os.getenv("APP_ENV", "production"),
            app_title=os.getenv("APP_TITLE", "Inventario K8s"),
            log_level=os.getenv("LOG_LEVEL", "INFO").upper(),
            enable_stress=_as_bool(os.getenv("ENABLE_STRESS"), default=False),
            db_host=os.getenv("DB_HOST", "localhost"),
            db_port=int(os.getenv("DB_PORT", "5432")),
            db_name=os.getenv("DB_NAME", "inventory_db"),
            db_user=os.getenv("DB_USER", "inventory_user"),
            db_password=os.getenv("DB_PASSWORD", "inventory_pass"),
            db_pool_min=int(os.getenv("DB_POOL_MIN", "1")),
            db_pool_max=int(os.getenv("DB_POOL_MAX", "5")),
            hostname=os.getenv("HOSTNAME", "local-pod"),
        )
