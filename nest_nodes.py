import os
import re
import time

import requests
import udi_interface

LOGGER = udi_interface.LOGGER

NA = 9999   # shown as "N/A" on the node pages
UA_WEB = ('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_14_5) AppleWebKit/537.36 (KHTML, like Gecko) '
          'Chrome/75.0.3770.100 Safari/537.36')
UA_NEST = 'Nest/5.0.0.23 (iOScom.nestlabs.jasper.release) os=11.0'
NEST_WEB_KEY = 'AIzaSyAdkSIMNc51XGNEAYWasX9UOWkS5P6sZE4'   # the Nest website's own public key
OFFLINE_AFTER_H = 6      # a Protect is called offline after this many hours without a check-in (setting: offline_hours)
RETRY_AFTER_AUTH_FAIL_S = 3600   # after Google refuses the saved sign-in, wait this long before trying again

_st = {'old': {}, 'jwt': None, 'userid': None, 'exp': 0.0, 'where': {}, 'last_ok': 0.0, 'bad_hash': None, 'bad_until': 0.0}

# Google/Nest refused the saved sign-in values (expired, signed out, or wrong).
AuthError = type('AuthError', (Exception,), {})


def _set(node, driver, value):
    if value is not None:
        node.setDriver(driver, value, True, True)


def _num(value, scale=1.0):
    try:
        return round(float(value) * scale, 2)
    except (TypeError, ValueError):
        return None


class SummaryNode(udi_interface.Node):
    id = 'npsum'
    hint = [7, 0, 0, 0]       # sensors/actuators category (icon)
    drivers = [
        {'driver': 'ST', 'value': 0, 'uom': 2},
        {'driver': 'ALARM', 'value': 0, 'uom': 56},
        {'driver': 'LOWBAT', 'value': 0, 'uom': 56},
        {'driver': 'OFFLINE', 'value': 0, 'uom': 56},
        {'driver': 'TOTAL', 'value': 0, 'uom': 56},
    ]


class ProtectNode(udi_interface.Node):
    id = 'nprotect'
    hint = [16, 0, 0, 0]      # security / health / safety category (icon)
    drivers = [
        {'driver': 'ST', 'value': 1, 'uom': 2},
        {'driver': 'SMOKE', 'value': 0, 'uom': 25},
        {'driver': 'CO', 'value': 0, 'uom': 25},
        {'driver': 'BATT', 'value': 0, 'uom': 25},
        {'driver': 'BATLVL', 'value': 0, 'uom': 56},
        {'driver': 'LINE', 'value': 0, 'uom': 2},
        {'driver': 'SELFTEST', 'value': 1, 'uom': 2},
        {'driver': 'SEEN', 'value': NA, 'uom': 25},
        {'driver': 'REPL', 'value': NA, 'uom': 25},
        {'driver': 'TESTD', 'value': NA, 'uom': 25},
        {'driver': 'HEADSUP', 'value': 0, 'uom': 2},
        {'driver': 'NLIGHT', 'value': 0, 'uom': 2},
        {'driver': 'STEAM', 'value': 0, 'uom': 2},
    ]

    def update(self, d):
        for drv in ('ST', 'SMOKE', 'CO', 'BATT', 'BATLVL', 'LINE', 'SELFTEST', 'SEEN', 'REPL', 'TESTD',
                    'HEADSUP', 'NLIGHT', 'STEAM'):
            _set(self, drv, d.get(drv))


def _param(ctl, name, default):
    try:
        return float((getattr(ctl, '_params', {}) or {}).get(name) or default)
    except (TypeError, ValueError):
        return default


def _login(p):
    """Google cookies + issue_token -> short-lived Nest web token. Raises AuthError if refused."""
    try:
        r = requests.get(p['issue_token'], timeout=25, headers={
            'Sec-Fetch-Mode': 'cors', 'User-Agent': UA_WEB, 'X-Requested-With': 'XmlHttpRequest',
            'Referer': 'https://accounts.google.com/o/oauth2/iframe', 'Cookie': p['cookies']})
    except requests.RequestException as e:
        raise RuntimeError('network problem reaching Google (%s)' % type(e).__name__)
    if r.status_code in (400, 401, 403):
        raise AuthError('Google refused the saved sign-in (HTTP %d)' % r.status_code)
    if r.status_code != 200:
        raise RuntimeError('Google answered HTTP %d' % r.status_code)
    token = (r.json() or {}).get('access_token')
    if not token:
        raise AuthError('Google sent no access token (saved sign-in expired)')
    try:
        r2 = requests.post('https://nestauthproxyservice-pa.googleapis.com/v1/issue_jwt', timeout=25, headers={
            'Authorization': 'Bearer ' + token, 'User-Agent': UA_WEB, 'X-Goog-API-Key': NEST_WEB_KEY,
            'Referer': 'https://home.nest.com'}, data={
            'embed_google_oauth_access_token': '1', 'expire_after': '3600s',
            'google_oauth_access_token': token, 'policy_id': 'authproxy-oauth-policy'})
    except requests.RequestException as e:
        raise RuntimeError('network problem reaching Nest (%s)' % type(e).__name__)
    if r2.status_code in (400, 401, 403):
        raise AuthError('Nest refused the sign-in (HTTP %d)' % r2.status_code)
    if r2.status_code != 200:
        raise RuntimeError('Nest sign-in answered HTTP %d' % r2.status_code)
    j = r2.json() or {}
    userid = (((j.get('claims') or {}).get('subject') or {}).get('nestId') or {}).get('id')
    if not j.get('jwt') or not userid:
        raise AuthError('Nest sign-in reply was incomplete')
    _st['jwt'] = j['jwt']
    _st['userid'] = userid
    exp = (j.get('claims') or {}).get('expirationTime')
    try:
        from datetime import datetime
        _st['exp'] = datetime.strptime(exp[:19], '%Y-%m-%dT%H:%M:%S').timestamp() if exp else time.time() + 3000
    except Exception:
        _st['exp'] = time.time() + 3000


def _buckets():
    body = ('{"known_bucket_types":["topaz","widget_track","where"],"known_bucket_versions":[]}')
    try:
        r = requests.post('https://home.nest.com/api/0.1/user/%s/app_launch' % _st['userid'], data=body, timeout=40,
                          headers={'Content-type': 'text/json', 'User-Agent': UA_NEST, 'X-nl-protocol-version': '1',
                                   'X-nl-user-id': _st['userid'], 'Authorization': 'Basic ' + _st['jwt']})
    except requests.RequestException as e:
        raise RuntimeError('network problem reading Nest (%s)' % type(e).__name__)
    if r.status_code in (401, 403):
        _st['jwt'] = None
        raise AuthError('Nest refused the token (HTTP %d)' % r.status_code)
    if r.status_code != 200:
        raise RuntimeError('Nest answered HTTP %d' % r.status_code)
    out = {'topaz': {}, 'widget_track': {}, 'where': {}}
    for b in (r.json() or {}).get('updated_buckets') or []:
        key = str(b.get('object_key') or '')
        cat, _, ident = key.partition('.')
        if cat in out and isinstance(b.get('value'), dict):
            out[cat][ident] = b['value']
    return out


def _where_name(where, structure_id, where_id):
    for w in ((where.get(str(structure_id)) or {}).get('wheres') or []):
        if str(w.get('where_id')) == str(where_id):
            return w.get('name')
    return None


def _read(ctl, p):
    if not _st['jwt'] or time.time() > _st['exp'] - 180:
        _login(p)
    try:
        data = _buckets()
    except AuthError:
        _login(p)    # one retry with a fresh token
        data = _buckets()
    off_h = _param(ctl, 'offline_hours', OFFLINE_AFTER_H)
    items = []
    for serial, v in data['topaz'].items():
        last_ms = (data['widget_track'].get(serial) or {}).get('last_connection') or v.get('$timestamp')
        hours = None
        if last_ms:
            hours = max(0.0, (time.time() - float(last_ms) / 1000.0) / 3600.0)
        online = 1 if (hours is not None and hours <= off_h) else 0
        repl = v.get('replace_by_date_utc_secs')
        days_repl = int((float(repl) - time.time()) // 86400) if repl else None
        test = v.get('latest_manual_test_start_utc_secs')
        days_test = int((time.time() - float(test)) // 86400) if test else None
        tests = [v.get(k) for k in v if k.startswith('component_') and k.endswith('_test_passed')
                 and k[len('component_'):-len('_test_passed')] not in ('heat', 'us', 'hum')]
        where_spoken = _where_name(data['where'], v.get('structure_id'), v.get('spoken_where_id'))
        where_custom = _where_name(data['where'], v.get('structure_id'), v.get('where_id'))
        where = where_custom or where_spoken
        LOGGER.info('Nest Protect location labels: tail=%s where_id_name=%r spoken_name=%r description=%r',
                    str(serial)[-4:], where_custom, where_spoken, v.get('description'))
        name = (v.get('description') or where or 'Nest Protect').strip()
        failing = sorted(k[len('component_'):-len('_test_passed')] for k in v
                         if k.startswith('component_') and k.endswith('_test_passed') and not v.get(k))
        LOGGER.info('Nest Protect found: description=%r where=%r tail=%s model=%s failing_tests=%s line=%s',
                    v.get('description'), where, str(serial)[-4:], v.get('model'), failing, v.get('line_power_present'))
        d = {
            'ST': online,
            'SMOKE': min(int(v.get('smoke_status') or 0), 2),
            'CO': min(int(v.get('co_status') or 0), 2),
            'BATT': 0 if not v.get('battery_health_state') else 1,
            'BATLVL': _num(v.get('battery_level')),
            'LINE': 1 if v.get('line_power_present') else 0,
            'SELFTEST': 1 if (tests and all(bool(t) for t in tests)) else (1 if not tests else 0),
            'SEEN': min(int(hours * 60), NA - 1) if hours is not None else NA,
            'REPL': max(0, min(days_repl, NA - 1)) if days_repl is not None else NA,
            'TESTD': max(0, min(days_test, NA - 1)) if days_test is not None else NA,
            'HEADSUP': 1 if v.get('heads_up_enable') else 0,
            'NLIGHT': 1 if v.get('night_light_enable') else 0,
            'STEAM': 1 if v.get('steam_detection_enable') else 0,
        }
        _st['old'][serial] = (v.get('description') or where_spoken or 'Nest Protect').strip()
        items.append((serial, name, d))
    names = [n for _, n, _ in items]
    items = [(s_, (n if names.count(n) == 1 else '%s (%s)' % (n, str(s_)[-4:])), d_) for s_, n, d_ in items]
    return items


def _address(ctl, serial):
    clean = re.sub(r'[^a-z0-9]', '', str(serial).lower())
    return ctl.poly.getValidAddress('np' + clean[-10:])


def _first_hint(ctl):
    """True once, until the icon-hint marker file exists (re-adds nodes so the new hint is applied)."""
    return not os.path.exists(os.path.join(ctl.persist_dir, 'hint_v1.txt'))


def poll(ctl, add_nodes=False):
    p = getattr(ctl, '_params', {}) or {}
    if not p.get('issue_token') or not p.get('cookies'):
        return False
    poly = ctl.poly
    # Gentler retries: once Google has refused THESE saved values, do not ask again for an hour.
    # Newly pasted values (different hash) are tried right away.
    cred_id = hash((p.get('issue_token'), p.get('cookies')))
    if _st.get('bad_hash') == cred_id and time.time() < _st.get('bad_until', 0.0):
        return False
    sn = poly.getNode(poly.getValidAddress('npsummary'))
    if sn is None and add_nodes:
        sn = poly.addNode(SummaryNode(poly, ctl.address, poly.getValidAddress('npsummary'),
                                      poly.getValidName('Nest Protect Summary')), rename=_first_hint(ctl))
    try:
        items = _read(ctl, p)
    except AuthError as e:
        _st['bad_hash'] = cred_id
        _st['bad_until'] = time.time() + RETRY_AFTER_AUTH_FAIL_S
        LOGGER.error('Nest Protect: sign-in problem: %s (will retry in %d minutes)', e, RETRY_AFTER_AUTH_FAIL_S // 60)
        poly.Notices['np_auth'] = ('Nest sign-in expired or was refused. Capture new issue_token and cookies '
                                   'and paste them in this plugin configuration, then save.')
        if sn is not None:
            _set(sn, 'ST', 0)
        return False
    except Exception as e:
        LOGGER.error('Nest Protect poll failed: %s: %s', type(e).__name__, e)
        _st['fails'] = _st.get('fails', 0) + 1
        if _st['fails'] >= 3:
            poly.Notices['np_error'] = 'Nest Protect: connection lost, restart plugin'
        return False
    _st['bad_hash'] = None
    _st['fails'] = 0
    poly.Notices.delete('np_auth')
    poly.Notices.delete('np_error')
    poly.Notices.delete('np_renew')
    _st['last_ok'] = time.time()
    _poll_ok(ctl)
    alarm = low = off = 0
    marker = os.path.join(ctl.persist_dir, 'names_v2.txt')
    first_names = add_nodes and not os.path.exists(marker)
    for serial, name, d in items:
        addr = _address(ctl, serial)
        node = poly.getNode(addr)
        label = name if re.search(r'protect|smoke|alarm', name, re.I) else name + ' Protect'
        if node is None:
            if not add_nodes:
                continue
            node = poly.addNode(ProtectNode(poly, ctl.address, addr, poly.getValidName(label)), rename=(first_names or _first_hint(ctl)))
        elif add_nodes:
            # one-time fix: a node still carrying the old plain default name gets the app's own room name
            old = _st['old'].get(serial) or ''
            old_label = old if re.search(r'protect|smoke|alarm', old, re.I) else old + ' Protect'
            if node.name == old_label and old_label != label:
                try:
                    poly.renameNode(addr, poly.getValidName(label))
                    LOGGER.info('Nest Protect: renamed %s -> %s', old_label, label)
                except Exception as e:
                    LOGGER.error('Nest Protect: rename failed: %s', e)
        node.update(d)
        if d['SMOKE'] or d['CO']:
            alarm += 1
        if d['BATT']:
            low += 1
        if not d['ST']:
            off += 1
    if add_nodes and _first_hint(ctl):
        try:
            open(os.path.join(ctl.persist_dir, 'hint_v1.txt'), 'w').write('1')
            LOGGER.info('Nest Protect: icon hints applied once')
        except Exception as e:
            LOGGER.error('Nest Protect: could not write hint marker: %s', e)
    if first_names:
        try:
            open(marker, 'w').write('1')
            LOGGER.info('Nest Protect: node names refreshed once from the Nest app room names')
        except Exception as e:
            LOGGER.error('Nest Protect: could not write name marker: %s', e)
    if sn is not None:
        _set(sn, 'ST', 1)
        _set(sn, 'ALARM', alarm)
        _set(sn, 'LOWBAT', low)
        _set(sn, 'OFFLINE', off)
        _set(sn, 'TOTAL', len(items))
    return True


def _poll_ok(ctrl):
    # 0.x: records the time of the last successful poll so Plugin Watch can tell 'quiet because nothing changed' from 'not working'
    try:
        import os as _os, time as _t
        open(_os.path.join(ctrl.persist_dir, 'last_poll_ok'), 'w').write(str(int(_t.time())))
    except Exception:
        pass
