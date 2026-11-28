"""Gera o APK Android (TWA) do Assinador via serviço do PWABuilder.

Uso:  python apk.py 1.0.1 2     (versão visível, número inteiro crescente)
Na primeira vez cria a chave em android/; depois reaproveita android/signing.keystore
e a senha em .keypass.tmp. Tudo isso fica fora do git. GUARDE os dois arquivos:
sem eles não dá para lançar atualizações do mesmo app.
Obs.: só é preciso gerar APK novo se mudar nome, ícone ou cores. Mudanças no
app em si (assinador.html) chegam sozinhas pelo site.
"""
import base64, json, pathlib, sys, urllib.request, zipfile, io

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "android"
KEY = OUT / "signing.keystore"
VERSION = sys.argv[1] if len(sys.argv) > 1 else "1.0.0"
CODE = int(sys.argv[2]) if len(sys.argv) > 2 else 1
SITE = "https://bcalheon.github.io/assinador-pdf/"
HOST = "bcalheon.github.io"
PKG = "io.github.bcalheon.assinadorpdf"


def main():
    OUT.mkdir(exist_ok=True)
    pw = (ROOT / ".keypass.tmp").read_text().strip()
    opts = {
        "appVersion": VERSION, "appVersionCode": CODE,
        "backgroundColor": "#eef0f4", "themeColor": "#1d2f8f", "themeColorDark": "#12151d",
        "navigationColor": "#1d2f8f", "navigationColorDark": "#12151d",
        "navigationDividerColor": "#1d2f8f", "navigationDividerColorDark": "#12151d",
        "display": "standalone", "orientation": "default",
        "enableNotifications": False, "enableSiteSettingsShortcut": True,
        "fallbackType": "customtabs", "features": {}, "isChromeOSOnly": False, "isMetaQuest": False,
        "host": HOST, "fullScopeUrl": SITE, "startUrl": "/assinador-pdf/",
        "webManifestUrl": SITE + "manifest.webmanifest",
        "iconUrl": SITE + "icons/icon-512.png", "maskableIconUrl": SITE + "icons/maskable-512.png",
        "monochromeIconUrl": None,
        "launcherName": "Assinador", "name": "Assinador de PDF", "packageId": PKG,
        "shortcuts": [], "splashScreenFadeOutDuration": 300, "minSdkVersion": 24,
        "includeSourceCode": False, "additionalTrustedOrigins": [], "pwaUrl": SITE,
        "signingMode": "mine" if KEY.exists() else "new",
        "signing": {"file": ("data:application/octet-stream;base64," + base64.b64encode(KEY.read_bytes()).decode()) if KEY.exists() else None,
                    "alias": "assinador", "fullName": "Assinador de PDF",
                    "organization": "Assinador de PDF", "organizationalUnit": "App",
                    "countryCode": "BR", "keyPassword": pw, "storePassword": pw},
    }
    req = urllib.request.Request(
        "https://pwabuilder-cloudapk.azurewebsites.net/generateAppPackage",
        data=json.dumps(opts).encode(), headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            data = r.read()
    except urllib.error.HTTPError as e:
        print("ERRO", e.code, e.read().decode(errors="replace")[:2000]); sys.exit(1)
    (OUT / "assinador-android.zip").write_bytes(data)
    z = zipfile.ZipFile(io.BytesIO(data)); z.extractall(OUT)
    print("\n".join(z.namelist()))


if __name__ == "__main__":
    main()
