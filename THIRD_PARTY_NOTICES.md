# Third-party notices (Nest Protect plugin)

This plugin's own code is MIT licensed (see LICENSE.md).

Libraries installed from PyPI when the plugin is installed (see requirements.txt). They are separate packages,
their code is not copied into this plugin, and each ships with its own license file:
   - requests (Apache License 2.0) https://github.com/psf/requests
   - certifi (Mozilla Public License 2.0, see the package's own license file) https://github.com/certifi/python-certifi

Reference projects: while this plugin was being developed, the following public projects were read to
understand how the Nest web sign-in and the Nest Protect data work. No files or code from any of them are
included in this plugin.
   - gboudreau/nest-api (LGPL-3.0) https://github.com/gboudreau/nest-api
     Read only, to see how the Nest website sign-in works; nothing was copied.
   - iMicknl/ha-nest-protect (MIT) https://github.com/iMicknl/ha-nest-protect

This plugin is an independent work. It is not made, endorsed or supported by Google or Nest. The sign-in it uses
is unofficial, can stop working at any time, and may be against the terms of your Google account: see the
warnings in README.md. It never sends a command to a Nest Protect and is not a replacement for your alarms.
