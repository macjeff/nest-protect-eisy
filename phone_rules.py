"""Which node values send a phone alert."""
TITLE = 'Nest Protect'
# (nodedef, driver, label, bad values or 'count', words, good values)
_ALARM = {0: 'clear', 1: 'HEADS-UP', 2: 'EMERGENCY'}
RULES = [
    ('nprotect', 'GV1', 'smoke', {1, 2}, _ALARM, {0}),
    ('nprotect', 'CO', 'carbon monoxide', {1, 2}, _ALARM, {0}),
    ('nprotect', 'GV2', 'battery', {1}, {0: 'good', 1: 'needs replacing'}, {0}),
    ('nprotect', 'ST', 'connection', {0}, {0: 'offline', 1: 'online'}, {1}),
    ('nprotect', 'GV4', 'self-test', {0}, {0: 'failed', 1: 'passed'}, {1}),
    ('nprotect', 'GV6', 'replacement', {0}, {0: 'is due'}, set()),
    ('npsum', 'ST', 'sign-in', {0}, {0: 'expired, please renew it', 1: 'good'}, {1}),
]
