"""HTTP client for the link-features service; no server engine imports."""
import base64
import time
from io import BytesIO
from dataclasses import dataclass
from uuid import uuid4
from urllib.parse import quote
import requests
from PIL import Image

class FeaturesError(RuntimeError):
    """Service, transport, or response decoding failure."""
    def __init__(self, message, result=None):
        super().__init__(message)
        self.result = result

@dataclass
class APIResult:
    kind: str
    data: object
    response: requests.Response | None = None

    def raise_for_error(self):
        if self.kind in {"http_error", "request_error", "error"} or (
            isinstance(self.data, dict) and self.data.get("status") == "error"
        ):
            raise FeaturesError(str(self.data), self)
        return self

    @property
    def payload(self):
        self.raise_for_error()
        return self.data.get("data", self.data) if isinstance(self.data, dict) else self.data

class FeaturesClient:
    """One isolated features runtime. Coordinates use (latitude, longitude).

    user is an optional label, not an authenticated account. session_id is the
    runtime key sent as legacy user_id. Connecting with session_id and token
    attaches without registration; registering an existing ID resets its worker.
    """
    def __init__(self, base_url="http://features:8080", *, user=None,
                 session_id=None, token=None, auto_register=True, timeout=120):
        if token is not None and session_id is None:
            raise ValueError("session_id is required with token")
        self.base_url = base_url.rstrip("/")
        self.user = user
        self.user_id = session_id
        self.token = token
        self.timeout = timeout
        if auto_register and token is None:
            self.register()

    @property
    def session_id(self):
        return self.user_id

    def register(self, user=None):
        """Create a fresh runtime; an optional user label remains separate."""
        if user is not None:
            self.user = user
        new_id = "features-" + uuid4().hex
        response = requests.post(self.base_url + "/register",
                                 params={"user_id": new_id}, timeout=self.timeout)
        response.raise_for_status()
        data = response.json()
        self.user_id, self.token = data["user_id"], data["token"]
        return APIResult("json", data, response)

    def connect(self):
        if self.token is None:
            self.register()
        return self

    def request(self, route, params=None, body=None, method="get", timeout=None):
        self.connect()
        url = f"{self.base_url}/{quote(self.user_id, safe='')}/{route.lstrip('/')}"
        try:
            response = requests.request(method, url, params=params, json=body,
                headers={"X-Token": self.token}, timeout=timeout or self.timeout)
            response.raise_for_status()
            result = self._parse_response(response)
            result.raise_for_error()
            return result
        except requests.HTTPError as exc:
            result = APIResult("http_error", str(exc), exc.response)
            raise FeaturesError(str(exc), result) from exc
        except requests.RequestException as exc:
            raise FeaturesError(str(exc), APIResult("request_error", str(exc))) from exc

    def workers_status(self):
        response = requests.get(self.base_url + "/status", timeout=self.timeout)
        response.raise_for_status()
        return self._parse_response(response)

    def close_worker(self):
        if not self.user_id or not self.token:
            raise FeaturesError("Client has no registered session")
        response = requests.delete(
            f"{self.base_url}/workers/{quote(self.user_id, safe='')}",
            headers={"X-Token": self.token}, timeout=self.timeout)
        response.raise_for_status()
        return self._parse_response(response)

    def _parse_response(self, response):
        ctype = (response.headers.get("content-type") or "").lower()

        if "application/json" in ctype:
            return self._parse_json_payload(response.json(), response)

        if ctype.startswith("image/"):
            image = Image.open(BytesIO(response.content))
            return APIResult("image", image, response)

        if "text/" in ctype:
            return APIResult("text", response.text, response)

        return APIResult("bytes", response.content, response)

    def _parse_json_payload(self, data, response):
        if not isinstance(data, dict):
            return APIResult("json", data, response)

        status = str(data.get("status", "")).lower()
        kind = data.get("kind")
        payload = data.get("data")

        if kind == "image" and status == "ok":
            image = Image.open(BytesIO(base64.b64decode(payload)))
            return APIResult("image", image, response)

        if kind == "text":
            return APIResult(
                "text",
                {"status": status, "data": payload},
                response,
            )

        return APIResult("json", data, response)

    def link(
        self,
        tx,
        rx,
        prepare_link=True,
        retry_busy=False,
        **kwargs,
    ):
        tx_lat, tx_lon = tx
        rx_lat, rx_lon = rx

        params = {
            "tx_lat": tx_lat,
            "tx_lon": tx_lon,
            "rx_lat": rx_lat,
            "rx_lon": rx_lon,
            **kwargs,
        }

        while True:
            result = self.request(
                "set_link",
                params=params,
                method="post",
            )

            busy = (
                result.response is not None
                and result.response.status_code == 503
            )

            if not busy or not retry_busy:
                break

            try:
                retry_after = float(
                    result.response.headers.get("Retry-After", "1")
                )
            except (TypeError, ValueError):
                retry_after = 1.0

            time.sleep(retry_after)

        result.raise_for_error()
        if prepare_link:
            return self.request(
                "prepare_profiles",
                method="post",
            )

        return result

    def link_area(self, ds_string):
        return self.request(
            "link_area",
            params={"ds_string": ds_string},
            method="get",
        )

    def link_profile(self, v_h=0, **kwargs):
        return self.request(
            "link_profile",
            params={"v_h": v_h},
            body={"options": kwargs},
            method="post",
        )

    def lulc_fresnel(self, **kwargs):
        return self.request(
            "lulc_fresnel",
            body={"options": kwargs},
            method="post",
        )

    def dem_tiles(self, ds_string, **kwargs):
        params = {"ds_string": ds_string}

        for option in ["downscale", "minio_time", "direction", "reverse"]:
            if option in kwargs:
                params[option] = kwargs[option]

        return self.request(
            "show_tiff_band",
            params=params,
            method="get",
        )

    def dem_profiles(self, v_h=0, v_v=0, **kwargs):
        return self.request(
            "show_profiles",
            params={"v_h": v_h, "v_v": v_v},
            body={"options": kwargs},
            method="post",
        )

    def dem_surface(self, ds, **kwargs):
        return self.request(
            "plot_surface_dict",
            params={"ds_string": ds},
            body={"options": kwargs},
            method="post",
        )

    def bldg_prepare(self):
        return self.request(
            "prepare_bldg",
            params={},
            method="get",
            timeout=120,
        )

    def bldg_fresnel(self, **kwargs):
        kwargs["base64"] = True

        return self.request(
            "bldg_fresnel",
            body={"options": kwargs},
            method="post",
        )

    def bldg_profile(self, filtered=False, **kwargs):
        kwargs["base64"] = True

        return self.request(
            "bldg_profile",
            params={"filtered": filtered},
            body={"options": kwargs},
            method="post",
        )

    def bldg_filter(self, v_v=-1, v_h=-1):
        return self.request(
            "bldg_filter",
            params={"v_v": v_v, "v_h": v_h},
            method="get",
        )

    def bldg_invasions(self):
        return self.request(
            "bldg_invasions",
            params={},
            method="get",
        )

    def bldg_browser(self, order_by_invasion=False, **kwargs):
        kwargs["base64"] = True

        return self.request(
            "bldg_browser",
            params={"order_by_invasion": order_by_invasion},
            body={"options": kwargs},
            method="post",
        )

    def bldg_next_invasion(self):
        return self.request(
            "bldg_next_invasion",
            params={},
            method="get",
        )

    def link_features(self):
        return self.request(
            "link_features",
            params={},
            method="get",
        )

    def point_samples(
        self,
        points: list[tuple[float, float]],
        ds_string: str = "DTM",
        nodata_value: float | None = 0,
    ) -> APIResult:
        body = {
            "coords_list": [
                {"lat": lat, "lon": lon}
                for lat, lon in points
            ]
        }

        return self.request(
            "point_samples",
            params={
                "ds_string": ds_string,
                "nodata_value": nodata_value,
            },
            body=body,
            method="post",
        )
