# Nest Protect for eisy

**This one is for the SMOKE DETECTORS.** Nest Protect smoke and CO alarms, not Nest thermostats. Let your house react to smoke or CO.

- Smoke and CO state for each alarm, named by room, for your programs: turn on lights, shut off the HVAC fan, send yourself a message
- Catch problems early: battery state, wired power, self-test result, offline alarms
- Know when to act: days until each alarm should be replaced and days since its last manual test
- One summary node counts active alarms, batteries to replace and offline alarms
- Tells you when the Nest sign-in needs renewing, with a Renew sign-in button that shows the steps
- Read only: it never sends a command to your alarms

**IMPORTANT: you must sign in to your Nest account with Google.** An old Nest-only login will not work. Your alarms do NOT need to be in the Google Home app; they can stay in the Nest app.

**You need:** to copy two sign-in values from your own web browser once (step by step on the configuration page), and internet. Tested with wired Protects; battery-only Protects are untested.

**Please note:** this is NOT a replacement for your alarms or the Nest app. It checks about every two minutes and can stop working without notice. It uses an unofficial sign-in that Google may end or block at any time, and it may be against Google's terms. The saved value is a signed-in Google session, so keep it private. Not made or approved by Google.

![A Nest Protect alarm on the eisy](nest_protect_alarm.png)

**Price:** 7-day free trial, then $15. In eisy-ui open Plugins, add a Store plugin, and pick **Nest Protect** (author macjeff).

## Details

Shows your Nest Protect smoke and CO alarms on the eisy: smoke state, CO state, battery state, wired power, self-test result, how long since the alarm last checked in, days until it should be replaced, days since the last manual test, and whether it is online. A summary node counts active alarms, batteries to replace and offline alarms, and tells you whether the Nest sign-in is still good. It never sends a command to a Protect.

**Warning, please read:**
- **This is not a replacement for your alarms.** The Protect still sounds, and the Nest and Google Home apps still notify you. This plugin only mirrors the state, it checks about every two minutes, and it can stop working without notice. Never rely on it as your only alert.
- **Unofficial sign-in.** Google's official Nest interface does not support Nest Protect. This plugin signs in the way the Nest website does, using two values copied from your own browser session. Google may end that session, change the interface or block it at any time, and using it may be against the terms of your account. Use it at your own risk.
- **The cookies value is a signed-in Google session.** Anyone who gets it can act as you in Google until you sign out of that session. It is stored in this plugin's settings on your eisy. Never share it, never post a screenshot of it, and keep it out of any backup you share.

**Setup**
1. Use a separate browser profile just for this (Firefox works well). Open the browser's developer tools on the Network tab, then sign in to home.nest.com with your Google account.
2. Find the request whose address starts with `https://accounts.google.com/o/oauth2/iframerpc`. Copy its full address into `issue_token`.
3. Find the request to `accounts.google.com/o/oauth2/iframe` and copy the full cookie string into `cookies` (leave out the word "cookie:"). It is long and has many name=value pairs.
4. Close that browser profile right after copying and do not sign out of home.nest.com, because signing out ends the session.
5. Type both values into the plugin configuration yourself and save. The plugin checks again within about two minutes. If the sign-in stops working, the plugin shows a notice and the summary node shows "Signed out"; repeat the steps to get fresh values. While signed out, the plugin tries again only once an hour, and it tries right away when you save new values. If three checks in a row fail for another reason, the notice "Nest Protect: connection lost, restart plugin" appears. If you clear either notice, it stays cleared while that same problem continues.

**Renew sign-in button:** the Nest Protect controller has a "Renew sign-in" command. Pressing it shows the renewal steps as a notice, which clears itself after the next good check.

**Restart Plugin button:** the controller also has a "Restart Plugin" command, so a program (or UD Mobile) can restart the plugin.

**Nodes:** one node per Protect, named from the room in the Nest app (a repeated name gets the last four characters of the alarm's serial number added), and one summary node. Each Protect's first field is Online (Online or Offline).

**Settings:** `offline_hours` (optional, default 6): hours without a check-in before an alarm is shown as offline.

The plugin never sends anything to your Protects and has no controls.

Third-party notices are in THIRD_PARTY_NOTICES.md. This plugin's own code is MIT licensed; see LICENSE.md.

## Settings (configuration page)

**Read first:** this uses an unofficial sign-in made from your own browser session, and it can stop working at any time. It is not a replacement for your alarms or the Nest app. The cookies value is a signed-in Google session, so keep it private.

Enter these values yourself and save. The plugin checks again within about two minutes:

- **issue_token**: a long web address that starts with `https://accounts.google.com/o/oauth2/iframerpc`. Copy it from your browser's developer tools (Network tab) while signing in to home.nest.com with Google.
- **cookies**: the full cookie string of the request to `accounts.google.com/o/oauth2/iframe`. It is long and has many name=value pairs; do not include the word `cookie:`.
- **offline_hours** (optional): hours without a check-in before an alarm is shown as offline. Default 6.

Tip: capture these in a separate browser profile used only for this (Firefox works well), close the profile right after copying, and do not sign out of home.nest.com. The "Renew sign-in" command on the Nest Protect controller shows these steps again.

## Release notes

**1.0.0 - December 24, 2026**
- First store release.

FULLY COMPATIBLE WITH NEW EISY PLUGINS.
