-- shared luacheck defaults for The Broken Compass addons.
-- addon-check.yml uses this when the addon repo has no .luacheckrc of its own.
-- to start one, copy this file to the addon's root as .luacheckrc and add the
-- addon's own globals (saved variables, slash commands, its namespace).

std = "lua51"
max_line_length = false
codes = true

-- addons define their saved variables and frames as globals at the top level.
allow_defined_top = true

-- relative to this file's folder: correct once it is copied into an addon.
exclude_files = {
    ".release/**",
    "Libs/**",
    "libs/**",
}

ignore = {
    "11./SLASH_.*", -- slash command globals: SLASH_FOO1 = "/foo"
    "11./BINDING_.*", -- key binding labels
    "212/self", -- unused self in methods
    "212/event", -- unused event in OnEvent handlers
    "212/%.%.%.", -- unused vararg
}

-- the WoW API the addons use most. not complete: add what's missing in the
-- addon's own .luacheckrc rather than turning W113 off.
read_globals = {
    -- Lua extensions the client adds
    "bit", "date", "time", "format", "strsplit", "strjoin", "strtrim", "strlen",
    "strlower", "strupper", "strfind", "strmatch", "strsub", "strrep", "gsub",
    "tinsert", "tremove", "wipe", "tContains", "tInvert", "CopyTable", "Mixin",
    "CreateFromMixins", "floor", "ceil", "max", "min", "abs", "random",
    "securecall", "issecurevariable", "hooksecurefunc", "debugstack",
    "geterrorhandler", "seterrorhandler", "GetTime", "GetServerTime", "C_Timer",
    "issecretvalue", -- Midnight secret values

    -- frames and UI
    "CreateFrame", "UIParent", "WorldFrame", "GameTooltip", "GameFontNormal",
    "GameFontNormalSmall", "GameFontNormalLarge", "GameFontHighlight",
    "GameFontHighlightSmall", "GameFontDisable", "ChatFontNormal",
    "UISpecialFrames", "UIErrorsFrame", "DEFAULT_CHAT_FRAME", "ChatFrame1",
    "StaticPopup_Show", "StaticPopup_Hide", "StaticPopupDialogs",
    "PlaySound", "SOUNDKIT", "ShowUIPanel", "HideUIPanel", "InCombatLockdown",
    "IsShiftKeyDown", "IsControlKeyDown", "IsAltKeyDown", "GetCursorPosition",
    "Settings", "InterfaceOptions_AddCategory", "InterfaceOptionsFrame_OpenToCategory",
    "ColorPickerFrame", "UIDropDownMenu_Initialize", "UIDropDownMenu_CreateInfo",
    "UIDropDownMenu_AddButton", "UIDropDownMenu_SetText", "ToggleDropDownMenu",
    "CloseDropDownMenus", "MenuUtil", "SlashCmdList", "hash_SlashCmdList",
    "ChatFrame_AddMessageEventFilter", "ChatEdit_InsertLink",
    "NORMAL_FONT_COLOR", "HIGHLIGHT_FONT_COLOR", "RED_FONT_COLOR",
    "GREEN_FONT_COLOR", "GRAY_FONT_COLOR", "WHITE_FONT_COLOR",
    "RAID_CLASS_COLORS", "CLOSE", "OKAY", "CANCEL", "ACCEPT", "YES", "NO",

    -- units, players and groups
    "UnitName", "UnitFullName", "UnitGUID", "UnitExists", "UnitIsPlayer",
    "UnitClass", "UnitRace", "UnitLevel", "UnitSex", "UnitFactionGroup",
    "UnitIsUnit", "UnitInParty", "UnitInRaid", "IsInGroup", "IsInRaid",
    "IsInGuild", "GetNumGroupMembers", "GetRealmName", "GetNormalizedRealmName",
    "Ambiguate", "GetZoneText", "GetSubZoneText", "GetRealZoneText",
    "GetLocale", "GetBuildInfo", "IsLoggedIn",

    -- addon and chat comms
    "C_AddOns", "C_ChatInfo", "C_NamePlate", "C_Map", "C_Item", "C_Spell",
    "C_FriendList", "C_GuildInfo", "C_Club", "C_EncodingUtil", "Enum",
    "SendChatMessage", "GetChannelName", "JoinChannelByName",
    "WOW_PROJECT_ID", "WOW_PROJECT_MAINLINE", "WOW_PROJECT_CLASSIC",

    -- libraries and other addons
    "LibStub", "TRP3_API",
}
