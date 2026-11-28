# deploy: the chat path's image and launcher

What is here:

- `Dockerfile` (+ `Dockerfile.dockerignore`): the MCP server (`scat-mcp`) as a read-only image. Unprivileged
  by default; the launcher sets the host's uid and gid at run time (`--user`), so the image carries no uid; writes only to `/tmp` (tmpfs) and the mounted `/vault`.
- `scatlab.sh`: the launcher logic, verbs `start`, `stop`, `status`, `copy-key`, `copy-address`, `change-vault`, `reset-key` (verbs only, never a
  value as an argument). Start shows once per Mac that SCATLAB lives in the menu bar, checks the container runtime (Docker Desktop, or Colima), and
  Tailscale, asks "Serve <vault>?" at every start ("Use it" or "Choose another"; with no remembered vault it goes straight to the folder chooser),
  refuses a vault macOS hides from the container (Documents, Desktop, Downloads, iCloud) and offers a
  copy to `~/SCAT/vault`, uses the published image of its package version (`ghcr.io/dynamicalsystemsgroup/scat-tools`), or builds one once when none is published, uses the session key in the login keychain, or makes one and keeps it there only when there is none (`key_ensure`: an item that is present and non-empty is adopted, so a new build serves the key the chats already hold), runs the container on `127.0.0.1`, opens the
  Funnel link, and keeps the Mac awake. It keeps `ui` in its state folder (state, vault, address, then a problem line; never the key),
  written by a rename, for the app to show. `copy-key` is the one path of the session key to the clipboard; `copy-address` copies the address; `change-vault` is stop, then start with the vault chooser (the key is kept, so the chats stay connected); `reset-key` makes a new key, restarts the running server with it, and says that every connected chat needs the new one.
  Stop (also on quit or any failure) turns it all off and clears the clipboard if it still holds the key; the key stays in the keychain until `reset-key`. Retiring the earlier app (`retire-old.sh`) removes the earlier app's item.
- `scatlab.applescript`, `build-app.sh`: a menu-bar app (AppleScriptObjC, no window). Its title is a coloured dot (grey starting or stopped, green running,
  red a problem); its menu shows State, Vault and Address, a "Problem:" line only in a problem, then Copy address, Copy key, Reset key, Change vault and Stop. A problem raises one alert. Stop in the menu runs the launcher's stop and shows its result in one alert, then quits; if the stop cannot be confirmed the alert says so, the dot stays red and the app stays, so Stop can be chosen again. Quitting any other way (Cmd-Q, the system) runs the stop silently, once. It reads `ui` while it idles and calls the launcher's verbs. `deploy/build-app.sh [output folder]` writes `SCATLAB.app`
  (default `deploy/build`) with the launcher and the server source inside, sets `LSUIElement` (no Dock icon) and signs it ad hoc (no certificate). The built app is not committed.

Settings for tests (a double-clicked app has none of them): `SCATLAB_VAULT` names the vault and skips the "Serve <vault>?" question; it works only with `SCATLAB_UI=plain`, which the app never sets, so the app always asks. The app reads `SCATLAB_LAUNCHER` (another launcher to call),
`SCATLAB_HOME` (the state folder) and `SCATLAB_APPLET_LOG` (a file that receives its menu lines).

`tests/deploy` runs the script with replacements for docker, colima, tailscale, openssl, security, osascript, curl, pbcopy and
caffeinate (environment overrides `SCATLAB_*`; `SCATLAB_UI=plain` replaces dialogs with text and
`SCATLAB_A_<KEY>` answers). It checks order, flags, refusals, teardown, that Stop keeps the key, that a start reuses or adopts the item that is there, that Reset key replaces it, and that the session key is in no argument and no file.
The AppleScript compile test is skipped where `osacompile` is absent.

The macOS-only tools sit behind the launcher's own functions or in the app: `security` (the session key) is called only from the `key_*` functions of
`scatlab.sh` (`SCATLAB_SECURITY` replaces the program). `plutil` and `codesign` are used only in `build-app.sh`, and AppleScriptObjC
(the menu-bar item) only in `scatlab.applescript`. The tests do not run the real versions of these tools or of Tailscale; check the built app by hand on a Mac.
