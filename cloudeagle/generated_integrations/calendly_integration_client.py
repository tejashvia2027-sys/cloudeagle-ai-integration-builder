import logging
import httpx
from typing import Any, Dict, Optional

BASE_URL = "https://api.calendly.com"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("CalendlyIntegrationClient")


class CalendlyIntegrationClient:
    """A complete reusable REST API client for the Calendly API version 2.0.0."""

    def __init__(self, token: str, timeout: float = 30.0) -> None:
        """Initializes the Calendly API client with Bearer Token authentication."""
        if not token:
            raise ValueError("A valid bearer token or personal access token must be provided.")
        
        self.base_url = BASE_URL
        self.timeout = timeout
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        self.client = httpx.Client(
            base_url=self.base_url,
            headers=self.headers,
            timeout=self.timeout
        )

    def _request(self, method: str, path: str, params: Optional[Dict[Any, Any]] = None, json_data: Optional[Dict[Any, Any]] = None) -> Any:
        """Sends an HTTP request and handles logging, response parsing, and error management."""
        clean_params = {k: v for k, v in (params or {}).items() if v is not None}
        
        logger.info("Executing %s request to %s with params %s", method, path, clean_params)
        
        try:
            response = self.client.request(method, path, params=clean_params, json=json_data)
            response.raise_for_status()
            
            logger.info("Successful %s response from %s with status code %d", method, path, response.status_code)
            
            if response.status_code == 204 or not response.content:
                return None
            
            return response.json()
            
        except httpx.HTTPStatusError as exc:
            logger.error("HTTP error occurred during %s request to %s: status_code=%d, response=%s",
                         method, path, exc.response.status_code, exc.response.text)
            raise
        except httpx.RequestError as exc:
            logger.error("Network error occurred during %s request to %s: %s", method, path, str(exc))
            raise

    # -------------------------------------------------------------------------
    # Availability Endpoints
    # -------------------------------------------------------------------------

    def create_user_availability_schedule(self, data: Dict[str, Any]) -> Any:
        """Create User Availability Schedule"""
        return self._request("POST", "/user_availability_schedules", json_data=data)

    def list_user_availability_schedules(self, user: str) -> Any:
        """List User Availability Schedules"""
        params = {"user": user}
        return self._request("GET", "/user_availability_schedules", params=params)

    def get_user_availability_schedule(self, uuid: str) -> Any:
        """Get User Availability Schedule"""
        return self._request("GET", f"/user_availability_schedules/{uuid}")

    def update_user_availability_schedule(self, uuid: str, data: Dict[str, Any]) -> Any:
        """Update User Availability Schedule"""
        return self._request("PATCH", f"/user_availability_schedules/{uuid}", json_data=data)

    def get_event_type_availability_schedules(self, event_type: str) -> Any:
        """List Event Type Availability Schedules"""
        params = {"event_type": event_type}
        return self._request("GET", "/event_type_availability_schedules", params=params)

    def update_event_type_availability_schedules(self, event_type: str, data: Dict[str, Any]) -> Any:
        """Update Event Type Availability Schedules"""
        params = {"event_type": event_type}
        return self._request("PATCH", "/event_type_availability_schedules", params=params, json_data=data)

    def list_event_type_meeting_limits(self, event_type: str) -> Any:
        """List Event Type Meeting Limits"""
        params = {"event_type": event_type}
        return self._request("GET", "/event_type_meeting_limits", params=params)

    def update_event_type_meeting_limits(self, event_type: str, data: Dict[str, Any]) -> Any:
        """Update Event Type Meeting Limits"""
        params = {"event_type": event_type}
        return self._request("PATCH", "/event_type_meeting_limits", params=params, json_data=data)

    def list_user_busy_times(self, user: str, start_time: str, end_time: str) -> Any:
        """List User Busy Times"""
        params = {
            "user": user,
            "start_time": start_time,
            "end_time": end_time
        }
        return self._request("GET", "/user_busy_times", params=params)

    def list_user_holidays(self, user: str) -> Any:
        """List User Holidays"""
        params = {"user": user}
        return self._request("GET", "/user_holidays", params=params)

    def list_user_meeting_limits(self, user: str) -> Any:
        """List User Meeting Limits"""
        params = {"user": user}
        return self._request("GET", "/user_meeting_limits", params=params)

    def update_user_meeting_limits(self, user: str, data: Dict[str, Any]) -> Any:
        """Update User Meeting Limits"""
        params = {"user": user}
        return self._request("PATCH", "/user_meeting_limits", params=params, json_data=data)

    def update_user_holiday(self, key: str, user: str, data: Dict[str, Any]) -> Any:
        """Update User Holiday"""
        params = {"user": user}
        return self._request("PATCH", f"/user_holidays/{key}", params=params, json_data=data)

    # -------------------------------------------------------------------------
    # Event Types Endpoints
    # -------------------------------------------------------------------------

    def create_event_type(self, data: Dict[str, Any]) -> Any:
        """Create Event Type"""
        return self._request("POST", "/event_types", json_data=data)

    def list_event_types(
        self,
        active: Optional[bool] = None,
        organization: Optional[str] = None,
        user: Optional[str] = None,
        user_availability_schedule: Optional[str] = None,
        sort: Optional[str] = None,
        admin_managed: Optional[bool] = None,
        page_token: Optional[str] = None,
        count: Optional[int] = None
    ) -> Any:
        """List User's Event Types with optional filtering and pagination."""
        params = {
            "active": active,
            "organization": organization,
            "user": user,
            "user_availability_schedule": user_availability_schedule,
            "sort": sort,
            "admin_managed": admin_managed,
            "page_token": page_token,
            "count": count
        }
        return self._request("GET", "/event_types", params=params)

    def create_one_off_event_type(self, data: Dict[str, Any]) -> Any:
        """Create One-Off Event Type"""
        return self._request("POST", "/one_off_event_types", json_data=data)

    def get_event_type(self, uuid: str) -> Any:
        """Get Event Type"""
        return self._request("GET", f"/event_types/{uuid}")

    def update_event_type(self, uuid: str, data: Dict[str, Any]) -> Any:
        """Update Event Type"""
        return self._request("PATCH", f"/event_types/{uuid}", json_data=data)

    def list_event_type_available_times(
        self,
        event_type: str,
        start_time: str,
        end_time: str,
        include_unavailable: Optional[bool] = None
    ) -> Any:
        """List Event Type Available Times"""
        params = {
            "event_type": event_type,
            "start_time": start_time,
            "end_time": end_time,
            "include_unavailable": include_unavailable
        }
        return self._request("GET", "/event_type_available_times", params=params)

    def list_event_type_memberships(
        self,
        event_type: str,
        count: Optional[int] = None,
        page_token: Optional[str] = None
    ) -> Any:
        """List Event Type Hosts with pagination support."""
        params = {
            "event_type": event_type,
            "count": count,
            "page_token": page_token
        }
        return self._request("GET", "/event_type_memberships", params=params)

    def list_event_type_notification_settings(self, event_type: str) -> Any:
        """List Event Type Notification Settings"""
        params = {"event_type": event_type}
        return self._request("GET", "/event_type_notification_settings", params=params)

    def update_event_type_notification_settings(self, event_type: str, data: Dict[str, Any]) -> Any:
        """Update Event Type Notification Settings"""
        params = {"event_type": event_type}
        return self._request("PATCH", "/event_type_notification_settings", params=params, json_data=data)

    # -------------------------------------------------------------------------
    # Locations Endpoints
    # -------------------------------------------------------------------------

    def list_user_locations(self, user: str) -> Any:
        """List User Meeting Locations"""
        params = {"user": user}
        return self._request("GET", "/locations", params=params)

    # -------------------------------------------------------------------------
    # Organizations Endpoints
    # -------------------------------------------------------------------------

    def revoke_organization_invitation(self, org_uuid: str, uuid: str) -> Any:
        """Revoke User's Organization Invitation"""
        return self._request("DELETE", f"/organizations/{org_uuid}/invitations/{uuid}")

    def get_organization_membership(self, uuid: str) -> Any:
        """Get Organization Membership"""
        return self._request("GET", f"/organization_memberships/{uuid}")

    def close(self) -> None:
        """Closes the underlying HTTP client session."""
        self.client.close()