"""Mobile rows (M): source rows for React Native, Expo, Flutter, Android and iOS, and PWA rows in Chrome."""
import http.server
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import threading
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import shiplist  # noqa: E402

MANIFEST_OPEN = '<manifest xmlns:android="http://schemas.android.com/apk/res/android">'
BAD_FILES = {
    "package.json": '{"dependencies": {"react-native": "0.74.0", "@react-native-async-storage/async-storage": "1.0.0"}}',
    "App.js": """import AsyncStorage from '@react-native-async-storage/async-storage';
import { Linking, TextInput, TouchableOpacity, Image, Text, View, StyleSheet } from 'react-native';
AsyncStorage.setItem('token', jwt);
Linking.addEventListener('url', (e) => open(e.url));
fetch('http://api.example.com/data');
export default () => (
  <View>
    <TextInput />
    <TouchableOpacity style={styles.btn} onPress={() => go()}><Image source={logo} /></TouchableOpacity>
    <Text allowFontScaling={false}>Hi</Text>
  </View>
);
const styles = StyleSheet.create({ btn: { width: 30, height: 30 } });
""",
    "android/app/src/main/AndroidManifest.xml": MANIFEST_OPEN + """
<uses-permission android:name="android.permission.READ_SMS"/>
<uses-permission android:name="android.permission.CAMERA"/>
<application android:debuggable="true" android:allowBackup="true" android:usesCleartextTraffic="true">
<activity android:name=".Main" android:exported="true"><intent-filter>
<action android:name="android.intent.action.VIEW"/><category android:name="android.intent.category.BROWSABLE"/>
<data android:scheme="myapp"/></intent-filter></activity></application></manifest>""",
    "android/app/src/main/res/layout/main.xml": """<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android">
<ImageButton android:layout_width="30dp" android:layout_height="30dp" android:src="@drawable/x"/>
<TextView android:textSize="14dp"/></LinearLayout>""",
    "ios/App/Info.plist": """<plist><dict><key>NSAppTransportSecurity</key><dict><key>NSAllowsArbitraryLoads</key><true/></dict>
<key>CFBundleURLTypes</key><array><dict><key>CFBundleURLSchemes</key><array><string>myapp</string></array></dict></array></dict></plist>""",
    "tests/token.test.js": "AsyncStorage.setItem('token', 'x');",
}
GOOD_FILES = {
    "package.json": '{"dependencies": {"react-native": "0.74.0", "expo-secure-store": "13.0.0", "react-native-safe-area-context": "4"}}',
    "App.js": """import * as SecureStore from 'expo-secure-store';
import { SafeAreaView } from 'react-native-safe-area-context';
import { KeyboardAvoidingView, TextInput, TouchableOpacity, Image, Text, StyleSheet } from 'react-native';
SecureStore.setItemAsync('token', jwt);
fetch('https://api.example.com/data');
export default () => (
  <SafeAreaView>
    <KeyboardAvoidingView>
      <TextInput accessibilityLabel="Search" />
      <TouchableOpacity style={styles.btn} accessibilityLabel="Open" onPress={() => go()}><Image source={logo} /></TouchableOpacity>
      <Image source={hero} accessible={false} />
      <Text>Hi</Text>
    </KeyboardAvoidingView>
  </SafeAreaView>
);
const styles = StyleSheet.create({ btn: { width: 48, height: 48 } });
""",
    "android/app/src/main/AndroidManifest.xml": MANIFEST_OPEN + """
<uses-permission android:name="android.permission.INTERNET"/>
<application android:allowBackup="false">
<activity android:name=".Main" android:exported="true"><intent-filter>
<action android:name="android.intent.action.MAIN"/><category android:name="android.intent.category.LAUNCHER"/>
</intent-filter></activity></application></manifest>""",
    "android/app/src/main/res/layout/main.xml": """<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android">
<ImageButton android:layout_width="48dp" android:layout_height="48dp" android:contentDescription="Open"/>
<TextView android:textSize="14sp"/></LinearLayout>""",
    "ios/App/Info.plist": "<plist><dict><key>CFBundleName</key><string>App</string></dict></plist>",
}
FLUTTER_FILES = {
    "pubspec.yaml": "name: demo\ndependencies:\n  flutter:\n    sdk: flutter\n  shared_preferences: ^2.0.0\n",
    "lib/main.dart": """import 'package:flutter/material.dart';
void save(prefs, t) { prefs.setString('auth_token', t); }
Widget build(c) => MediaQuery(data: MediaQuery.of(c).copyWith(textScaleFactor: 1.0),
  child: Column(children: [IconButton(icon: Icon(Icons.add), onPressed: go), TextField()]));
""",
}
IOS_FILES = {
    "App.xcodeproj/project.pbxproj": "// !$*UTF8*$!\n",
    "App/Info.plist": "<plist><dict><key>NSAppTransportSecurity</key><dict><key>NSAllowsArbitraryLoads</key><true/></dict></dict></plist>",
    "App/Store.swift": 'UserDefaults.standard.set(token, forKey: "access_token")\n',
}


def build(files):
    root = tempfile.mkdtemp(prefix="shiplist-mobile-")
    for rel, text in files.items():
        path = os.path.join(root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
    return root


def rows(files):
    root = build(files)
    return {r[0]: r for r in shiplist.mobile_source_rows(root)}


class Source(unittest.TestCase):
    def test_the_faulty_app_is_caught_on_every_source_row(self):
        got = rows(BAD_FILES)
        expected = {"M1": "red", "M2": "orange", "M3": "orange", "M4": "red", "M5": "red", "M6": "orange",
                    "M7": "orange", "M8": "orange", "M9": "orange"}
        self.assertEqual({k: got[k][2] for k in expected}, expected, got)

    def test_evidence_names_the_thing_at_fault(self):
        got = rows(BAD_FILES)
        for key, word in (("M1", "AsyncStorage"), ("M2", "READ_SMS"), ("M3", "myapp"), ("M4", "cleartext"),
                          ("M5", "debuggable"), ("M6", "btn"), ("M7", "App.js"), ("M8", "allowFontScaling"),
                          ("M9", "TextInput")):
            self.assertIn(word, got[key][3], key)

    def test_a_careful_app_passes_every_source_row(self):
        got = rows(GOOD_FILES)
        self.assertEqual({k: v[2] for k, v in got.items()}, {"M%d" % i: "green" for i in range(1, 10)}, got)

    def test_nothing_is_tested_in_a_folder_with_no_mobile_code(self):
        got = rows({"README.md": "hello"})
        self.assertEqual({v[2] for v in got.values()}, {"na"})
        self.assertIn("No mobile app code", got["M1"][3])

    def test_flutter_source_is_read(self):
        got = rows(FLUTTER_FILES)
        self.assertEqual((got["M1"][2], got["M7"][2], got["M8"][2], got["M9"][2]), ("red", "orange", "orange", "orange"), got)
        self.assertIn("lib/main.dart", got["M1"][3])

    def test_native_ios_source_is_read(self):
        got = rows(IOS_FILES)
        self.assertEqual((got["M1"][2], got["M4"][2]), ("red", "red"), got)
        self.assertIn("UserDefaults", got["M1"][3])
        self.assertEqual(got["M5"][2], "na")

    def test_test_folders_do_not_count(self):
        files = dict(GOOD_FILES)
        files["tests/token.test.js"] = "AsyncStorage.setItem('token', 'x');"
        self.assertEqual(rows(files)["M1"][2], "green")

    def test_the_kinds_of_app_are_detected(self):
        self.assertEqual(shiplist.detect_mobile(build(BAD_FILES)), {"react-native", "android", "ios"})
        self.assertEqual(shiplist.detect_mobile(build(FLUTTER_FILES)), {"flutter"})
        self.assertEqual(shiplist.detect_mobile(build(IOS_FILES)), {"ios"})
        self.assertEqual(shiplist.detect_mobile(build({"app.json": '{"expo": {"name": "x"}}',
                                                       "package.json": '{"dependencies": {"expo": "51"}}'})), {"expo", "react-native"})
        self.assertEqual(shiplist.detect_mobile(build({"README.md": "x"})), set())

    def test_the_rows_that_need_a_person_are_never_green(self):
        for key in ("M14", "M15", "M16"):
            row = [r for r in shiplist.mobile_human_rows() if r[0] == key][0]
            self.assertEqual(row[2], "human")


PNG = bytes.fromhex("89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c4890000000d49444154789c6360000002000001e221bc330000000049454e44ae426082")
GOOD_PWA = """<!doctype html><html lang="en"><meta charset="utf-8"><title>App</title>
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#ffffff"><link rel="manifest" href="/manifest.json">
<link rel="apple-touch-icon" href="/icon-192.png">
<style>body{font:16px sans-serif;margin:0;padding:12px}button,a{min-height:48px;min-width:48px;display:inline-block;padding:12px;box-sizing:border-box}
input{font-size:16px;min-height:48px;box-sizing:border-box}</style>
<h1>App</h1><button>Go</button><a href="#x">Link</a><input type="email" aria-label="Email">
<script>navigator.serviceWorker && navigator.serviceWorker.register("/sw.js");</script>"""
BAD_PWA = """<!doctype html><html lang="en"><meta charset="utf-8"><title>App</title>
<meta name="viewport" content="width=1024">
<style>body{font:16px sans-serif;margin:0;padding:12px}button{width:30px;height:30px;padding:0}
input{font-size:12px}</style>
<h1>App</h1><button>Go</button><input type="text" aria-label="Email">"""
MANIFEST = '{"name":"App","short_name":"App","start_url":"/","display":"standalone","icons":[' \
           '{"src":"/icon-192.png","sizes":"192x192","type":"image/png"},' \
           '{"src":"/icon-512.png","sizes":"512x512","type":"image/png","purpose":"any maskable"}]}'
SW = """self.addEventListener('install', e => { e.waitUntil(caches.open('v1').then(c => c.addAll(['/']))); self.skipWaiting(); });
self.addEventListener('activate', e => e.waitUntil(clients.claim()));
self.addEventListener('fetch', e => e.respondWith(caches.match(e.request).then(r => r || fetch(e.request))));"""


class Pwa(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        path = self.path.split("?")[0]
        table = {"/good": (GOOD_PWA, "text/html"), "/": (GOOD_PWA, "text/html"), "/bad": (BAD_PWA, "text/html"),
                 "/manifest.json": (MANIFEST, "application/manifest+json"), "/sw.js": (SW, "text/javascript"),
                 "/icon-192.png": (PNG, "image/png"), "/icon-512.png": (PNG, "image/png"),
                 "/strict": (GOOD_PWA, "text/html"),
                 "/strict-gone": (GOOD_PWA.replace("/manifest.json", "/gone.json"), "text/html")}
        if path not in table:
            self.send_response(404)
            self.end_headers()
            return
        body, kind = table[path]
        body = body.encode() if isinstance(body, str) else body
        self.send_response(200)
        self.send_header("Content-Type", kind + ("; charset=utf-8" if kind.startswith("text") else ""))
        if path.startswith("/strict"):  # a hardened site: the page itself may not fetch anything
            self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; manifest-src 'self'; img-src 'self'")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass


@unittest.skipUnless(shiplist.find_chrome(), "Chrome is not installed")
class Web(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Pwa)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = "http://127.0.0.1:%d" % cls.server.server_port
        browser = shiplist.Browser()
        browser.start()
        try:
            cls.good = {r[0]: r for r in shiplist.mobile_web_rows(browser, cls.base + "/")}
            browser.close()
            browser = shiplist.Browser()
            browser.start()
            cls.bad = {r[0]: r for r in shiplist.mobile_web_rows(browser, cls.base + "/bad")}
            browser.close()
            browser = shiplist.Browser()
            browser.start()
            cls.strict = {r[0]: r for r in shiplist.mobile_web_rows(browser, cls.base + "/strict")}
            browser.close()
            browser = shiplist.Browser()
            browser.start()
            cls.gone = {r[0]: r for r in shiplist.mobile_web_rows(browser, cls.base + "/strict-gone")}
        finally:
            browser.close()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def test_an_installable_offline_phone_ready_app_passes(self):
        self.assertEqual({k: v[2] for k, v in self.good.items()}, {"M10": "green", "M11": "green", "M12": "green", "M13": "green"}, self.good)

    def test_a_site_whose_policy_blocks_page_fetches_still_has_its_manifest_read(self):
        """Chrome loads the manifest for the page, so a strict policy must not make it look missing."""
        self.assertEqual(self.strict["M10"][2], "green", self.strict["M10"])

    def test_a_manifest_that_is_really_missing_is_still_reported_under_a_strict_policy(self):
        self.assertEqual(self.gone["M10"][2], "red", self.gone["M10"])
        self.assertIn("could not be read", self.gone["M10"][3])

    def test_a_plain_page_is_caught_on_every_web_row(self):
        self.assertEqual({k: v[2] for k, v in self.bad.items()},
                         {"M10": "orange", "M11": "orange", "M12": "orange", "M13": "orange"}, self.bad)

    def test_a_local_file_page_does_not_crash_the_probe(self):
        path = pathlib.Path(tempfile.mkdtemp(prefix="shiplist-file-")) / "index.html"
        path.write_text("<!doctype html><title>x</title><h1>x</h1>", encoding="utf-8")
        browser = shiplist.Browser()
        browser.start()
        try:
            got = {r[0]: r for r in shiplist.mobile_web_rows(browser, path.as_uri())}
        finally:
            browser.close()
        self.assertEqual(sorted(got, key=lambda k: int(k[1:])), ["M10", "M11", "M12", "M13"])
        self.assertEqual(got["M11"][2], "orange")

    def test_evidence_names_what_is_missing(self):
        self.assertIn("manifest", self.bad["M10"][3])
        self.assertIn("service worker", self.bad["M11"][3].lower())
        self.assertIn("viewport", self.bad["M12"][3])
        self.assertIn("theme-color", self.bad["M12"][3])
        self.assertIn("button", self.bad["M13"][3])
        self.assertIn("16px", self.bad["M13"][3])


class Command(unittest.TestCase):
    def test_run_mobile_reads_the_project_and_prints_its_own_table(self):
        root = build(BAD_FILES)
        done = subprocess.run([sys.executable, str(ROOT / "shiplist.py"), "run", root, "--mobile", "--no-osv"],
                              capture_output=True, text=True, timeout=300)
        self.assertIn("## Mobile (optional)", done.stdout)
        self.assertEqual(len(re.findall(r"(?m)^\| M\d+ \|", done.stdout)), 12, done.stdout)
        self.assertIn("need --url", done.stdout)  # the PWA rows say what they need
        self.assertEqual(done.returncode, 1)

    def test_mobile_is_off_unless_asked_for(self):
        self.assertFalse(shiplist.build_parser().parse_args(["run"]).mobile)
        self.assertTrue(shiplist.build_parser().parse_args(["ui", "http://x", "--mobile"]).mobile)


class Written(unittest.TestCase):
    def test_the_ui_page_lists_every_mobile_row_by_the_name_the_tool_uses(self):
        tool = (ROOT / "shiplist.py").read_text(encoding="utf-8")
        listed = (ROOT / "UI.md").read_text(encoding="utf-8")
        statuses = {"red", "orange", "green", "na", "untested", "human"}
        pairs = [(a or c_, b or d) for a, b, c_, d in re.findall(r'"(M\d+)", "([^"]+)"|"(M\d+)": "([^"]+)"', tool)]
        names = {key: name for key, name in pairs if name not in statuses}
        self.assertEqual(sorted(names, key=lambda k: int(k[1:])), ["M%d" % i for i in range(1, 17)])
        for key, name in names.items():
            self.assertRegex(listed, r"(?m)^\| %s \| %s \|" % (key, re.escape(name)))


if __name__ == "__main__":
    unittest.main()
