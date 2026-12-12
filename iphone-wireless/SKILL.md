---
name: iphone-wireless
description: "Default workflow for wireless real-iPhone automation using WebDriverAgent over Wi-Fi, local Appium, and wdio-mcp. Use for physical iPhone tasks unless the user explicitly asks for USB iphone_use or its live sidebar preview."
---

# iPhone Wireless

Use Wi-Fi by default. Use USB-only `iphone_use` only on explicit request for that tool, a wired workflow or its live sidebar preview.

## Preflight

1. Read `~/.config/personal-skills/profiles/iphone-wireless/SKILL.md` once at the start of the task if it exists for this Mac's device settings and local preferences.
2. Run `~/.local/bin/iphone-wireless start` before every automation task. Use `~/.local/bin/iphone-wireless status` only for a read-only status check.
   The launcher reuses or starts WDA and Appium on Wi-Fi, detects the device URL and sets the server defaults.

## `wdio-mcp` workflow

1. **Start session.** Pass only the flat primitive fields from `session_args` to `start_session` (`platform: "ios"`, `deviceName`, `platformVersion`, `udid`, `noReset: true`, `autoAcceptAlerts: false`). Omit nested `capabilities` and `appiumConfig`.
   **Never combine `appium:usePreinstalledWDA` with `appium:webDriverAgentUrl`**, including server defaults. The launcher sets the URL. Omit `appium:usePreinstalledWDA` to protect the installed runner.
2. **Observe and act:**
   - Call `snapshot` to read the accessibility tree and element refs (`[ref=eN]`).
   - Act using refs (`click_element`, `set_value`, `perform_actions`, `scroll`, or `enable_tools` for mobile-specific tools like `tap_element`, `swipe`, `list_apps`, `get_app_state`, `hide_keyboard`).
   - Call `get_screenshot` whenever visual verification is needed or the accessibility tree is missing/ambiguous.
3. **Direct WDA fast paths (`~/.local/bin/iphone-wireless`) for accessibility stalls or multi-hop UI:**
   - `iphone-wireless screenshot --out <path>` captures WDA `/screenshot` directly as a PNG without querying the app's accessibility tree.
   - `iphone-wireless tap --x <px> --y <py> --from-image-size <WxH>` reuses the active WDA session, anchors `defaultActiveApplication` to `com.apple.springboard`, and sends a scaled viewport tap without stalling on frozen pickers (restoring `"auto"` afterward).
   - `iphone-wireless open-url --url <url> [--bundle-id <id>]` and `iphone-wireless activate --bundle-id <id>` navigate URLs or foreground apps directly in one call.
   - `iphone-wireless save-url-to-photos --url <url>` opens an image URL in Safari, long-presses, and clicks `Save to Photos` / `存储到“照片”` in one shot.
4. **Close cleanly:**
   - Call `close_session` with `{"detach": false}` when finished so the Appium session ends cleanly while WDA stays ready for the next task.

## Security and human boundaries

- Always keep `autoAcceptAlerts: false` so system or app permission prompts on a daily phone are never accepted automatically.
- Hand off to the user whenever device unlock, passcode, Face ID / Touch ID, passwords, or payment confirmation is required.
- WDA listens on the local Wi-Fi network without built-in authentication. Only run `iphone-wireless start` on trusted private networks, and run `~/.local/bin/iphone-wireless stop` when finished on shared networks or when requested.
