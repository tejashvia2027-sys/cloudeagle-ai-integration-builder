import logging
import httpx
from typing import Any, Dict, Optional

BASE_URL = "https://api.calendly.com"

# Configure module-level logger
logger = logging.getLogger("CalendlyIntegrationClient")
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter("[%(asctime)s] %(levelname)s [%(name)s]: %(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)

logger.propagate = False

class CalendlyIntegrationClient:
    """A reusable REST API client for Calendly API version 2.0.0 using httpx."""

    def __init__(self, token: str, timeout: float = 30.0) -> None:
        """Initializes the CalendlyIntegrationClient with a Bearer Token and timeout.

        Args:
            token: The Personal Access Token or OAuth 2.0 Bearer token.
            timeout: The request timeout in seconds.
        """
        if not token:
            raise ValueError("A valid token must be provided.")
        self._token = token
        self._timeout = timeout
        self._headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        self._client = httpx.Client(
            base_url=BASE_URL, headers=self._headers, timeout=self._timeout
        )

    def __enter__(self) -> "CalendlyIntegrationClient":
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self._client.close()

    def _request(
        self,
        method: str,
        path: str,
        params: Optional[Dict[str, Any]] = None,
        json_data: Optional[Dict[str, Any]] = None,
    ) -> Any:
        """Executes an HTTP request with error handling and logging.

        Args:
            method: The HTTP method (GET, POST, PATCH, DELETE).
            path: The API endpoint path.
            params: Optional query parameters.
            json_data: Optional JSON body payload.

        Returns:
            The parsed JSON response, or None if response is 204 No Content.
        """
        # Filter out None values from params and json_data
        if params:
            params = {k: v for k, v in params.items() if v is not None}
        if json_data:
            json_data = {k: v for k, v in json_data.items() if v is not None}

        logger.info("Executing %s request to %s", method, path)
        try:
            response = self._client.request(
                method=method, url=path, params=params, json=json_data
            )
            response.raise_for_status()
            logger.info("Successfully received response for %s %s", method, path)

            if response.status_code == 204 or not response.content:
                return None
            return response.json()

        except httpx.HTTPStatusError as exc:
            logger.error(
                "HTTP status error occurred for %s %s: status_code=%s",
                method,
                path,
                exc.response.status_code,
            )
            raise
        except httpx.RequestError as exc:
            logger.error(
                "Network or request error occurred for %s %s: %s",
                method,
                path,
                str(exc),
            )
            raise

    # ==========================================
    # Activity Log
    # ==========================================
    def list_activity_log_entries(
        self,
        organization: str,
        search_term: Optional[str] = None,
        actor: Optional[Any] = None,
        sort: Optional[Any] = None,
        min_occurred_at: Optional[str] = None,
        max_occurred_at: Optional[str] = None,
        page_token: Optional[str] = None,
        count: Optional[int] = None,
        namespace: Optional[Any] = None,
        action: Optional[Any] = None,
    ) -> Dict[str, Any]:
        """List activity log entries."""
        path = "/activity_log_entries"
        params = {
            "organization": organization,
            "search_term": search_term,
            "actor": actor,
            "sort": sort,
            "min_occurred_at": min_occurred_at,
            "max_occurred_at": max_occurred_at,
            "page_token": page_token,
            "count": count,
            "namespace": namespace,
            "action": action,
        }
        return self._request("GET", path, params=params)

    # ==========================================
    # Availability
    # ==========================================
    def create_user_availability_schedule(
        self, payload: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Create User Availability Schedule."""
        path = "/user_availability_schedules"
        return self._request("POST", path, json_data=payload)

    def list_user_availability_schedules(self, user: str) -> Dict[str, Any]:
        """List User Availability Schedules."""
        path = "/user_availability_schedules"
        params = {"user": user}
        return self._request("GET", path, params=params)

    def get_user_availability_schedule(self, uuid: str) -> Dict[str, Any]:
        """Get User Availability Schedule."""
        path = f"/user_availability_schedules/{uuid}"
        return self._request("GET", path)

    def update_user_availability_schedule(
        self, uuid: str, payload: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update User Availability Schedule."""
        path = f"/user_availability_schedules/{uuid}"
        return self._request("PATCH", path, json_data=payload)

    def list_event_type_availability_schedules(self, event_type: str) -> Dict[str, Any]:
        """List Event Type Availability Schedules."""
        path = "/event_type_availability_schedules"
        params = {"event_type": event_type}
        return self._request("GET", path, params=params)

    def update_event_type_availability_schedules(
        self, event_type: str, payload: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update Event Type Availability Schedules."""
        path = "/event_type_availability_schedules"
        params = {"event_type": event_type}
        return self._request("PATCH", path, params=params, json_data=payload)

    def list_event_type_meeting_limits(self, event_type: str) -> Dict[str, Any]:
        """List Event Type Meeting Limits."""
        path = "/event_type_meeting_limits"
        params = {"event_type": event_type}
        return self._request("GET", path, params=params)

    def update_event_type_meeting_limits(
        self, event_type: str, payload: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update Event Type Meeting Limits."""
        path = "/event_type_meeting_limits"
        params = {"event_type": event_type}
        return self._request("PATCH", path, params=params, json_data=payload)

    def list_user_busy_times(
        self, user: str, start_time: str, end_time: str
    ) -> Dict[str, Any]:
        """List User Busy Times."""
        path = "/user_busy_times"
        params = {"user": user, "start_time": start_time, "end_time": end_time}
        return self._request("GET", path, params=params)

    def list_user_holidays(self, user: str) -> Dict[str, Any]:
        """List User Holidays."""
        path = "/user_holidays"
        params = {"user": user}
        return self._request("GET", path, params=params)

    def update_user_holiday(
        self, key: str, user: str, payload: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update User Holiday."""
        path = f"/user_holidays/{key}"
        params = {"user": user}
        return self._request("PATCH", path, params=params, json_data=payload)

    def list_user_meeting_limits(self, user: str) -> Dict[str, Any]:
        """List User Meeting Limits."""
        path = "/user_meeting_limits"
        params = {"user": user}
        return self._request("GET", path, params=params)

    def update_user_meeting_limits(
        self, user: str, payload: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update User Meeting Limits."""
        path = "/user_meeting_limits"
        params = {"user": user}
        return self._request("PATCH", path, params=params, json_data=payload)

    # ==========================================
    # Event Types & Available Times
    # ==========================================
    def create_event_type(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Create Event Type."""
        path = "/event_types"
        return self._request("POST", path, json_data=payload)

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
        """List User's Event Types."""
        path = "/event_types"
        params = {
            "active": active,
            "organization": organization,
            "user": user,
            "user_availability_schedule": user_availability_schedule,
            "sort": sort,
            "admin_managed": admin_managed,
            "page_token": page_token,
            "count": count,
        }
        return self._request("GET", path, params=params)

    def get_event_type(self, uuid: str) -> Dict[str, Any]:
        """Get Event Type."""
        path = f"/event_types/{uuid}"
        return self._request("GET", path)

    def update_event_type(self, uuid: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Update Event Type."""
        path = f"/event_types/{uuid}"
        return self._request("PATCH", path, json_data=payload)

    def create_one_off_event_type(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Create One-Off Event Type."""
        path = "/one_off_event_types"
        return self._request("POST", path, json_data=payload)

    def list_event_type_available_times(
        self,
        event_type: str,
        start_time: str,
        end_time: str,
        include_unavailable: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """List Event Type Available Times."""
        path = "/event_type_available_times"
        params = {
            "event_type": event_type,
            "start_time": start_time,
            "end_time": end_time,
            "include_unavailable": include_unavailable,
        }
        return self._request("GET", path, params=params)

    def list_event_type_memberships(
        self,
        event_type: str,
        count: Optional[int] = None,
        page_token: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List Event Type Hosts."""
        path = "/event_type_memberships"
        params = {"event_type": event_type, "count": count, "page_token": page_token}
        return self._request("GET", path, params=params)

    def list_event_type_notification_settings(self, event_type: str) -> Dict[str, Any]:
        """List Event Type Notification Settings."""
        path = "/event_type_notification_settings"
        params = {"event_type": event_type}
        return self._request("GET", path, params=params)

    def update_event_type_notification_settings(
        self, event_type: str, payload: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update Event Type Notification Settings."""
        path = "/event_type_notification_settings"
        params = {"event_type": event_type}
        return self._request("PATCH", path, params=params, json_data=payload)

    # ==========================================
    # Contacts, Lists, Notes & Custom Fields
    # ==========================================
    def create_contact(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Create Contact."""
        path = "/contacts"
        return self._request("POST", path, json_data=payload)

    def list_contacts(
        self,
        sort: Optional[str] = None,
        email: Optional[str] = None,
        phone_number: Optional[str] = None,
        timezone: Optional[str] = None,
        min_last_meeting_date: Optional[str] = None,
        max_last_meeting_date: Optional[str] = None,
        min_next_meeting_date: Optional[str] = None,
        max_next_meeting_date: Optional[str] = None,
        name: Optional[str] = None,
        job_title: Optional[str] = None,
        company: Optional[str] = None,
        country: Optional[str] = None,
        state: Optional[str] = None,
        city: Optional[str] = None,
        contact_list: Optional[str] = None,
        count: Optional[int] = None,
        page_token: Optional[str] = None,
        exclude: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List Contacts."""
        path = "/contacts"
        params = {
            "sort": sort,
            "email": email,
            "phone_number": phone_number,
            "timezone": timezone,
            "min_last_meeting_date": min_last_meeting_date,
            "max_last_meeting_date": max_last_meeting_date,
            "min_next_meeting_date": min_next_meeting_date,
            "max_next_meeting_date": max_next_meeting_date,
            "name": name,
            "job_title": job_title,
            "company": company,
            "country": country,
            "state": state,
            "city": city,
            "contact_list": contact_list,
            "count": count,
            "page_token": page_token,
            "exclude": exclude,
        }
        return self._request("GET", path, params=params)

    def get_contact(self, uuid: str, exclude: Optional[str] = None) -> Dict[str, Any]:
        """Get Contact."""
        path = f"/contacts/{uuid}"
        params = {"exclude": exclude}
        return self._request("GET", path, params=params)

    def update_contact(self, uuid: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Update Contact."""
        path = f"/contacts/{uuid}"
        return self._request("PATCH", path, json_data=payload)

    def delete_contact(self, uuid: str) -> None:
        """Delete Contact."""
        path = f"/contacts/{uuid}"
        return self._request("DELETE", path)

    def create_contact_custom_field_definition(
        self, payload: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Create Contact Custom Field Definition."""
        path = "/contacts/custom_field_definitions"
        return self._request("POST", path, json_data=payload)

    def list_contact_custom_field_definitions(self) -> Dict[str, Any]:
        """List Contact Custom Field Definitions."""
        path = "/contacts/custom_field_definitions"
        return self._request("GET", path)

    def get_contact_custom_field_definition(self, uuid: str) -> Dict[str, Any]:
        """Get Contact Custom Field Definition."""
        path = f"/contacts/custom_field_definitions/{uuid}"
        return self._request("GET", path)

    def create_contact_list(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Create Contact List."""
        path = "/contact_lists"
        return self._request("POST", path, json_data=payload)

    def list_contact_lists(self, type_filter: Optional[str] = None) -> Dict[str, Any]:
        """List Contact Lists."""
        path = "/contact_lists"
        params = {"type": type_filter}
        return self._request("GET", path, params=params)

    def get_contact_list(self, uuid: str) -> Dict[str, Any]:
        """Get Contact List."""
        path = f"/contact_lists/{uuid}"
        return self._request("GET", path)

    def update_contact_list(self, uuid: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Update Contact List."""
        path = f"/contact_lists/{uuid}"
        return self._request("PATCH", path, json_data=payload)

    def add_contacts_to_static_list(
        self, uuid: str, payload: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Add Contacts to Static List."""
        path = f"/contact_lists/{uuid}/memberships"
        return self._request("POST", path, json_data=payload)

    def remove_contacts_from_static_list(
        self, uuid: str, payload: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Remove Contacts from Static List."""
        path = f"/contact_lists/{uuid}/memberships/removal"
        return self._request("POST", path, json_data=payload)

    def create_note(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Create Note."""
        path = "/notes"
        return self._request("POST", path, json_data=payload)

    def list_notes(
        self,
        contact: Optional[Any] = None,
        min_remind_at: Optional[str] = None,
        max_remind_at: Optional[str] = None,
        completed: Optional[bool] = None,
        min_created_at: Optional[str] = None,
        max_created_at: Optional[str] = None,
        min_updated_at: Optional[str] = None,
        max_updated_at: Optional[str] = None,
        count: Optional[int] = None,
        page_token: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List Notes."""
        path = "/notes"
        params = {
            "contact": contact,
            "min_remind_at": min_remind_at,
            "max_remind_at": max_remind_at,
            "completed": completed,
            "min_created_at": min_created_at,
            "max_created_at": max_created_at,
            "min_updated_at": min_updated_at,
            "max_updated_at": max_updated_at,
            "count": count,
            "page_token": page_token,
        }
        return self._request("GET", path, params=params)

    def get_note(self, uuid: str) -> Dict[str, Any]:
        """Get Note."""
        path = f"/notes/{uuid}"
        return self._request("GET", path)

    # ==========================================
    # Data Compliance
    # ==========================================
    def delete_invitee_data(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Delete Invitee Data."""
        path = "/data_compliance/deletion/invitees"
        return self._request("POST", path, json_data=payload)

    def delete_scheduled_event_data(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Delete Scheduled Event Data."""
        path = "/data_compliance/deletion/events"
        return self._request("POST", path, json_data=payload)

    # ==========================================
    # Groups & Group Relationships
    # ==========================================
    def get_group(self, uuid: str) -> Dict[str, Any]:
        """Get Group."""
        path = f"/groups/{uuid}"
        return self._request("GET", path)

    def list_groups(
        self,
        organization: str,
        page_token: Optional[str] = None,
        count: Optional[int] = None,
    ) -> Dict[str, Any]:
        """List Groups."""
        path = "/groups"
        params = {
            "organization": organization,
            "page_token": page_token,
            "count": count,
        }
        return self._request("GET", path, params=params)

    def get_group_relationship(self, uuid: str) -> Dict[str, Any]:
        """Get Group Relationship."""
        path = f"/group_relationships/{uuid}"
        return self._request("GET", path)

    def list_group_relationships(
        self,
        count: Optional[int] = None,
        page_token: Optional[str] = None,
        organization: Optional[str] = None,
        owner: Optional[str] = None,
        group: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List Group Relationships."""
        path = "/group_relationships"
        params = {
            "count": count,
            "page_token": page_token,
            "organization": organization,
            "owner": owner,
            "group": group,
        }
        return self._request("GET", path, params=params)

    # ==========================================
    # Locations
    # ==========================================
    def list_user_locations(self, user: str) -> Dict[str, Any]:
        """List User Meeting Locations."""
        path = "/locations"
        params = {"user": user}
        return self._request("GET", path, params=params)

    # ==========================================
    # Notetaker & Meeting Recaps
    # ==========================================
    def delete_meeting_recap(self, uuid: str) -> None:
        """Delete Recap."""
        path = f"/meeting_recaps/{uuid}"
        return self._request("DELETE", path)

    def get_meeting_recap(self, uuid: str) -> Dict[str, Any]:
        """Get Recap."""
        path = f"/meeting_recaps/{uuid}"
        return self._request("GET", path)

    def update_meeting_recap(
        self, uuid: str, payload: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update Recap."""
        path = f"/meeting_recaps/{uuid}"
        return self._request("PATCH", path, json_data=payload)

    def get_meeting_recap_transcript(self, uuid: str) -> Dict[str, Any]:
        """Get Transcript."""
        path = f"/meeting_recaps/{uuid}/transcript"
        return self._request("GET", path)

    def list_meeting_recaps(
        self,
        event: Optional[str] = None,
        start_time: Optional[str] = None,
        end_time: Optional[str] = None,
        status: Optional[str] = None,
        attendee: Optional[str] = None,
        count: Optional[int] = None,
        page_token: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List Recaps."""
        path = "/meeting_recaps"
        params = {
            "event": event,
            "start_time": start_time,
            "end_time": end_time,
            "status": status,
            "attendee": attendee,
            "count": count,
            "page_token": page_token,
        }
        return self._request("GET", path, params=params)

    # ==========================================
    # Organizations, Memberships & Teams
    # ==========================================
    def get_organization(self, uuid: str) -> Dict[str, Any]:
        """Get Organization."""
        path = f"/organizations/{uuid}"
        return self._request("GET", path)

    def get_organization_invitation(self, org_uuid: str, uuid: str) -> Dict[str, Any]:
        """Get Organization Invitation."""
        path = f"/organizations/{org_uuid}/invitations/{uuid}"
        return self._request("GET", path)

    def revoke_organization_invitation(self, org_uuid: str, uuid: str) -> None:
        """Revoke User's Organization Invitation."""
        path = f"/organizations/{org_uuid}/invitations/{uuid}"
        return self._request("DELETE", path)

    def get_organization_membership(self, uuid: str) -> Dict[str, Any]:
        """Get Organization Membership."""
        path = f"/organization_memberships/{uuid}"
        return self._request("GET", path)

    def delete_organization_membership(self, uuid: str) -> None:
        """Remove User from Organization."""
        path = f"/organization_memberships/{uuid}"
        return self._request("DELETE", path)

    def get_team(self, team_uuid: str) -> Dict[str, Any]:
        """Get Team."""
        path = f"/teams/{team_uuid}"
        return self._request("GET", path)

    def create_organization_invitation(
        self, uuid: str, payload: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Invite User to Organization."""
        path = f"/organizations/{uuid}/invitations"
        return self._request("POST", path, json_data=payload)

    def list_organization_invitations(
        self,
        uuid: str,
        count: Optional[int] = None,
        page_token: Optional[str] = None,
        sort: Optional[str] = None,
        email: Optional[str] = None,
        status: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List Organization Invitations."""
        path = f"/organizations/{uuid}/invitations"
        params = {
            "count": count,
            "page_token": page_token,
            "sort": sort,
            "email": email,
            "status": status,
        }
        return self._request("GET", path, params=params)

    def list_organization_memberships(
        self,
        page_token: Optional[str] = None,
        count: Optional[int] = None,
        email: Optional[str] = None,
        organization: Optional[str] = None,
        user: Optional[str] = None,
        role: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List Organization Memberships."""
        path = "/organization_memberships"
        params = {
            "page_token": page_token,
            "count": count,
            "email": email,
            "organization": organization,
            "user": user,
            "role": role,
        }
        return self._request("GET", path, params=params)

    def list_teams(
        self,
        user: Optional[str] = None,
        page_token: Optional[str] = None,
        count: Optional[int] = None,
    ) -> Dict[str, Any]:
        """List Teams."""
        path = "/teams"
        params = {"user": user, "page_token": page_token, "count": count}
        return self._request("GET", path, params=params)

    # ==========================================
    # Outgoing Communications
    # ==========================================
    def list_outgoing_communications(
        self,
        organization: str,
        count: Optional[int] = None,
        min_created_at: Optional[str] = None,
        max_created_at: Optional[str] = None,
        page_token: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List outgoing communications."""
        path = "/outgoing_communications"
        params = {
            "organization": organization,
            "count": count,
            "min_created_at": min_created_at,
            "max_created_at": max_created_at,
            "page_token": page_token,
        }
        return self._request("GET", path, params=params)

    # ==========================================
    # Routing Forms & Submissions
    # ==========================================
    def get_routing_form(self, uuid: str) -> Dict[str, Any]:
        """Get Routing Form."""
        path = f"/routing_forms/{uuid}"
        return self._request("GET", path)

    def get_routing_form_submission(self, uuid: str) -> Dict[str, Any]:
        """Get Routing Form Submission."""
        path = f"/routing_form_submissions/{uuid}"
        return self._request("GET", path)

    def list_routing_form_submissions(
        self,
        form: str,
        count: Optional[int] = None,
        page_token: Optional[str] = None,
        sort: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List Routing Form Submissions."""
        path = "/routing_form_submissions"
        params = {"form": form, "count": count, "page_token": page_token, "sort": sort}
        return self._request("GET", path, params=params)

    def list_routing_forms(
        self,
        organization: str,
        count: Optional[int] = None,
        page_token: Optional[str] = None,
        sort: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List Routing Forms."""
        path = "/routing_forms"
        params = {
            "organization": organization,
            "count": count,
            "page_token": page_token,
            "sort": sort,
        }
        return self._request("GET", path, params=params)

    # ==========================================
    # Scheduled Events, Invitees & No-Shows
    # ==========================================
    def cancel_scheduled_event(
        self, uuid: str, payload: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Cancel Event."""
        path = f"/scheduled_events/{uuid}/cancellation"
        return self._request("POST", path, json_data=payload)

    def create_event_invitee(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Create Event Invitee (Scheduling API)."""
        path = "/invitees"
        return self._request("POST", path, json_data=payload)

    def create_invitee_no_show(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Create Invitee No Show."""
        path = "/invitee_no_shows"
        return self._request("POST", path, json_data=payload)

    def delete_invitee_no_show(self, uuid: str) -> None:
        """Delete Invitee No Show."""
        path = f"/invitee_no_shows/{uuid}"
        return self._request("DELETE", path)

    def get_invitee_no_show(self, uuid: str) -> Dict[str, Any]:
        """Get Invitee No Show."""
        path = f"/invitee_no_shows/{uuid}"
        return self._request("GET", path)

    def get_scheduled_event(self, uuid: str) -> Dict[str, Any]:
        """Get Event."""
        path = f"/scheduled_events/{uuid}"
        return self._request("GET", path)

    def get_event_invitee(self, event_uuid: str, invitee_uuid: str) -> Dict[str, Any]:
        """Get Event Invitee."""
        path = f"/scheduled_events/{event_uuid}/invitees/{invitee_uuid}"
        return self._request("GET", path)

    def list_event_invitees(
        self,
        uuid: str,
        status: Optional[str] = None,
        sort: Optional[str] = None,
        email: Optional[str] = None,
        page_token: Optional[str] = None,
        count: Optional[int] = None,
    ) -> Dict[str, Any]:
        """List Event Invitees."""
        path = f"/scheduled_events/{uuid}/invitees"
        params = {
            "status": status,
            "sort": sort,
            "email": email,
            "page_token": page_token,
            "count": count,
        }
        return self._request("GET", path, params=params)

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
        """List Events."""
        path = "/scheduled_events"
        params = {
            "user": user,
            "organization": organization,
            "invitee_email": invitee_email,
            "status": status,
            "sort": sort,
            "min_start_time": min_start_time,
            "max_start_time": max_start_time,
            "page_token": page_token,
            "count": count,
            "group": group,
        }
        return self._request("GET", path, params=params)

    # ==========================================
    # Scheduling Links & Shares
    # ==========================================
    def create_scheduling_link(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Create Single-Use Scheduling Link."""
        path = "/scheduling_links"
        return self._request("POST", path, json_data=payload)

    def create_share(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Create Share."""
        path = "/shares"
        return self._request("POST", path, json_data=payload)

    def list_shares(
        self,
        user: str,
        min_created_at: Optional[str] = None,
        max_created_at: Optional[str] = None,
        event_type: Optional[str] = None,
        sort: Optional[str] = None,
        count: Optional[int] = None,
        page_token: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List Shares."""
        path = "/shares"
        params = {
            "user": user,
            "min_created_at": min_created_at,
            "max_created_at": max_created_at,
            "event_type": event_type,
            "sort": sort,
            "count": count,
            "page_token": page_token,
        }
        return self._request("GET", path, params=params)

    def delete_share(self, uuid: str) -> None:
        """Delete Share."""
        path = f"/shares/{uuid}"
        return self._request("DELETE", path)

    def update_share(self, uuid: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Update Share."""
        path = f"/shares/{uuid}"
        return self._request("PATCH", path, json_data=payload)

    # ==========================================
    # Users
    # ==========================================
    def get_current_user(self) -> Dict[str, Any]:
        """Get current user."""
        path = "/users/me"
        return self._request("GET", path)

    def get_user(self, uuid: str) -> Dict[str, Any]:
        """Get user."""
        path = f"/users/{uuid}"
        return self._request("GET", path)

    # ==========================================
    # Webhooks
    # ==========================================
    def create_webhook_subscription(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Create Webhook Subscription."""
        path = "/webhook_subscriptions"
        return self._request("POST", path, json_data=payload)

    def list_webhook_subscriptions(
        self,
        organization: str,
        scope: str,
        user: Optional[str] = None,
        group: Optional[str] = None,
        page_token: Optional[str] = None,
        count: Optional[int] = None,
        sort: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List Webhook Subscriptions."""
        path = "/webhook_subscriptions"
        params = {
            "organization": organization,
            "scope": scope,
            "user": user,
            "group": group,
            "page_token": page_token,
            "count": count,
            "sort": sort,
        }
        return self._request("GET", path, params=params)

    def delete_webhook_subscription(self, webhook_uuid: str) -> None:
        """Delete Webhook Subscription."""
        path = f"/webhook_subscriptions/{webhook_uuid}"
        return self._request("DELETE", path)

    def get_webhook_subscription(self, webhook_uuid: str) -> Dict[str, Any]:
        """Get Webhook Subscription."""
        path = f"/webhook_subscriptions/{webhook_uuid}"
        return self._request("GET", path)

    def get_sample_webhook_data(
        self,
        event: str,
        organization: str,
        scope: str,
        user: Optional[str] = None,
        group: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Get sample webhook data."""
        path = "/sample_webhook_data"
        params = {
            "event": event,
            "organization": organization,
            "scope": scope,
            "user": user,
            "group": group,
        }
        return self._request("GET", path, params=params)
