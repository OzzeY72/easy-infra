def build_traefik_labels(subdomain: str, container_name: str) -> dict[str, str]:
    """Generate Traefik v3 routing labels for a tenant container."""
    router = container_name.replace(".", "-")
    return {
        "traefik.enable": "true",
        f"traefik.http.routers.{router}.rule": f"Host(`{subdomain}`)",
        f"traefik.http.routers.{router}.entrypoints": "websecure",
        f"traefik.http.routers.{router}.tls": "true",
        f"traefik.http.routers.{router}.tls.certresolver": "letsencrypt",
        # redirect http → https
        f"traefik.http.routers.{router}-http.rule": f"Host(`{subdomain}`)",
        f"traefik.http.routers.{router}-http.entrypoints": "web",
        f"traefik.http.routers.{router}-http.middlewares": f"{router}-redirect",
        f"traefik.http.middlewares.{router}-redirect.redirectscheme.scheme": "https",
        f"traefik.http.middlewares.{router}-redirect.redirectscheme.permanent": "true",
    }
