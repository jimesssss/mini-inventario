import re
from pathlib import Path
from typing import Any

import psycopg
from dotenv import dotenv_values
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from psycopg.conninfo import conninfo_to_dict
from psycopg.rows import dict_row

mcp = FastMCP("inventario-lectura")
ENV_FILE = Path(__file__).with_name(".env")
READER = "inventario_lector"
IDENTITY_QUERY = """
    SELECT current_user AS identidad, session_user AS sesion,
           NOT (rolsuper OR rolbypassrls OR rolcreaterole OR rolcreatedb
                OR rolreplication) AS sin_privilegios_administrativos,
           pg_catalog.row_security_active('public.productos'::pg_catalog.regclass) AS rls_activa
    FROM pg_catalog.pg_roles
    WHERE rolname = current_user
"""


def _connection_settings() -> dict[str, str]:
    try:
        url = dotenv_values(ENV_FILE, interpolate=False).get("DATABASE_URL")
        if not url:
            raise ValueError
        settings = conninfo_to_dict(url)
    except (OSError, UnicodeError, psycopg.Error, ValueError):
        raise ToolError("Configura DATABASE_URL en mcp-inventario/.env.") from None

    if (
        settings.keys() - {"host", "port", "dbname", "user", "password", "sslmode", "sslrootcert"}
        or not re.fullmatch(r"aws-\d+-[a-z0-9-]+\.pooler\.supabase\.com", settings.get("host", ""))
        or not re.fullmatch(rf"{READER}\.[a-z0-9]+", settings.get("user", ""))
        or settings.get("port", "5432") != "5432"
        or settings.get("dbname") != "postgres"
        or not settings.get("password")
    ):
        raise ToolError("DATABASE_URL debe usar el Session pooler de Supabase como inventario_lector.")

    settings.update(port="5432", sslmode="verify-full")
    return settings


def _fetch_read_only(
    query: str, parameters: tuple[str, ...] = ()
) -> list[dict[str, Any]]:
    settings = _connection_settings()
    try:
        with psycopg.connect(**settings, row_factory=dict_row) as connection:
            with connection.cursor() as cursor:
                cursor.execute("SET TRANSACTION READ ONLY")
                cursor.execute(IDENTITY_QUERY)
                if cursor.fetchone() != {
                    "identidad": READER,
                    "sesion": READER,
                    "sin_privilegios_administrativos": True,
                    "rls_activa": True,
                }:
                    raise ToolError("La conexión requiere el rol inventario_lector sin privilegios administrativos y con RLS activa.")
                cursor.execute(query, parameters)
                return cursor.fetchall()
    except psycopg.Error:
        raise ToolError("No se pudo completar la consulta de solo lectura en Supabase.") from None


@mcp.tool()
def buscar_producto(nombre: str) -> list[dict[str, Any]]:
    """Busca hasta 50 productos por coincidencia parcial en nombre o SKU."""
    nombre = nombre.strip()
    if not nombre:
        raise ValueError("El nombre de búsqueda no puede estar vacío.")

    termino = nombre.replace("!", "!!").replace("%", "!%").replace("_", "!_")
    patron = f"%{termino}%"
    return _fetch_read_only(
        """
        SELECT nombre, sku, cantidad, minimo
        FROM public.productos
        WHERE nombre ILIKE %s ESCAPE '!' OR sku ILIKE %s ESCAPE '!'
        ORDER BY nombre, sku, id
        LIMIT 50
        """,
        (patron, patron),
    )


@mcp.tool()
def stock_bajo() -> list[dict[str, Any]]:
    """Devuelve hasta 50 productos cuya cantidad es menor que su mínimo."""
    return _fetch_read_only(
        """
        SELECT nombre, sku, cantidad, minimo
        FROM public.productos
        WHERE cantidad < minimo
        ORDER BY nombre, sku, id
        LIMIT 50
        """
    )


if __name__ == "__main__":
    mcp.run()
