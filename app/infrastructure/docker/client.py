import asyncio
import io
import tarfile as tarlib

import docker
from docker.errors import DockerException

from app.domain.exceptions import DockerOperationError


class DockerClient:
    def __init__(self) -> None:
        try:
            self._client = docker.from_env()
        except DockerException as e:
            raise DockerOperationError(f"Cannot connect to Docker daemon: {e}") from e

    async def run_container(
        self,
        image: str,
        name: str,
        env: dict[str, str],
        labels: dict[str, str],
        network: str = "traefik-net",
        memory_limit: str | None = None,
        cpu_limit: float | None = None,
    ) -> str:
        kwargs: dict = dict(
            image=image,
            name=name,
            detach=True,
            environment=env,
            labels=labels,
            network=network,
            restart_policy={"Name": "unless-stopped"},
        )
        if memory_limit:
            kwargs["mem_limit"] = memory_limit
        if cpu_limit is not None:
            # Docker expects nano-CPUs (1 CPU = 1e9)
            kwargs["nano_cpus"] = int(cpu_limit * 1e9)

        def _run() -> str:
            try:
                # containers.run() pulls the image from Docker Hub if not cached,
                # then starts the container — this can take seconds to minutes
                container = self._client.containers.run(**kwargs)
                return container.id
            except DockerException as e:
                raise DockerOperationError(str(e)) from e

        # offload blocking Docker SDK call to a thread so the async loop stays free
        return await asyncio.to_thread(_run)

    async def stop_container(self, container_id: str) -> None:
        def _stop() -> None:
            try:
                container = self._client.containers.get(container_id)
                container.stop(timeout=10)
            except DockerException:
                pass

        await asyncio.to_thread(_stop)

    async def remove_container(self, container_id: str) -> None:
        def _remove() -> None:
            try:
                container = self._client.containers.get(container_id)
                container.remove(force=True)
            except DockerException:
                pass

        await asyncio.to_thread(_remove)

    async def image_exists_locally(self, image: str) -> bool:
        def _check() -> bool:
            try:
                self._client.images.get(image)
                return True
            except docker.errors.ImageNotFound:
                return False
            except DockerException:
                return False

        return await asyncio.to_thread(_check)

    async def build_image(self, tag: str, html: str, css: str) -> None:
        full_html = (
            "<!DOCTYPE html>\n"
            "<html>\n"
            "<head>\n"
            "  <meta charset=\"UTF-8\">\n"
            "  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">\n"
            f"  <style>\n{css}\n  </style>\n"
            "</head>\n"
            f"<body>\n{html}\n</body>\n"
            "</html>"
        )

        dockerfile_bytes = (
            b"FROM nginx:alpine\n"
            b"COPY index.html /usr/share/nginx/html/index.html\n"
        )
        html_bytes = full_html.encode("utf-8")

        buf = io.BytesIO()
        with tarlib.open(fileobj=buf, mode="w") as tar:
            df_info = tarlib.TarInfo("Dockerfile")
            df_info.size = len(dockerfile_bytes)
            tar.addfile(df_info, io.BytesIO(dockerfile_bytes))

            html_info = tarlib.TarInfo("index.html")
            html_info.size = len(html_bytes)
            tar.addfile(html_info, io.BytesIO(html_bytes))

        buf.seek(0)

        def _build() -> None:
            try:
                # custom_context=True tells the SDK that fileobj is a tar archive
                # of the build context, NOT a plain Dockerfile text file.
                # Without it the SDK sends the raw tar bytes to the daemon as
                # Dockerfile text, causing "unknown instruction: Dockerfile\x00..." errors.
                self._client.images.build(
                    fileobj=buf,
                    custom_context=True,
                    tag=tag,
                    rm=True,
                    forcerm=True,
                )
            except DockerException as e:
                raise DockerOperationError(str(e)) from e

        await asyncio.to_thread(_build)

    async def pull_image(self, image: str) -> None:
        def _pull() -> None:
            try:
                self._client.images.pull(image)
            except DockerException as e:
                raise DockerOperationError(str(e)) from e

        await asyncio.to_thread(_pull)

    async def get_container_status(self, container_id: str) -> str | None:
        def _status() -> str | None:
            try:
                container = self._client.containers.get(container_id)
                return container.status
            except DockerException:
                return None

        return await asyncio.to_thread(_status)
