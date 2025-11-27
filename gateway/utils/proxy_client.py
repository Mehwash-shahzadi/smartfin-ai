# proxy_client.py
import httpx
import os
from dotenv import load_dotenv
from typing import Dict, Any, Optional

load_dotenv()

# Use environment variables (set in .env or Docker)
LLM_SERVICE_URL = os.getenv("LLM_SERVICE_URL", "http://localhost:8001")
DB_SERVICE_URL = os.getenv("DB_SERVICE_URL", "http://localhost:8002")


class ProxyClient:
    """HTTP client for proxying requests to microservices with better error logging"""

    def __init__(self):
        self.client = httpx.AsyncClient(timeout=30.0)

    async def close(self):
        await self.client.aclose()

    async def proxy_to_llm(self, endpoint: str, method: str = "POST", data: Dict = None) -> Any:
        """Proxy request to LLM service"""
        return await self._proxy(LLM_SERVICE_URL, endpoint, method, data, service_name="LLM")

    async def proxy_to_db(self, endpoint: str, method: str = "GET", data: Dict = None) -> Any:
        """Proxy request to DB service"""
        return await self._proxy(DB_SERVICE_URL, endpoint, method, data, service_name="DB")

    async def _proxy(
        self,
        base_url: str,
        endpoint: str,
        method: str,
        data: Optional[Dict],
        service_name: str
    ) -> Any:
        """
        Internal proxy method with full logging and proper error passthrough
        """
        url = f"{base_url}{endpoint}"
        print(f"\nPROXY → {service_name} SERVICE")
        print(f"   Method: {method}")
        print(f"   URL: {url}")
        if data is not None:
            print(f"   Data: {data}")
        else:
            print(f"   Data: None")

        try:
            # Choose HTTP method
            if method == "GET":
                response = await self.client.get(url)
            elif method == "POST":
                response = await self.client.post(url, json=data)
            elif method == "PUT":
                response = await self.client.put(url, json=data)
            elif method == "DELETE":
                response = await self.client.delete(url)
            else:
                raise ValueError(f"Unsupported method: {method}")

            # Log response
            print(f"   ← Response: {response.status_code}")

            # If error status (4xx, 5xx), return full detail
            if response.status_code >= 400:
                try:
                    error_body = response.json()
                except:
                    error_body = response.text

                print(f"   ERROR {response.status_code}: {error_body}")
                return {
                    "detail": error_body,
                    "status_code": response.status_code
                }

            # Success: return JSON
            return response.json()

        except httpx.ConnectError as e:
            error_msg = f"Cannot connect to {service_name} service at {base_url}"
            print(f"   CONNECTION FAILED: {error_msg}")
            return {"detail": error_msg, "status_code": 502}

        except httpx.RequestError as e:
            error_msg = f"Request failed to {service_name} service: {str(e)}"
            print(f"   REQUEST ERROR: {error_msg}")
            return {"detail": error_msg, "status_code": 502}

        except Exception as e:
            error_msg = f"Unexpected proxy error: {str(e)}"
            print(f"   UNEXPECTED ERROR: {error_msg}")
            return {"detail": error_msg, "status_code": 500}


# Singleton instance
proxy_client = ProxyClient()


async def get_proxy_client() -> ProxyClient:
    return proxy_client