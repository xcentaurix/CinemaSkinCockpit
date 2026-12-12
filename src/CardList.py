# Copyright (C) 2018-2026 by xcentaurix
# License: GNU General Public License v3.0
#
# The channel list as a row of cards: the template "cards" of the skin (servicelisttemplates.yml), a list that scrolls
# sideways. enigma2 draws it by itself, the plugin does three things for it:
#
# - Zapping. A sideways listbox takes moveUp / moveDown for "previous / next page". ServiceList.moveUp() / moveDown() are
#   what CH+ / CH- and the change of the bouquet use, so in a sideways list they move by one entry (patchList).
# - The screen. The cards need the screen "ChannelSelectionCards" of the skin; the channel lists get it while the list is
#   a sideways one (patchScreen).
# - The setting. enigma2's "Channel list design" follows "Channel selection" of the setup of the skin (syncChannelList).

from enigma import eListbox

import skin
from Components.config import config, configfile, ConfigText

from .Debug import logger
from .PyServiceList import settings, isSkinActive, CARDS, CLASSIC

SCREEN = "ChannelSelectionCards"
# the classes of Screens.ChannelSelection that show a channel list
SCREEN_CLASSES = ("ChannelSelection", "ChannelSelectionRadio", "PiPZapSelection", "SimpleChannelSelection")
TEMPLATES = {CARDS: "cards", CLASSIC: "single"}  # "Channel selection" -> the template of the skin

settings.channel_list_applied = ConfigText(default="", fixed_size=False)  # the "Channel selection" that enigma2 has been set to


def syncChannelList():
    """enigma2's "Channel list design" (config.usage.servicelist_template) is set to the template of "Channel selection": when
    the skin is active for the first time and when the setting has changed. In between the user can choose any design in the
    settings of enigma2, that choice is left alone."""
    design = getattr(config.usage, "servicelist_template", None)  # only an enigma2 with list templates has it
    if design is None or not isSkinActive():
        return
    wanted = settings.channel_selection.value
    if settings.channel_list_applied.value == wanted:
        return
    name = TEMPLATES[wanted]
    if name not in list(design.choices):  # the choices are the templates of the skin that is loaded
        return
    design.value = name
    design.save()
    settings.channel_list_applied.value = wanted
    settings.channel_list_applied.save()
    configfile.save()
    logger.info("channel list design: %s", name)


def isSideways():
    """The channel lists scroll sideways: the design that is selected is a horizontal template of this skin."""
    design = getattr(config.usage, "servicelist_template", None)
    if design is None or not isSkinActive():
        return False
    return skin.serviceListTemplates["templates"].get(design.value, {}).get("layout") == "horizontal"


def singleStep(original, step):
    def move(self):
        name = getattr(self, "templateName", None)  # only the list with templates has one
        if self.instance is not None and name and self.l.getTemplateOrientation(name) == eListbox.orHorizontal:
            self.instance.moveSelection(getattr(self.instance, step))
        else:
            original(self)
    return move


def patchList(listClass):
    listClass.moveUp = singleStep(listClass.moveUp, "prevItem")
    listClass.moveDown = singleStep(listClass.moveDown, "nextItem")


def patchScreen(screenClass):
    originalInit = screenClass.__init__

    def init(self, *args, **kwargs):
        originalInit(self, *args, **kwargs)
        if isSideways():
            names = [self.skinName] if isinstance(self.skinName, str) else list(self.skinName)
            self.skinName = [SCREEN] + [name for name in names if name != SCREEN]

    screenClass.__init__ = init


def install():
    import Components.ServiceList as lists  # pylint: disable=import-outside-toplevel
    import Screens.ChannelSelection as selection  # pylint: disable=import-outside-toplevel
    listClass = lists.ServiceList
    # an enigma2 without createServiceList() has no list templates
    if not hasattr(lists, "createServiceList") or getattr(listClass, "isCardListInstalled", False):
        return
    patchList(listClass)  # the list with templates derives from it
    for name in SCREEN_CLASSES:
        screenClass = getattr(selection, name, None)
        if screenClass is not None:
            patchScreen(screenClass)
    listClass.isCardListInstalled = True
