import addonHandler
from gui import nvdaControls, guiHelper
from gui.settingsDialogs import SettingsPanel
from .Constants import FIELD_DEFINITIONS, ADDON_NAME
import config
import wx

addonHandler.initTranslation()


class IpInfoSettingsPanel(SettingsPanel):
    # Translators: The title of the settings panel for IP info addon.
    title = _("IP info Settings")

    def makeSettings(self, settingsSizer):
        sHelper = guiHelper.BoxSizerHelper(self, sizer=settingsSizer)

        # --- Checkbox list for fields to display ---
        # Translators: Label for the list of information fields to display.
        fields_label = _("&Information to display:")
        
        # Prepare choices for CustomCheckListBox (only labels)
        self.field_keys_in_order = [key for key, label in FIELD_DEFINITIONS]
        choices = [label for key, label in FIELD_DEFINITIONS]

        self.fieldsListCheckboxes = sHelper.addLabeledControl(
            fields_label,
            nvdaControls.CustomCheckListBox,
            choices=choices
        )

        # Set checked items based on saved configuration
        saved_field_keys = config.conf[ADDON_NAME]['selectedFields'].split(',')
        checked_indices = []
        for i, key in enumerate(self.field_keys_in_order):
            if key in saved_field_keys:
                checked_indices.append(i)
        self.fieldsListCheckboxes.SetCheckedItems(checked_indices)

        # --- Checkbox for browsable message ---
        # Translators: Label for the checkbox to use a browsable message window.
        self.useBrowsableMessageCheckbox = sHelper.addItem(
            wx.CheckBox(self, label=_("&Display information in a browsable message window"))
        )
        self.useBrowsableMessageCheckbox.SetValue(config.conf[ADDON_NAME]['useBrowsableMessage'])

    def onSave(self):
        # Save selected fields
        checked_indices = self.fieldsListCheckboxes.GetCheckedItems()
        new_selected_keys = []
        for i in checked_indices:
            if 0 <= i < len(self.field_keys_in_order):
                new_selected_keys.append(self.field_keys_in_order[i])
        config.conf[ADDON_NAME]['selectedFields'] = ','.join(new_selected_keys)

        # Save browsable message preference
        config.conf[ADDON_NAME]['useBrowsableMessage'] = self.useBrowsableMessageCheckbox.GetValue()


