import httpx
import logging
from typing import Any, Dict, Optional


logger = logging.getLogger(__name__)

class CalendlyAPIError(Exception):
    """Custom exception for Calendly API errors."""

    def __init__(self, status_code: int, title: str, message: str, details: Optional[Any] = None):
        super().__init__(f"[{status_code}] {title}: {message}")
        self.status_code = status_code
        self.title = title
        self.message = message
        self.details = details


class CalendlyIntegrationClient:
    """Client for interacting with the Calendly API v2.0.0."""

    BASE_URL = "https://api.calendly.com"

    def __init__(self, access_token: str, timeout: float = 30.0):
        """Initializes the Calendly API client with a Bearer token and timeout."""
        self.access_token = access_token
        self.timeout = timeout
        self.headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    def _handle_response(self, response):
        logger.info(
            "Calendly API response received: HTTP %s",
            response.status_code
        )

        if response.status_code in (200, 201):
            return response.json()

        logger.error(
            "Calendly API request failed: HTTP %s",
            response.status_code
        )

        try:
            error_data = response.json()
        except ValueError:
            error_data = {"message": response.text}

        title = error_data.get("title", "API Error")
        message = error_data.get("message", "Request failed")

        raise CalendlyAPIError(
            response.status_code,
            title,
            message,
            error_data
        )

    def create_event_type(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Creates an event type with one host."""
        url = f"{self.BASE_URL}/event_types"
        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(url, headers=self.headers, json=data)
            return self._handle_response(response)

    def list_event_types(
        self,
        active: Optional[bool] = None,
        organization: Optional[str] = None,
        user: Optional[str] = None,
        user_availability_schedule: Optional[str] = None,
        sort: Optional[str] = None,
        admin_managed: Optional[bool] = None,
        page_token: Optional[str] = None,
        count: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Returns all Event Types associated with a specified User or Organization."""
        url = f"{self.BASE_URL}/event_types"
        params: Dict[str, Any] = {}
        if active is not None:
            params["active"] = active
        if organization is not None:
            params["organization"] = organization
        if user is not None:
            params["user"] = user
        if user_availability_schedule is not None:
            params["user_availability_schedule"] = user_availability_schedule
        if sort is not None:
            params["sort"] = sort
        if admin_managed is not None:
            params["admin_managed"] = admin_managed
        if page_token is not None:
            params["page_token"] = page_token
        if count is not None:
            params["count"] = count

        with httpx.Client(timeout=self.timeout) as client:
            response = client.get(url, headers=self.headers, params=params)
            return self._handle_response(response)

    def list_organization_memberships(
        self,
        page_token: Optional[str] = None,
        count: Optional[int] = None,
        email: Optional[str] = None,
        organization: Optional[str] = None,
        user: Optional[str] = None,
        role: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Lists Organization Memberships for users belonging to an organization."""
        url = f"{self.BASE_URL}/organization_memberships"
        params: Dict[str, Any] = {}
        if page_token is not None:
            params["page_token"] = page_token
        if count is not None:
            params["count"] = count
        if email is not None:
            params["email"] = email
        if organization is not None:
            params["organization"] = organization
        if user is not None:
            params["user"] = user
        if role is not None:
            params["role"] = role

        with httpx.Client(timeout=self.timeout) as client:
            response = client.get(url, headers=self.headers, params=params)
            return self._handle_response(response)

    def list_scheduled_events(
        self,
        user: Optional[str] = None,
        organization: Optional[str] = None,
        invitee_email: Optional[str] = None,
        status: Optional[str] = None,
        sort: Optional[str] = None,
        min_start_time: Optional[str] = None,
        max_start_time: Optional[str] = None,
        page_token: Optional[str] = None,
        count: Optional[int] = None,
        group: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Returns a list of scheduled Events."""
        url = f"{self.BASE_URL}/scheduled_events"
        params: Dict[str, Any] = {}
        if user is not None:
            params["user"] = user
        if organization is not None:
            params["organization"] = organization
        if invitee_email is not None:
            params["invitee_email"] = invitee_email
        if status is not None:
            params["status"] = status
        if sort is not None:
            params["sort"] = sort
        if min_start_time is not None:
            params["min_start_time"] = min_start_time
        if max_start_time is not None:
            params["max_start_time"] = max_start_time
        if page_token is not None:
            params["page_token"] = page_token
        if count is not None:
            params["count"] = count
        if group is not None:
            params["group"] = group

        with httpx.Client(timeout=self.timeout) as client:
            response = client.get(url, headers=self.headers, params=params)
            return self._handle_response(response)

    def get_current_user(self) -> Dict[str, Any]:
        """Returns basic information about your user account."""
        url = f"{self.BASE_URL}/users/me"
        with httpx.Client(timeout=self.timeout) as client:
            response = client.get(url, headers=self.headers)
            return self._handle_response(response)

    def get_user(self, uuid: str) -> Dict[str, Any]:
        """Returns information about a specified User."""
        url = f"{self.BASE_URL}/users/{uuid}"
        with httpx.Client(timeout=self.timeout) as client:
            response = client.get(url, headers=self.headers)
            return self._handle_response(response)