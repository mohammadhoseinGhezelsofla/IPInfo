# Build customizations
# Change this file instead of sconstruct or manifest files, whenever possible.

from site_scons.site_tools.NVDATool.typings import AddonInfo, BrailleTables, SymbolDictionaries, SpeechDictionaries
from site_scons.site_tools.NVDATool.utils import _

addon_info = AddonInfo(
	addon_name="IPInfo",
	# Translators: Summary/title for this add-on
	addon_summary=_("IP Info"),
	# Translators: Long description to be shown for this add-on on add-on information from add-on store
	addon_description=_(
		"""This add-on allows you to get information about your public IP address (such as country, city, ISP, and more) by pressing NVDA+Alt+I."""
	),
	addon_version="1.0.1",
	# Translators: what's new content for the add-on version to be shown in the add-on store
	addon_changelog=_(
		"""Version 1.0.1:
- Changed the default shortcut from NVDA+Shift+I to NVDA+Alt+I to avoid conflicting with NVDA's built-in Magnifier gesture."""
	),
	addon_author="Mohammadhosein Ghezelsofla <mohammadhosein.ghezelsofla@gmail.com>",
	addon_url="https://github.com/mohammadhoseinGhezelsofla/IPInfo",
	addon_sourceURL="https://github.com/mohammadhoseinGhezelsofla/IPInfo",
	addon_docFileName="readme.html",
	addon_minimumNVDAVersion="2019.3.0",
	addon_lastTestedNVDAVersion="2026.3.1",
	addon_updateChannel=None,
	addon_license="GPL v2",
	addon_licenseURL="https://www.gnu.org/licenses/gpl-2.0.html",
)

pythonSources: list[str] = ["addon/globalPlugins/IPInfo/*.py"]

i18nSources: list[str] = pythonSources + ["buildVars.py"]

excludedFiles: list[str] = [
	"**/__pycache__/**",
	"**/*.pyc",
	"**/*.pyo",
]

baseLanguage: str = "en"

markdownExtensions: list[str] = []

brailleTables: BrailleTables = {}
symbolDictionaries: SymbolDictionaries = {}
speechDictionaries: SpeechDictionaries = {}
