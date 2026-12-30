# Nest Protect for eisy

**NEW in 1.1.0:** smoke and CO alerts straight to your phone (UD Mobile) and spoken on your Echo (needs the [Alexa Devices plugin](https://github.com/macjeff/alexa-devices-eisy)). Step-by-step setup is below.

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

**Price:** 7-day free trial, then $5. In eisy-ui open Plugins, add a Store plugin, and pick **Nest Protect** (author macjeff).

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

## UD Mobile phone alerts, step by step

Your eisy can send an alert straight to your phone for smoke, carbon monoxide, a battery to replace, an offline alarm, a failed self-test, an alarm due for replacement, or an expired Nest sign-in. No program and no key is needed. Alerts are off until you turn them on.

1. Install the **UD Mobile** app on your phone, sign in, and allow notifications when the phone asks.
2. First set up the plugin with your Nest values (see the setup steps) and wait until your alarms show as nodes.
3. On the eisy open this plugin's **Configuration** page.
4. Find the setting **phone_alerts** and enter **yes**. If it is not listed (you updated from an older version), add a new setting with the name phone_alerts and the value yes.
5. Optional: to alert only one group of phones, set **alert_group** to the group's name exactly as UD Mobile shows it. Leave it empty to use the eisy's default phones.
6. Press **Save**. No restart is needed.
7. Reload the eisy page, open the **Nest Protect** controller node and press **Send Test Alert**. Your phone should show "Test alert" within a minute. (If you updated and the button is missing, restart the plugin once.)

**What you will get:** for example "Kitchen Protect: smoke EMERGENCY", and later "Kitchen Protect: smoke OK again (clear)".

**Optional settings**

| Setting | What it does | Example |
|---|---|---|
| alert_skip | Alerts to leave out, separated by commas. Names: smoke, carbon monoxide, battery, connection, self-test, replacement, sign-in | battery, connection |
| alert_groups | Sends certain alarms to their own group, as part of the alarm's name = group | Garage=Workshop |
| alert_message | Your own wording; {what} marks what happened | There is a {what} at home |

With alert_message set, no "OK again" messages are sent.

**If no alert arrives:** check phone_alerts is yes and saved, check phone notifications are allowed for UD Mobile, and clear alert_group to rule out a misspelled group name.

**Important:** the alarms are checked about every two minutes and alerts start a few minutes after the plugin starts. This is extra notice only. Never rely on it as your only smoke or CO alert.

## Alexa spoken alerts

Nest Protect can also say its alerts out loud on your Amazon Echo. This requires the **Alexa Devices** plugin by macjeff, version 2.2 or newer, from the eisy plugin store. Instructions and details: https://github.com/macjeff/alexa-devices-eisy (forum: https://forum.universal-devices.com/topic/47794 )

Spoken alerts are off until you turn them on. No Amazon skill, extra key or program is needed.

### Step 1: set up Alexa Devices (once for all your plugins)

Skip this if Alexa Devices already works on your eisy.

1. In the eisy plugin store, install **Alexa Devices**.
2. In your Amazon account, turn on 2-step verification with an authenticator app. Text message codes do not work.
3. Open the Alexa Devices Configuration page and enter your Amazon **email** and **password**.
4. Wait for a new code in the authenticator app, type the 6 digits in **code** within about 30 seconds, press Save, and restart Alexa Devices once.
5. Wait about 2 minutes until your Echo devices show as nodes. Do not restart again while it says Signing in.

### Step 2: turn on spoken alerts in Nest Protect

1. Open the Nest Protect Configuration page.
2. Add the setting **alexa_alerts** with the value **yes**.
3. Press Save. No restart is needed.
4. Reload the eisy page, open the Nest Protect controller node and press **Send Test Alert**. Your Echo says: Nest Protect. Test alert. Spoken alerts are working.

Alexa speaks the same things as the phone alerts described above. The phone alerts do not have to be on. New problems are checked once a minute, starting a few minutes after the plugin starts.

### Optional settings

- **alexa_device**: which Echo or speaker group speaks. Leave it empty and every Echo speaks. To use one, type its **name** (for example `Kitchen`) or its **number** (for example `5`). Capitals, spaces and apostrophes do not matter: `Jeffs office` finds Jeff's office. Names need Alexa Devices 2.2 or newer. See "Pick which Echo speaks" below for how to find the name and the number.
- **alexa_message**: your own wording, with {what} where the alert goes, for example: Heads up. {what}
- Start alexa_message with [announce] to get the announcement chime, or with [device 3] to use Echo number 3.
- **alert_skip** leaves alerts out of speech too.
- They can be spoken at any hour, including at night.

### Pick which Echo speaks

By default every Echo speaks. To use just one:

1. In eisy-ui, open the **Alexa Devices** plugin and click its **Announcements** node.
2. Press **Set Target**. The list shows every Echo and speaker group with its number, like **Kitchen (5)** or **Jeffs office (11)**. Do not choose one; just read it and close the list.
3. Open this plugin's **Configuration** page, add the setting **alexa_device**, and type the name (`Kitchen`) or the number (`5`). Press **Save**.
4. Press **Send Test Alert** on this plugin's controller node and listen. The Echo you picked should speak.

Good to know:
- A name or a number both work. Names are easier to read; numbers are shorter.
- If two Echos have similar names, type the whole name. A name that fits two Echos is refused, and the log says so.
- If the name matches no Echo, nothing is spoken and the log says "no Echo called ...". Check the spelling against the Set Target list.
- Speaker groups work too, so one group can reach many Echos.
- If you ever delete and reinstall Alexa Devices, names keep working, but numbers might change. Check the Set Target list again.
- To pick the Echo for one message only, start `alexa_message` with `[device Kitchen]` or `[device 5]`. Start it with `[announce]` for the announcement chime. You can use both: `[device Kitchen] [announce] Heads up. {what}`.

### If you hear nothing

- Check that alexa_alerts is yes and that you pressed Save.
- Check that Alexa Devices is running, signed in and version 2.2 or newer.
- Check the alexa_device name or number against the Set Target list (see Pick which Echo speaks), or leave it empty.
- A request that Alexa Devices does not pick up within 2 minutes is dropped, so nothing is said late. The log of this plugin notes it the next time it speaks.

**Important:** spoken alerts follow the same two-minute check as the phone alerts. The Protect itself still sounds; this is extra notice only, never your only smoke or CO warning.

## Settings (configuration page)

**Read first:** this uses an unofficial sign-in made from your own browser session, and it can stop working at any time. It is not a replacement for your alarms or the Nest app. The cookies value is a signed-in Google session, so keep it private.

Enter these values yourself and save. The plugin checks again within about two minutes:

- **issue_token**: a long web address that starts with `https://accounts.google.com/o/oauth2/iframerpc`. Copy it from your browser's developer tools (Network tab) while signing in to home.nest.com with Google.
- **cookies**: the full cookie string of the request to `accounts.google.com/o/oauth2/iframe`. It is long and has many name=value pairs; do not include the word `cookie:`.
- **offline_hours** (optional): hours without a check-in before an alarm is shown as offline. Default 6.

Tip: capture these in a separate browser profile used only for this (Firefox works well), close the profile right after copying, and do not sign out of home.nest.com. The "Renew sign-in" command on the Nest Protect controller shows these steps again.

## Plugin notices

The messages this plugin shows on its own page about a problem (a failed sign-in, a lost connection and the like) can also alert you. Each is a separate setting, off until you add it: add a custom parameter named `Alert on plugin problem to UD Mobile` with the value `yes`, and/or one named `Alert on plugin problem to Alexa` with the value `yes`, then Save. Optional: `notice_group` sends the UD Mobile ones to another group than `alert_group`. Each problem is sent once, when it first appears. Alexa speaks on the Echo or speaker group set in `alexa_device` (empty is every Echo) and requires the Alexa Devices plugin.

## Release notes

**1.1.2** (December 30, 2026)
- The Echo for Alexa spoken alerts can be chosen by its name (for example Kitchen) as well as by its number. Names need Alexa Devices 2.2 or newer. The Alexa instructions are rewritten step by step.

**1.1.0** (December 27, 2026)
- Direct UD Mobile alerts (off until you turn them on)
- Alexa spoken alerts, with the Alexa Devices plugin (off until you turn them on)
- Send Test Alert button

**1.0.0 - December 24, 2026**
- First store release.

FULLY COMPATIBLE WITH NEW EISY PLUGINS.
