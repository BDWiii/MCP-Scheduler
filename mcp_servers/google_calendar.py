import requests

from datetime import datetime, timedelta
from mcp.server.fastmcp import FastMCP

import sys
import os

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from auth.google_auth import get_credentials

mcp = FastMCP("google_calendar")
BASE_URL = "https://www.googleapis.com/calendar/v3"
today = datetime.now().strftime("%Y-%m-%d")


@mcp.tool(name="create_event", description="create a new event in the calendar")
def create_event(calendar_id, event_body, send_updates=None):
    """
    Create a new Google Calendar event using OAuth2 authentication.
    - calendar_id: string, e.g. 'primary' or calendar email ID.
    - event_body: dict with start, end, summary, etc.
    - send_updates: optional ('all', 'externalOnly', 'none').
    Returns: JSON response of created event.
    """
    creds = get_credentials()
    access_token = creds.token

    url = f"{BASE_URL}/calendars/{calendar_id}/events"
    params = {}
    if send_updates:
        params["sendUpdates"] = send_updates

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }

    resp = requests.post(url, headers=headers, params=params, json=event_body)
    resp.raise_for_status()
    return resp.json()


@mcp.tool(
    name="delete_event",
    description="delete an event from the calendar, it requires event_id which you can get from list_events tool",
)
def delete_event(calendar_id, event_id, send_updates=None):
    """
    Delete an event by its ID.
    - event_id: ID of the event to delete.
    - send_updates: optional string to notify guests ('all', 'externalOnly', 'none').
    Returns: True if deletion succeeded (204 No Content).
    """
    creds = get_credentials()
    access_token = creds.token

    url = f"{BASE_URL}/calendars/{calendar_id}/events/{event_id}"
    params = {}
    if send_updates:
        params["sendUpdates"] = send_updates
    headers = {"Authorization": f"Bearer {access_token}"}

    resp = requests.delete(url, headers=headers, params=params)
    if resp.status_code == 204:
        return True
    resp.raise_for_status()
    return False


# @mcp.tool("get_event")
# def get_event(calendar_id, event_id):
#     """
#     Retrieve a specific event.
#     Returns: JSON response of event.
#     """
#     creds = get_credentials()
#     access_token = creds.token

#     url = f"{BASE_URL}/calendars/{calendar_id}/events/{event_id}"
#     headers = {"Authorization": f"Bearer {access_token}"}

#     resp = requests.get(url, headers=headers)
#     resp.raise_for_status()
#     return resp.json()


@mcp.tool(
    name="list_events",
    description="provides a list of events in the calendar and their event_id, which is required to make changes using other tools. so if you know that there are events to modify use this first.",
)
def list_events(
    calendar_id,
    time_min=None,
    time_max=None,
    # single_events=False,
    # order_by=None,
    # max_results=None,
):
    """
    List events from a calendar.
    Optional filters: timeMin, timeMax (ISO datetime strings).
    Returns: JSON with list of events.
    """
    creds = get_credentials()
    access_token = creds.token

    url = f"{BASE_URL}/calendars/{calendar_id}/events"
    headers = {"Authorization": f"Bearer {access_token}"}

    params = {}
    if time_min:
        params["timeMin"] = time_min
    if time_max:
        params["timeMax"] = time_max
    # if single_events:
    #     params["singleEvents"] = "true"
    # if order_by:
    #     params["orderBy"] = order_by
    # if max_results:
    #     params["maxResults"] = max_results

    resp = requests.get(url, headers=headers, params=params)
    resp.raise_for_status()
    return resp.json()


@mcp.tool("update_event")
def update_event(calendar_id, event_id, event_body, send_updates=None):
    """
    Replace the entire event resource (HTTP PUT).
    Returns: JSON of updated event.
    """
    creds = get_credentials()
    access_token = creds.token

    url = f"{BASE_URL}/calendars/{calendar_id}/events/{event_id}"
    params = {}
    if send_updates:
        params["sendUpdates"] = send_updates
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }

    resp = requests.put(url, headers=headers, params=params, json=event_body)
    resp.raise_for_status()
    return resp.json()


# @mcp.tool("patch_event")
# def patch_event(calendar_id, event_id, patch_body, send_updates=None):
#     """
#     Partially update an event (HTTP PATCH).
#     Only include fields you want to change.
#     Returns: JSON of updated event.
#     """
#     creds = get_credentials()
#     access_token = creds.token

#     url = f"{BASE_URL}/calendars/{calendar_id}/events/{event_id}"
#     params = {}
#     if send_updates:
#         params["sendUpdates"] = send_updates
#     headers = {
#         "Authorization": f"Bearer {access_token}",
#         "Content-Type": "application/json",
#     }

#     resp = requests.patch(url, headers=headers, params=params, json=patch_body)
#     resp.raise_for_status()
#     return resp.json()


# RUN THE SERVER
if __name__ == "__main__":
    mcp.run()


# Testing without MCP
# if __name__ == "__main__":
#     start_time = (datetime.utcnow() + timedelta(hours=1)).isoformat() + "Z"
#     end_time = (datetime.utcnow() + timedelta(hours=2)).isoformat() + "Z"

#     event_body = {
#         "summary": "Test Meeting",
#         "start": {"dateTime": start_time, "timeZone": "UTC"},
#         "end": {"dateTime": end_time, "timeZone": "UTC"},
#     }

#     created_event = create_event("primary", event_body)
#     print("Created Event:", created_event["htmlLink"])
