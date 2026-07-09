# LambdaTest MITM Demo App

A deliberately minimal Android app to prove out HTTPS traffic interception and
response **mocking** on LambdaTest real devices — without modifying app logic.

The app fetches a JSON endpoint you control, reads the `subscription` field,
and shows it as a big color-coded banner. When mitmproxy rewrites the response
in flight (`free` → `premium`), the banner turns green **on the cloud device**,
with zero change to the app.

## The one thing that matters: `network_security_config.xml`

Since Android 7 (API 24), apps trust only **system** CAs by default. mitmproxy
installs a **user** CA, so by default your interception silently fails at the
TLS handshake. This app's `res/xml/network_security_config.xml` adds
`<certificates src="user" />`, which is the switch that lets mitmproxy work.

- **Keep** the `user` line → mitmproxy can decrypt/rewrite (success demo).
- **Delete** the `user` line, rebuild → handshake fails (this is what a real,
  hardened customer app does — great for demonstrating the failure mode too).

This is the crux of the whole POC: the "no APK modification" goal collides with
CA trust. Building the test app yourself lets you demonstrate both sides cleanly.

## Build

Open in Android Studio and Run, or from the CLI on your Mac:

```bash
# first time, if no gradle wrapper jar is present:
gradle wrapper        # (needs a local Gradle) — or just open in Android Studio

./gradlew assembleDebug
# APK -> app/build/outputs/apk/debug/app-debug.apk
```

Upload the APK to LambdaTest:

```bash
curl -u "USER:ACCESSKEY" -X POST \
  "https://manual-api.lambdatest.com/app/upload/realDevice" \
  -F "appFile=@app/build/outputs/apk/debug/app-debug.apk" -F "name=mitm-demo"
# -> returns lt://APP...  (use as the "app" capability)
```

## Set your endpoint

1. Create a mock returning `{"subscription":"free","message":"hello"}`
   (mocky.io, beeceptor, or a local server exposed via LambdaTest Tunnel).
2. Put that URL in the app's text field (or change `defaultUrl` in
   `MainActivity.kt`).

## Phase 1 — native capture (no mocking yet)

Run an Appium session with `network: true` + `networkLogsOptions.captureContent`.
Drive the app, then pull the HAR. Confirms LT already decrypts your app's HTTPS.

## Phase 2 — modify + forward via Tunnel + mitmproxy

```bash
# terminal 1
mitmdump -s rewrite.py --listen-port 8080

# terminal 2
./LT --user USER --key ACCESSKEY --tunnelName mitmtest \
     --proxy-host 127.0.0.1 --proxy-port 8080 \
     --allowHosts "your.api.host"
```

Run the Appium session with `tunnel: true`, `tunnelName: "mitmtest"`. Tap
"Fetch". If the banner shows **PREMIUM**, the full modify-and-forward chain
works end to end.

If it fails at TLS: the device doesn't trust mitmproxy's CA. Confirm the path
first with a plain-HTTP endpoint, then take the "custom CA trust on real
devices" question to LambdaTest product/solutions engineering.

## Mock server (included)

Two ready-to-run options are bundled:

**Python (zero deps, recommended to start):**
```bash
python3 mock_server.py        # http://<your-mac-ip>:5000/status
```
Start here over plain HTTP to prove the tunnel + mitmproxy path with no TLS in
the way. Point the app at http://localhost.lambdatest.com:5000/status
(or your Mac's private IP). Set the tunnel's --allowHosts to match.

**Node (json-server):**
```bash
npx json-server --watch db.json --port 5000   # http://localhost:5000/status
```

Once the HTTP path works end to end, switch the app to an HTTPS mock
(mocky.io / beeceptor) to prove the encrypted path and surface the CA-trust
question -- the one that actually matters for the prospect.
