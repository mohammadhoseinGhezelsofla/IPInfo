# IP info - An NVDA addon to fetch and display your public IP information.

import addonHandler
import api
import config
import globalPluginHandler
import gui
import queueHandler
import tones
import ui
import wx
import threading
import json
from .Constants import *
from .Settings import IpInfoSettingsPanel
from .FetchIP import FetchIpThread

# Initialize translations
addonHandler.initTranslation()

# Addon Name (for confspec key and settings panel title)
ADDON_NAME = "IPInfo" # Using IPInfo as it's a single word, good for keys

# --- Configuration Specification ---
confspec = {
    'selectedFields': f'string(default="query,country,city,isp")',
    'useBrowsableMessage': 'boolean(default=False)'
}
config.conf.spec[ADDON_NAME] = confspec


class GlobalPlugin(globalPluginHandler.GlobalPlugin):
    def __init__(self, *args, **kwargs):
        super(GlobalPlugin, self).__init__(*args, **kwargs)
        gui.settingsDialogs.NVDASettingsDialog.categoryClasses.append(IpInfoSettingsPanel)
        self._fetch_ip_thread = None
        self._beep_timer = None # For wx.CallLater

    def terminate(self, *args, **kwargs):
        super(GlobalPlugin, self).terminate(*args, **kwargs)
        if IpInfoSettingsPanel in gui.settingsDialogs.NVDASettingsDialog.categoryClasses:
            gui.settingsDialogs.NVDASettingsDialog.categoryClasses.remove(IpInfoSettingsPanel)

        if self._fetch_ip_thread and self._fetch_ip_thread.is_alive():
            self._fetch_ip_thread.stop()
        
        if self._beep_timer and self._beep_timer.IsRunning():
            self._beep_timer.Stop()
        self._beep_timer = None


    def _start_beeping(self):
        """Starts or restarts the beeping timer."""
        if self._beep_timer and self._beep_timer.IsRunning():
            self._beep_timer.Stop() # Stop if already running
        
        # Create a new CallLater instance
        self._beep_timer = wx.CallLater(BEEP_INTERVAL_MS, self._perform_beep)

    def _perform_beep(self):
        """Performs a beep and reschedules if the thread is still active."""
        if self._fetch_ip_thread and self._fetch_ip_thread.is_alive() and \
           not self._fetch_ip_thread.is_stopping():
            tones.beep(*BEEP_SOUND)
            if self._beep_timer: # Check if timer still exists (wasn't stopped)
                self._beep_timer.Restart(BEEP_INTERVAL_MS) # Reschedule
        else:
            # Thread is done or stopping, ensure timer is stopped
            if self._beep_timer and self._beep_timer.IsRunning():
                self._beep_timer.Stop()
            self._beep_timer = None # Clear the timer reference

    def _on_fetch_complete(self, success, message_or_data, is_cancelled):
        """
        Callback executed when the FetchIpThread finishes.
        This method is queued by the thread to run in the main NVDA thread.
        """
        # Stop beeping regardless of outcome
        if self._beep_timer and self._beep_timer.IsRunning():
            self._beep_timer.Stop()
        self._beep_timer = None
        
        # Clear the thread reference as it's no longer active or needed
        self._fetch_ip_thread = None

        if is_cancelled:
            return

        if success:
            if message_or_data: # Ensure there's something to show
                if config.conf[ADDON_NAME]['useBrowsableMessage']:
                    # Translators: Title for the browsable message window showing IP information.
                    ui.browseableMessage(message_or_data, _("IP Information"))
                else:
                    ui.message(message_or_data)
            else:
                # Should not happen if logic in thread is correct, but as a fallback
                ui.message(_("No information to display."))
        else:
            # message_or_data contains the error message from the thread
            ui.message(message_or_data if message_or_data else _("An unknown error occurred."))


    def script_getIpInfo(self, gesture):
        # Translators: Script documentation for fetching and announcing IP information.
        _("Fetches and announces public IP information. Press again to cancel.")
        if self._fetch_ip_thread and self._fetch_ip_thread.is_alive():
            # If thread is running, signal it to stop.
            self._fetch_ip_thread.stop()
            # The beeping will stop either when _perform_beep sees is_stopping,
            # or when _on_fetch_complete is called.
            # Translators: Message when the IP fetching operation is canceled.
            ui.message(_("Operation canceled."))
            self._fetch_ip_thread = None
            return

        # Translators: Message announced when starting to fetch IP information.
        ui.message(_("Fetching IP information..."))
        
        self._fetch_ip_thread = FetchIpThread(on_complete_callback=self._on_fetch_complete)
        self._fetch_ip_thread.start()
        self._start_beeping() # Start the beeping process

    # Assign gesture
    __gestures = {
        "kb:NVDA+Shift+I": "getIpInfo",
    }