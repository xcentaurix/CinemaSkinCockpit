# Cinema redesign: implementation plan

Status: phases 1 to 6 (with the TV guide, without the recordings list) are written and
compile on branch `cinema`; nothing has run on a receiver yet. Written 2026-12-11.
Mockups: <https://claude.ai/artifact/SjgTveXkWQiAbuZwcis4XY#page-v2>

## 1. Goal

Give CinemaSkinCockpit a new look on four screens: live TV fills the screen, very large type,
rows of cards that scroll sideways, one blue focus colour, no title bars or colour-button bars.

| Mockup | enigma2 screen | Python needed |
|---|---|---|
| Info bar | `InfoBar` | none |
| Channels | `ChannelSelection` and relatives | one small patch (see 2.1) |
| Main menu | `MenuHorizontal_mainmenu` | none |
| Settings | the shared part `screenpart_ConfigScreen` (61 screens) | none |

Every other screen takes the cinema look from the shared layers (see "All other screens" at the end).

## 2. Findings that shape the plan

These come from reading the engine and skin sources. None has been tried on a receiver.

### 2.1 A sideways channel list breaks zapping without a patch

`ServiceList.moveUp()` / `moveDown()` (`Components/ServiceList.py:320`) call the listbox's
`moveUp` / `moveDown`. In a horizontal list the engine turns those into **previous / next page**
(`lib/gui/elistbox.cpp:694`). Live TV zapping (`InfoBarGenerics.py`, `zapUp`, `zapDown`,
`switchChannelUp`, `switchChannelDown`) goes through these methods, so CH+/CH- would skip several
channels per press.

`PyServiceList.py:541` already works around this for the current Python carousel. The new design
needs the same few lines for the engine's templated list (phase 3).

### 2.2 The channel list design applies to every channel list

`config.usage.servicelist_template` is global, and `ChannelSelectionBase` creates the list for
`ChannelSelection`, `ChannelSelectionRadio`, `PiPZapSelection` and `SimpleChannelSelection`
(timer and plugin channel pickers). Once the card template is selected, **all** of these show a
sideways card row, so all their skin screens need a layout with room for it.

### 2.3 Differences from the mockups

| Mockup shows | Engine limit | Plan |
|---|---|---|
| Focused channel card with 30 % larger text | `carouselZoom` does scale a service list template, text included (unlike what `doc/LISTBOX_CAROUSEL.md` says), but the zoomed card overlaps its neighbours | Zoom 125 %, wider gaps, the focus second from the left |
| Channel name as logo | The list has picons | Picon, with the name when `!haspicon` |
| Fade with four colour stops | Skin gradients take at most three | Three colours, or a PNG with alpha if banding shows |
| Translucent cards over video | Unverified whether rounded rectangles blend or overwrite | Prototype (S2); fallback is a nearly opaque dark card |
| Rounded rectangles inside menu cards | `TemplatedMultiContent` does not offer `MultiContentEntryRectangle` | A rounded gradient entry in one colour; the selected card is the listbox's selection (phase 4) |
| One sentence under the menu title | `menu.xml` has no descriptions, and new sentences in a skin are not translated | Build the line from existing menu names ("Network", "Storage", ...), which enigma2 already translates |

### 2.4 How the current plugin interacts

- It sets *Menu style* to *Horizontal* (`syncMenuStyle`), so menu screens must be named
  `MenuHorizontal...`, not `menu_...`.
- The MENU key opened the cockpit menu (`CockpitMenu.py`), not the main menu. It was removed in
  phase 6 (D3).
- *Material skin setup* offers *Classic list* or *Carousel*; *Carousel* swaps in `PyServiceList`.

## 3. Decisions

All four recommendations were accepted on 2026-12-11. D3 was changed later that day: the cockpit
(favourites) menu had not proven useful in use, so it was removed.

| # | Question | Decided | Rejected alternative |
|---|---|---|---|
| D1 | How to fix zapping (2.1)? | Small patch in the plugin, active only for horizontal templates | Pure skin: make the cards a **vertical** strip on the left; zapping then works untouched, but the look differs from the mockup |
| D2 | Where does the new look live? | A branch `cinema` in CinemaSkinCockpit, replacing the Material look for these screens | A separate skin package: has to carry all ~330 screens |
| D3 | What does the MENU key show? | The main menu; the cockpit menu is removed | Restyle the cockpit menu as two card rows |
| D4 | Key hints on settings screens? | Keep a small dot-and-label row, shown only for keys that have a text; several screens have yellow/blue functions | None, as in the mockup |

## 4. Design tokens

### Colours

New file `src/skin/default/cinema_colors.yml`, included in `skin.yml` after `colors`. The shared
colours in `Common` stay untouched. The format is `#TTRRGGBB`, where `TT` is transparency
(`00` opaque, `FF` invisible).

| Name | Value | Use |
|---|---|---|
| `cx_ground` | `#07090E` | solid background, scrim base |
| `cx_focus` | `#3B5BFF` | the focused card or row |
| `cx_accent` | `#7C98FF` | progress bar |
| `cx_accent_text` | `#9DB4FF` | breadcrumb |
| `cx_text` | `#FFFFFF` | primary text |
| `cx_text_2` | `#E3E6EC` | descriptions |
| `cx_text_3` | `#AEB6C4` | values, secondary text |
| `cx_card` | `#E0FFFFFF` | unfocused card (white, 12 %) |
| `cx_card_solid` | `#262A2F3A` | fallback if blending fails |
| `cx_track` | `#C2FFFFFF` | empty part of a progress bar |
| `cx_scrim_0` | `#FF07090E` | fade: clear end |
| `cx_scrim_1` | `#4D07090E` | fade: middle |
| `cx_scrim_2` | `#0A07090E` | fade: dense end |

### Type

Add static TTF files (Manrope, SIL Open Font License; include the licence file) to `fonts/`:
Medium, Bold, ExtraBold. `fonts/Makefile.am` already installs `*.ttf`. Register them as new
fonts `CxMedium`, `CxBold`, `CxHeavy`; do **not** replace `Regular`, which would reflow every
other screen. Sizes are the mockup values and need calibrating against the engine (S5).

| Alias | Font | Size | Use |
|---|---|---|---|
| `cx_hero` | CxHeavy | 120 | main menu title |
| `cx_title` | CxHeavy | 100 | info bar and settings title |
| `cx_headline` | CxHeavy | 92 | programme title in the channel list |
| `cx_card_logo` | CxHeavy | 36 | channel name on a card |
| `cx_body` | CxMedium | 30 | descriptions |
| `cx_label` | CxBold | 30 | header line, menu card label |
| `cx_row` | CxBold | 28 | settings rows |
| `cx_value` | CxMedium | 24 | settings values |
| `cx_card_title` | CxBold | 23 | programme on a card |
| `cx_caption` | CxBold | 20 | number and time left on a card |

### Layout

1920 x 1080, 96 px side margins, 56 px top margin. Corner radius: 28 cards, 32 focus.

## 5. Phases

Each phase leaves a usable skin and is one or more commits on `cinema`.

### Phase 0: check the box and prototype the risks

- [x] Create branch `cinema` (it starts at commit `b0e1ce9`, 0.16.1).
- [ ] Tag the current state.
- [ ] Confirm the receiver's enigma2 is new enough: `createServiceList` exists in
      `/usr/lib/enigma2/python/Components/ServiceList.py` (templates and carousel arrived upstream
      in November 2026).
- [ ] Build one throwaway test screen or template for each question:

| # | Prototype | Pass | If it fails |
|---|---|---|---|
| S1 | Horizontal service list template with `carousel`, `carouselFocus="0"`, focus cell 390x308, others 300x236 | Focus sits at the left, neighbours are shorter and centred | Same height for all, drawn with padding; or `selectionZoom` without carousel |
| S2 | Rounded `rect` with `cx_card` over a gradient over live video | Card tints the fade, no hole to the raw video | Use `cx_card_solid` |
| S3 | Full-width 3-colour alpha gradient over video | Smooth, no visible bands | PNG scrim with alpha |
| S4 | Hold LEFT/RIGHT on the card row with the fades on screen | No visible lag | Smaller scrim, solid area behind the cards, no zoom |
| S5 | One label per new font size | Matches the mockup's size and line height | Adjust the font `scale` |

**Gate:** S1 and S4 decide whether the card row is viable. If not, take the vertical alternative (D1).
No separate prototypes were built: the cards of phase 3 are the test for S1 and S4.

### Phase 1: foundation

- [x] `fonts/`: add the three TTF files and the licence (`Makefile.am` now installs `*.txt` too).
- [x] `fonts.yml`: three fonts and the aliases of section 4.
- [x] `cinema_colors.yml` (new) and its include in `skin.yml`.
- [x] `screenpart_CxScrimBottom.yml` (new): the bottom fade. A gradient goes in
      `backgroundGradient`; the compiler rejects it in `backgroundColor`.
- [x] `screenpart_CxScrimSide.yml` (new): the side fade. Came with phase 5, its first user.
- [x] `screenpart_CxTopLine.yml` (new): the title and clock at the top, with its own fade.

**Done when:** the skin compiles and every existing screen looks as before.

### Phase 2: info bar

Lowest risk, so it goes first and proves the tokens.

Files: `screen_InfoBar.yml` (full screen at 0,0 instead of 38,862), new
`screenpart_CxInfoBarBody.yml`. The old `screenpart_InfoBar.yml` and `screenpart_InfoBarBody.yml`
are removed. Written, not yet tried on a receiver.

Differences from the mockup: the picon with number and name replaces the white name pill; the time
left is enigma2's own text, without the word "left"; the next event reads "21:00 · title", without
"Next at". The old bar's end time, orbital position, provider and next duration are gone.

| Element | Position | Source and converter |
|---|---|---|
| Fade | 0,520, 1920x560 | scrim part |
| Picon | 96,727, h 52 | `session.CurrentService`, `ServiceName Reference`, `Picon` |
| Number and badges (HD, Dolby, subtitles, record) | right of the picon | keep the `ServiceInfoBar` addon, restyled |
| Title | 96,788, 1728x138 (the font's line height), `cx_title` | `session.Event_Now`, `EventName Name` |
| Progress | 96,935, 1728x10 | `session.Event_Now`, `EventTime Progress` |
| Time left | 96,967, left | `EventTime Remaining`, `RemainingToText InMinutes` |
| Next | 96,967, right | `session.Event_Next`, start time and name |

- [ ] Check how a title that is too long behaves (one line, ellipsis).
- [ ] Check: no EPG data, radio service, recording running, timeshift, encrypted service.
- [ ] Leave `SecondInfoBar` and the movie player bar for phase 6.

**Done when:** zapping shows the new bar with correct data in all the cases above.

### Phase 3: channel cards

The largest and riskiest phase. Written, not yet tried on a receiver.

| Part | File |
|---|---|
| Template `cards`, with its styles | `servicelisttemplates.yml` |
| Screen `ChannelSelectionCards` (new) | `screen_ChannelSelectionCards.yml`, `screenpart_CxChannelBody.yml` |
| Zap fix, choice of the screen, setting (new) | `src/CardList.py`, installed from `plugin.py` |
| Setup choice *Cards* (default) or *Classic list* | `CinemaSkinSetup.py`, `PyServiceList.py` |

How it works:

- **Template.** Horizontal carousel with the selection in the first slot: cards 300x236, the
  selected one 390x308. The listbox is transparent, so each row of the template draws its slice of
  the card as a `rect`; the row without a fixed height takes up the difference in the larger card.
- **Screen.** The cards have a screen of their own, so *Classic list* keeps the old screens.
  `CardList.py` gives `ChannelSelectionCards` to `ChannelSelection`, `ChannelSelectionRadio`,
  `PiPZapSelection` and `SimpleChannelSelection` while a horizontal template is selected. The row is
  wider than the screen, so a sixth card peeks in at the right.
- **Zap fix.** `ServiceList.moveUp` / `moveDown` move one entry when the template is horizontal.
- **Setting.** enigma2's *Channel list design* is set to `cards` or `single` at the first start with
  the skin and whenever the plugin's setting changes. A design chosen in enigma2 in between is kept.
  The old Python carousel is no longer offered; its code is still there.

Differences from the mockup: no "LIVE" pill; cards are opaque (a translucent fill would replace the
fade under it and show the raw picture); the text of the selected card is not larger; the time left
reads "+26 min".

- [ ] On the box: the cards appear, the selected one is larger, corners and slices join cleanly.
- [ ] Holding LEFT / RIGHT is smooth (S4).
- [ ] Open a plugin's channel picker (AutoTimer, EPGRefresh, EPGImport) and check its screen.
- [ ] `screen_myChannelSelection.yml`: check that it still looks right.

**Remote control test (on the box):**

| Where | Key | Expected |
|---|---|---|
| Live TV | CH+ / CH- (zap) | exactly one channel |
| Live TV | UP / DOWN | list opens, moved by one |
| List | LEFT / RIGHT | one channel |
| List | UP / DOWN | jumps one screenful |
| List | CH+ / CH- | previous / next bouquet |
| List | OK, EXIT, number keys | as before |
| List | colour keys, MENU, INFO, EPG | as before |
| List, move mode | LEFT / RIGHT | the marked channel moves by one |
| List | markers, bouquet list, first and last entry | readable, wraps correctly |
| PiP zap, radio mode, timer channel picker | open and navigate | usable |

**Done when:** the whole table passes, also with the setting on *Classic list*.

### Phase 4: main menu

Files: `screen_MenuHorizontal_mainmenu.yml` and `screenpart_CxMainMenuBody.yml`. No Python in the
plugin; enigma2 picks the screen by its name while *Menu style* is *Horizontal*.

| Element | Position | How |
|---|---|---|
| Fade | full screen, dense at the bottom | a top fade and `screenpart_CxScrimBottom` |
| Channel, programme under it, clock | top | `session.CurrentService`, `session.Event_Now`, `global.CurrentTime` |
| Big title of the focused entry | 96,420, `cx_hero` | `source="menu"`, converter `StringListSelection` |
| What is inside | 96,592 | `source="description"`, filled by an applet |
| Card row | 96,718, h 268 | horizontal `Listbox`, cell 344, card 296 x 220, `selectionZoom` 121 |

- **What is inside.** The applet joins the names of the sub menu's entries (same order and
  conditions as `Screens/Menu.py`, cut off at about 80 characters) and stores them as the entry's
  description. Nothing new to translate, and it follows the setup level. *Plugins* has no line; an
  entry added by a plugin shows its own description.
- **Cards.** The list paints the selected card (`backgroundColorSelected`,
  `itemCornerRadiusSelected`); the template paints the others, blended over the fade. The cards do
  not move aside for the selected one: it grows into the margin of its cell.
- **Icons.** The applet loads them at 96 px. `MenuIconSize` and the list menus are untouched.
- **More than five entries.** The row scrolls one card at a time; a sixth card peeks in at the
  right.

Differences from the mockup: cards are 296 wide, not 312, so that a sixth one can peek in; channel
and programme are on two lines.

Checked without a box: the skin compiles with this as the only changed screen, and the applet runs
against `menu.xml`.

- [ ] On the box: the cards are translucent over the fade, no box shows around the selected one,
      its corners are clean.
- [ ] LEFT / RIGHT move one card and wrap; number keys open entries.
- [ ] Every entry opens, and coming back keeps icons and the line under the title.
- [ ] With plugin entries in the main menu (more than five) the row scrolls.

**Done when:** every main menu entry opens, LEFT/RIGHT and number keys work, and the other menus
look unchanged.

### Phase 5: settings screens

Written, not yet tried on a receiver. 53 of the 61 screens that share `screenpart_ConfigScreen`
get the new layout.

| Part | File |
|---|---|
| The shared part, now the cinema layout | `screenpart_ConfigScreen.yml`, `screenpart_CxConfigBody.yml` |
| The side fade (new) | `screenpart_CxScrimSide.yml` |
| The old window, for the screens below (new) | `screenpart_ConfigWindow.yml` |

| Element | Position | How |
|---|---|---|
| Fade | full screen, dense on the right | side scrim |
| Breadcrumb | 96,96, `cx_accent_text` | `ScreenPath` (enigma2's *Show screen path* on *Small*, the default) |
| Title | 96,148, 620x276, `cx_title`, two lines | `Title` |
| Help text of the focused setting | 96, bottom at 912, w 620 | `description` |
| Footnote | 96,924 | `footnote` |
| Settings list | 824,140, 1000 wide, 7 rows of 104 + 4 gap | widget `config`, focus `cx_focus`, radius 32 |
| Pager | 824,908 | as before |
| Key hints (D4) | 824,952 | the `ScreenButtonsBar` addon, which shows only keys that do something |

Eight screens keep the old window (`screenpart_ConfigWindow`), because they put elements of their
own at its coordinates: `AutoDiseqc`, `EPGSaveLoadConfiguration`, `IMDbSetup` (status lines),
`BluetoothSetupScreen`, `BluetoothDiscoveryScreen`, `MSNWeatherPluginSearch`,
`MSNWeatherPluginEntriesListConfigScreen` (lists) and `PositionerSetupLog` (a wide log).
`screenpart_ConfigScreenBody` is unchanged; `HdmiTestOptions` uses it too.

Differences from the mockup, both because enigma2 draws the rows itself: label and value have the
same colour, and the text starts 15 px inside the row, not 40. There are no arrows around the
selected value. `ConfigListSeperator` did not need a change: it only places sliders.

- [ ] On the box: only the selected row has a background; pager and key hints are readable.
- [ ] Section headers, separator lines, sliders and on/off switches look right in the tall rows.
- [ ] Long German labels: label and value do not collide (they share the row's whole width).
- [ ] Open the screens in ScreenViewCockpit, in particular those with a `list` instead of
      settings (`AnimationSetupScreen`, `MovieListTags`).
- [ ] The eight screens on the old window look as before.

**Done when:** all 61 screens have been looked at, and saving, cancelling, text input and the
virtual keyboard work.

### Phase 6: the remaining screens

Mockups: <https://claude.ai/artifact/SjgTveXkWQiAbuZwcis4XY#page-v3>. Written, not yet tried on a
receiver. The cockpit menu was removed instead of restyled (D3): MENU opens the main menu.

| Screens | Files |
|---|---|
| Sub menus (`MenuHorizontal`) | `screenpart_CxSubMenuBody.yml`; `screenpart_CxMenuApplet.yml` shared with the main menu |
| Programme details (`SecondInfoBar`, `SecondInfoBarSimple`) | `screenpart_CxDetailsBody.yml`, `screenpart_CxDetailsSignal.yml` |
| Recording playback (`MoviePlayer`) | `screenpart_CxPlayerBody.yml` |
| Messages and questions (`MessageBox`, `MessageBoxSimple`) | `screenpart_CxMessageBody.yml` |
| Choice lists (`ChoiceBox`, `RecordTimerQuestion`) | `screenpart_CxChoiceBody.yml` |
| Plugin browser (`PluginBrowser`) | `screenpart_CxPluginBody.yml` |

The plugin browser shows names only, in two columns of seven: the plugins' icons differ too much in
style and quality. The install and remove screens (`PluginDownloadBrowser`) keep the old look.

Differences from the mockups:

- Sub menus have no arrow at the end of the selected row.
- The playback bar has no knob on the progress bar, and the state is an icon without the word
  ("Paused"). The line above the title is the recording's short description, not date and channel.
  The end time is labelled with enigma2's "End time".
- The dialog's small line is its kind ("Question", with the seconds left), above the text, not a
  sentence below it.
- `DVDPlayer`, `MovieoffChoiceBox` and `SortbyChoiceBox` keep the old look.

Checked without a box: the skin compiles with only these screens changed, and the layout applets of
the dialogs run against stand-ins (long texts and long lists stay on the screen).

- [ ] On the box: sub menus show icons, the selected entry's name and what is inside it, also right
      after opening.
- [ ] INFO twice on live TV: the details; a long description scrolls; signal values on a satellite
      channel, stream address on IPTV.
- [ ] Play a recording: pause, wind, cut marks on the progress bar, the times.
- [ ] A yes/no question (restart), a message with a timeout, a long error message.
- [ ] A choice list (e.g. the extensions on BLUE): rows are centred, colour and number keys work,
      the list scrolls, the selection starts where it did before.
- [ ] A question that opens over another window (timer from the TV guide) is readable.
- [ ] Plugin browser: name and description at the left follow the selection, also right after
      opening; arrows and number keys work; moving a plugin (reordering) keeps the display right;
      the key hints fit in one line.

#### TV guide (mockup G)

The one screen that needs a changed enigma2: the engine draws the grid cells. Both repositories belong together.

- enigma2, `lib/gui/elistboxepggrid.cpp/.h`: rounded cells with gaps, the start time under the title, a
  progress bar in what is on now, other colours for what is over. All off unless a skin asks for them.
- enigma2, `Components/EpgListGrid.py`: the skin attributes `EntryCornerRadius`, `EntryGap`,
  `EntryProgressHeight`, `EntryTimeFontGraphical` / `...Infobar`, `EntryTimeForegroundColor[Selected]`,
  `EntryProgressColor[Selected]`, `EntryProgressBackgroundColor[Selected]`,
  `EntryForegroundColorPast`, `EntryBackgroundColorPast`; `TimelineFlat` on the time scale.
- Skin: `screenpart_CxGuideBody`, used by `GraphicalEPG` and `GraphicalEPGPIG` (no small picture any more).
  The infobar guide and the GraphMultiEPG plugin keep their old screens.

On an enigma2 without the change the screen still opens, with the usual square grid.

To test, after rebuilding enigma2:

- [ ] The guide opens; rounded cells, gaps, start times, the progress bar on what is on now.
- [ ] The video behind the fade is intact around the cells' corners (no holes, no dark squares).
- [ ] Moving with the arrows, paging, jumping a day: the top area follows, no leftovers of the old cells.
- [ ] The "now" line is where the progress bars end.
- [ ] A programme with a timer is red and has its clock icon.
- [ ] TV key: the bouquet list opens over the grid. INFO, MENU and the colour keys work.
- [ ] With the guide's own settings changed (rows per page, font size): rows too low for two lines show the title only.

Still without a design: the recordings list.

### Phase 7: release

- [ ] Update `README.md` (screenshots, channel list setting) and `docs/skin-structure.md`.
- [ ] Add translations for new plugin strings in `po/`.
- [ ] Bump the version, build the package, install it on a clean box, switch to another skin and
      back: menu style and channel list design must be restored.
- [ ] Merge `cinema` into `main`.

## 6. How to verify, every phase

1. Compile. A compile without errors is not proof: also search `skin.xml` for unexpanded `<vbox`,
   `<hbox` or `pager="`.
2. Run `tools/skinlint.py`, `tools/lint_frame_offsets.py`, `tools/unused_sources.py`.
3. Draw the changed screens with `yml2svg` for a quick layout check (boxes only, no real look).
4. On the box: `gitinstallscreen`, then MENU in ScreenViewCockpit to reload.
5. Use the screen with the remote, and read the enigma2 log for `[Skin] Error`.

## 7. Risks

| Risk | Impact | Mitigation |
|---|---|---|
| Large alpha fades are slow on the receiver | sluggish navigation | S4 first; shrink or flatten the fades |
| Carousel behaves differently than documented | channel design changes | S1 first; vertical alternative |
| An enigma2 update changes `ServiceList` | zap patch stops working | patch is small and checks the orientation; rerun the remote table after updates; offer the fix upstream |
| White text on bright video | unreadable | the fades are dense wherever there is text; test on a bright channel |
| Two looks side by side (recordings, infobar guide) | inconsistent | accept it, or design these too before the release |

Rollback at any point: select another skin, or install the package built from the tag of phase 0.

## All other screens

Done 2026-12-11 in CinemaSkinCockpit; compiles, not yet seen on a receiver. The screens without a design of their own
get the cinema look from the layers they share. These files are found before the ones of Common, which is unchanged:

| File | What it does |
|---|---|
| `colors.yml` | the `md_` color names with cinema values: dark ground, blue selection with white text |
| `fonts.yml` | `Regular`, `Medium`, `Bold` are Manrope, scaled to the width of Roboto |
| `radii.yml` | rounder corners |
| `frames.yml` | header and footer 28 px taller each, windows 56 px taller: bodies keep size and place |
| `screenpart_WindowBase/Header/Footer.yml` | one dark plane, large title, small key hints |

Redesigned one by one: `Volume`, `Mute`, `NumberZap`, `NumberZapExt`, `MinuteInput`, `ChapterZap`, `VideoMode`.

`plugin.py` (`keepColors`) puts the colors back after a plugin's skin is loaded: the Cockpit plugins define the same
names with the Material values. Their windows keep their own frame, in the cinema colors.

To check on the receiver:

- [ ] A large window (timer list), a medium one (file browser), a small one (audio selection): title, list, keys.
- [ ] Volume, mute, typing a channel number.
- [ ] The virtual keyboard.
- [ ] After opening a Cockpit plugin (MovieCockpit), the colors are still the cinema ones.
- [ ] Text that is cut off or overlaps: Manrope's lines are taller than Roboto's.


### Translucency

All windowed screens are 85 % opaque (`TT` = `26`): `cx_window`, the `md_surface*` tones used by
inner panels and lists, and the virtual keyboard cells share this value, so every surface shows the
picture to the same degree (a surface on top of another one replaces its pixels, it does not blend,
so equal values give equal results). `md_surface_solid` (`#0007090E`) stays opaque and is used only
by full-screen screens: Standby, Pic_Full_View, RadioInfoBar and the number help dialog.

- [ ] On the box: timer list, file browser, setup screens show the picture faintly; text stays readable
      over bright scenes. If not, raise the value in `colors.yml` and `cinema_colors.yml` (e.g. `1A`).

### Key bar

All cinema screens with keys (channel list, main menu, submenus, settings, plugin browser) have the standard
bar of the windows (`screenpart_CxKeyBar` includes `screenpart_WindowFooter`: same font, spacing, z position) at `96,1004`, 1728x36, right-aligned: the colour keys with their texts, then INFO/HELP/MENU/TEXT
as small pictures; keys without a text are not shown. The TV guide has it at the same height (it starts at 360 because of
its pager). Windowed screens have the same in the footer (`screenpart_WindowFooter`).

- [ ] On the box: channel list shows All / Satellites / Providers / Favourites; main menu shows only what it has;
      the bar does not touch the cards (they end at 998 and 986).

### The EPG of a service (EPGSelection)

Over the full picture, as the channel list and the TV guide: the picon, the bouquet and service, and the clock at the top;
nine rows of 88 at the left (a dark panel with a fade to the right, the selected row in `cx_focus`); at the right the
date, time and length of the selected event, its name (48, up to two lines), its progress (empty for an event that has not
begun), and its description, which scrolls when it is long. The picture-in-picture box is gone: the live picture is the
background. `screenpart_CxEPGBody`; the old three parts are removed.

- The columns of the list are the parameter `EPGSingleColumnSpecs` (`parameters.yml`: date 150, times 270), the font
  `EventFont` (`cx_body`) and `sidesMargin` of the list. One font for the three columns, so the date and the times are not
  dimmer than the name (the mockup showed them dimmer; that needs a change in `EpgListSingle.py`, as do day headers).
- The three fades do not overlap (no alphaBlend), so the list panel ends in an edge at x=1136 (the mockup had a smooth fade).
- [ ] On the box: the nine rows fill the list without a half row; long names are cut with "…"; the description scrolls;
      the key bar and the pager do not touch the list; EPGSelectionMulti keeps its old look.

The EPG search (`EPGSearch`, the plugin's screen) has the same look: `screenpart_CxEPGSearchBody`, with the fades
(`screenpart_CxEPGFade`) and the head of the selected event (`screenpart_CxEPGEvent`) shared with `screenpart_CxEPGBody`.
At the right it has the picon and the transponder of the service of the selected event instead of the progress bar.

- [ ] On the box: the columns of the list (date, times, orbital position, service: name) do not overlap with the font
      `cx_body`; the plugin draws them into the rectangles of the list, so the widths are `EPGSingleColumnSpecs`.
