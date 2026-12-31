import httpx
import logging
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


class CalendlyIntegrationClient:
    """Client for the Calendly API version 2.0.0."""

    def __init__(
        self,
        bearer_token: str,
        base_url: str = "https://api.calendly.com",
        timeout: float = 30.0,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.headers = {
            "Authorization": f"Bearer {bearer_token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    def _request(
        self,
        method: str,
        path: str,
        params: Optional[Dict[str, Any]] = None,
        json_data: Optional[Dict[str, Any]] = None,
    ) -> Any:
        """Send an API request and handle the response."""

        url = f"{self.base_url}{path}"

        logger.info("Sending API request: %s %s", method, path)

        try:
            with httpx.Client(
                timeout=self.timeout,
                headers=self.headers
            ) as client:

                response = client.request(
                    method,
                    url,
                    params=params,
                    json=json_data
                )

                response.raise_for_status()

        except httpx.HTTPStatusError as exc:
            logger.error(
                "API request failed with HTTP status %s",
                exc.response.status_code
            )
            raise RuntimeError(
                f"Calendly API error {exc.response.status_code}: "
                f"{exc.response.text}"
            ) from exc

        except httpx.RequestError as exc:
            logger.exception("Calendly API network request failed.")
            raise RuntimeError(
                "Calendly API network request failed."
            ) from exc

        logger.info(
            "API request completed successfully with status %s",
            response.status_code
        )

        if response.status_code == 204:
            return None

        if response.content:
            return response.json()

        return None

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

    def list_event_type_availability_schedules(self, event_type: str) -> Any:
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
            "end_time": end_time,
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
        count: Optional[int] = None,
    ) -> Any:
        """List User's Event Types"""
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
        include_unavailable: Optional[bool] = None,
    ) -> Any:
        """List Event Type Available Times"""
        params: Dict[str, Any] = {
            "event_type": event_type,
            "start_time": start_time,
            "end_time": end_time,
        }
        if include_unavailable is not None:
            params["include_unavailable"] = include_unavailable
        return self._request("GET", "/event_type_available_times", params=params)

    def list_event_type_memberships(
        self,
        event_type: str,
        count: Optional[int] = None,
        page_token: Optional[str] = None,
    ) -> Any:
        """List Event Type Hosts"""
        params: Dict[str, Any] = {"event_type": event_type}
        if count is not None:
            params["count"] = count
        if page_token is not None:
            params["page_token"] = page_token
        return self._request("GET", "/event_type_memberships", params=params)

    def list_event_type_notification_settings(self, event_type: str) -> Any:
        """List Event Type Notification Settings"""
        params = {"event_type": event_type}
        return self._request("GET", "/event_type_notification_settings", params=params)

    def update_event_type_notification_settings(self, event_type: str, data: Dict[str, Any]) -> Any:
        """Update Event Type Notification Settings"""
        params = {"event_type": event_type}
        return self._request("PATCH", "/event_type_notification_settings", params=params, json_data=data)

    def list_user_meeting_locations(self, user: str) -> Any:
        """List User Meeting Locations"""
        params = {"user": user}
        return self._request("GET", "/locations", params=params)

    def revoke_organization_invitation(self, org_uuid: str, uuid: str) -> Any:
        """Revoke User's Organization Invitation"""
        return self._request("DELETE", f"/organizations/{org_uuid}/invitations/{uuid}")

    def get_organization_membership(self, uuid: str) -> Any:
        """Get Organization Membership"""
        return self._request("GET", f"/organization_memberships/{uuid}")