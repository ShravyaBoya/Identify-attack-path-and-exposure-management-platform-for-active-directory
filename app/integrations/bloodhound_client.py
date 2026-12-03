import base64
import hashlib
import hmac
import os
from datetime import datetime
from urllib.parse import urlsplit

import requests
from dotenv import load_dotenv

load_dotenv()


class BloodHoundClient:
    def __init__(self):
        self.base_url = os.environ["BLOODHOUND_URL"].rstrip("/")
        self.token_id = os.environ["BLOODHOUND_TOKEN_ID"].strip()
        self.token_key = os.environ["BLOODHOUND_TOKEN_KEY"].strip()

        if not self.token_id or not self.token_key:
            raise ValueError("BloodHound API credentials are missing")

        self.session = requests.Session()

    def _signed_headers(self, method, uri, body=None):
        # Match the official BloodHound HMAC-SHA256 signing example.
        digester = hmac.new(
            self.token_key.encode(),
            None,
            hashlib.sha256,
        )

        digester.update(f"{method}{uri}".encode())

        digester = hmac.new(
            digester.digest(),
            None,
            hashlib.sha256,
        )

        # Use the local timezone and the timestamp format from the docs.
        request_date = datetime.now().astimezone().isoformat("T")
        digester.update(request_date[:13].encode())

        digester = hmac.new(
            digester.digest(),
            None,
            hashlib.sha256,
        )

        if body is not None:
            digester.update(body)

        signature = base64.b64encode(digester.digest()).decode("ascii")

        return {
            "Authorization": f"bhesignature {self.token_id}",
            "RequestDate": request_date,
            "Signature": signature,
            "User-Agent": "ad-exposure-platform/0.1",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    def get(self, endpoint):
        uri = "/" + endpoint.lstrip("/")

        # Prevent accidentally sending credentials to another host.
        parsed = urlsplit(uri)
        if parsed.scheme or parsed.netloc:
            raise ValueError("Endpoint must be a relative API path")

        response = self.session.get(
            self.base_url + uri,
            headers=self._signed_headers("GET", uri),
            timeout=15,
        )

        if not response.ok:
            raise requests.HTTPError(
                f"BloodHound API returned HTTP {response.status_code}: "
                f"{response.text[:1000]}",
                response=response,
            )

        return response.json()

    def get_available_domains(self):
        return self.get("/api/v2/available-domains")
