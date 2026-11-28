import queueHandler
import threading
import requests
import json
import urllib.request
import ui
from .Constants import *
import config

class FetchIpThread(threading.Thread):
    """
    Thread to fetch IP information without blocking NVDA's main thread.
    """
    def __init__(self, on_complete_callback):
        super(FetchIpThread, self).__init__()
        self.daemon = True  # Allows NVDA to exit even if this thread is running
        self._stop_event = threading.Event()
        self.on_complete_callback = on_complete_callback

    def stop(self):
        """Signals the thread to stop."""
        self._stop_event.set()

    def is_stopping(self):
        """Checks if the thread has been signalled to stop."""
        return self._stop_event.is_set()

    def run(self):
        """The main logic of the thread."""
        success = False
        result_data = None
        is_cancelled = False
        proxies = None

        try:
            # Get system proxies
            try:
                proxies = urllib.request.getproxies()
            except Exception as e:
                proxies = {} # Ensure proxies is a dict

            if self.is_stopping():
                is_cancelled = True
                return # Callback will be called in finally

            session = requests.Session()
            session.proxies = proxies

            # Make the request
            response = session.get(IP_API_URL, timeout=REQUEST_TIMEOUT)

            if self.is_stopping(): # Check after the request returns
                is_cancelled = True
                return

            response.raise_for_status()  # Raise HTTPError for bad responses (4XX or 5XX)
            data = response.json()

            if self.is_stopping(): # Check after parsing JSON
                is_cancelled = True
                return

            if data.get("status") == "success":
                selected_field_keys = config.conf[ADDON_NAME]['selectedFields']
                output_lines = []
                # Ensure "query" (IP Address) is always first if selected
                if "query" in selected_field_keys and "query" in data:
                    ip_label = _("IP Address") # Get translated label for query
                    for key_def, label_def in FIELD_DEFINITIONS:
                        if key_def == "query":
                            ip_label = label_def
                            break
                    output_lines.append(f"{ip_label}: {data['query']}.")

                for key, label in FIELD_DEFINITIONS:
                    if key == "query": # Already handled
                        continue
                    if key in selected_field_keys and key in data:
                        output_lines.append(f"{label.capitalize()}: {data[key]}.")
                
                if not output_lines and "query" in selected_field_keys and "query" not in data:
                    # This case should ideally not happen if API is consistent
                    # but handles if only query was selected and it was missing.
                     result_data = _("No information selected or available.")
                elif not output_lines:
                    result_data = _("No information selected or available.")

                else:
                    result_data = "\n".join(output_lines)
                success = True
            else:
                # API reported an issue (e.g., "status": "fail")
                api_message = data.get("message", _("Unknown API issue"))
                result_data = _("Failed to retrieve IP information: {}").format(api_message)
                success = False

        except requests.exceptions.Timeout:
            if self.is_stopping():
                is_cancelled = True
            else:
                result_data = _("Error: The request timed out.")
            success = False
        except requests.exceptions.RequestException as e:
            if self.is_stopping():
                is_cancelled = True
            else:
                result_data = _("Network error")
            success = False
        except json.JSONDecodeError:
            if self.is_stopping():
                is_cancelled = True
            else:
                result_data = _("Error: Could not parse server response.")
            success = False
        except Exception as e:
            # Catch any other unexpected errors
            if self.is_stopping():
                is_cancelled = True
            else:
                result_data = _("An unexpected error occurred.")
            success = False
        finally:
            # do not execute if the operation cancelled by user
            if is_cancelled: return
            # This callback will be executed in the main NVDA thread via queueFunction
            # if it needs to interact with UI, which _on_fetch_complete does.
            # So, we queue the call to the GlobalPlugin's method.
            queueHandler.queueFunction(
                queueHandler.eventQueue,
                self.on_complete_callback,
                success, result_data, is_cancelled
            )


