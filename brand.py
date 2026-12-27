#!/usr/bin/env python3
"""Zalith Launcher 2 kaynak ağacını Billur Launcher'a çevirir.

Kullanım: python3 brand.py <zalith-kaynak-klasörü>
Her değişiklik tam metin eşleşmesiyle yapılır; bulunamazsa hata verip durur.
"""
import pathlib
import shutil
import sys

LABEL = "Unofficial Modified Version"
HERE = pathlib.Path(__file__).resolve().parent
ROOT = pathlib.Path(sys.argv[1]).resolve()
APP = ROOT / "ZalithLauncher"
MAIN = APP / "src/main"
RES = MAIN / "res"
JAVA = MAIN / "java/com/movtery/zalithlauncher"


def replace(path, old, new):
    text = path.read_text(encoding="utf-8")
    count = text.count(old)
    if count != 1:
        sys.exit(f"HATA: {path} içinde beklenen metin {count} kez bulundu:\n{old}")
    path.write_text(text.replace(old, new), encoding="utf-8")


def set_property(path, key, value):
    lines = path.read_text(encoding="utf-8").split("\n")
    hits = [i for i, line in enumerate(lines) if line.startswith(key + "=")]
    if len(hits) != 1:
        sys.exit(f"HATA: {path} içinde {key} bulunamadı")
    lines[hits[0]] = f"{key}={value}"
    path.write_text("\n".join(lines), encoding="utf-8")


# 1) Ad (lisans: "ZalithLauncher" veya "ZL" içeren ad kullanılamaz)
props = APP / "gradle.properties"
set_property(props, "launcher_name", "BillurLauncher")
set_property(props, "launcher_app_name", "Billur Launcher")
set_property(props, "launcher_short_name", "Billur")
set_property(props, "url_home", "https://github.com/Talhastone")

# 2) Ayrı uygulama kimliği + kendi imzamız olmadan derlenebilen hızlı (release) sürüm
gradle = APP / "build.gradle.kts"
replace(gradle,
        'applicationId = zalithPackageName\n        applicationIdSuffix = ".v2"',
        'applicationId = "com.talhastone.billur"')
replace(gradle,
        'signingConfig = signingConfigs.getByName("releaseBuild")',
        'signingConfig = signingConfigs.getByName("debugBuild")')

# 3) Ana ekranda ve karşılama ekranında "resmi olmayan sürüm" yazısı (lisans şartı)
replace(JAVA / "ui/screens/main/MainScreen.kt",
        """                    if (festivals.isEmpty()) {
                        Text(
                            text = BuildKeys.LAUNCHER_IDENTIFIER,
                            style = style,
                            softWrap = softWarp,
                            maxLines = maxLines
                        )
                    } else {
                        FestivalTitleText(
                            festivals = festivals,
                            style = style,
                            maxLines = maxLines
                        )
                    }
""",
        f"""                    Text(
                        text = "Billur Launcher · {LABEL}",
                        style = style,
                        softWrap = softWarp,
                        maxLines = maxLines
                    )
""")
replace(JAVA / "ui/screens/splash/WelcomeScreen.kt",
        "text = BuildKeys.LAUNCHER_NAME,\n            style = if (compact) {",
        f'text = "${{BuildKeys.LAUNCHER_NAME}}\\n{LABEL}",\n            style = if (compact) {{')

# 4) Yumuşak mavi varsayılan tema
replace(JAVA / "setting/LauncherSettings.kt",
        """        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) ColorThemeType.DYNAMIC
        else ColorThemeType.EMBERMIRE
""",
        "        ColorThemeType.GLACIER\n")

# 5) Üst projenin güncellemelerini sorma (resmi Zalith'i indirtmesin)
replace(JAVA / "viewmodel/LauncherUpgradeViewModel.kt",
        "private suspend fun fetchRemoteData(): RemoteData? {\n",
        "private suspend fun fetchRemoteData(): RemoteData? {\n"
        "        if (BuildConfig.VERSION_CODE > 0) return null // Billur: güncelleme sorulmaz\n")

# 6) İkonlar
NS = 'xmlns:android="http://schemas.android.com/apk/res/android"'
TOP = "M256,96L398,176L256,256L114,176Z"
LEFT = "M114,176L256,256V420L114,340Z"
RIGHT = "M398,176L256,256V420L398,340Z"


def cube(fills, stroke):
    paths = "".join(
        f'    <path android:pathData="{d}" android:fillColor="{fill}" android:strokeColor="#FFFFFFFF"\n'
        f'        android:strokeWidth="{stroke}" android:strokeLineJoin="round" />\n'
        for d, fill in zip((TOP, LEFT, RIGHT), fills))
    return (f'<?xml version="1.0" encoding="utf-8"?>\n<vector {NS}\n'
            '    android:width="108dp" android:height="108dp"\n'
            '    android:viewportWidth="108" android:viewportHeight="108">\n'
            '  <group android:scaleX="0.17" android:scaleY="0.17"\n'
            '      android:translateX="10.48" android:translateY="10.14">\n'
            f'{paths}  </group>\n</vector>\n')


def write(rel, content):
    (RES / rel).write_text(content, encoding="utf-8")


write("drawable/ic_launcher_foreground.xml", cube(("#BFFFFFFF", "#47FFFFFF", "#1FFFFFFF"), 10))
write("drawable/ic_launcher_monochrome.xml", cube(("#00FFFFFF",) * 3, 16))

GRADIENT = ('android:type="linear" android:startColor="#FF8FF0D2" '
            'android:centerColor="#FF7F9CFF" android:endColor="#FFB45CFF"')
write("drawable/billur_icon_bg.xml",
      f'<?xml version="1.0" encoding="utf-8"?>\n<vector {NS}\n'
      '    xmlns:aapt="http://schemas.android.com/aapt"\n'
      '    android:width="108dp" android:height="108dp"\n'
      '    android:viewportWidth="108" android:viewportHeight="108">\n'
      '  <path android:pathData="M0,0H108V108H0Z">\n'
      '    <aapt:attr name="android:fillColor">\n'
      f'      <gradient {GRADIENT}\n'
      '          android:startX="0" android:startY="0" android:endX="108" android:endY="108" />\n'
      '    </aapt:attr>\n  </path>\n</vector>\n')

for name in ("ic_launcher.xml", "ic_launcher_round.xml"):
    replace(RES / "mipmap-anydpi-v26" / name, "@color/ic_launcher_background", "@drawable/billur_icon_bg")

# Eski (Zalith logolu) bitmap ikonlar; minSdk 26 olduğu için hiç kullanılmıyorlar
for old in RES.glob("mipmap-*dpi/ic_launcher*.webp"):
    old.unlink()

write("drawable/splash_launcher.xml",
      f'<?xml version="1.0" encoding="utf-8"?>\n<layer-list {NS}>\n'
      '  <item android:width="160dp" android:height="160dp" android:gravity="center">\n'
      '    <shape android:shape="oval">\n'
      f'      <gradient {GRADIENT} android:angle="315" />\n'
      '    </shape>\n  </item>\n'
      '  <item android:drawable="@drawable/ic_launcher_foreground"\n'
      '      android:width="220dp" android:height="220dp" android:gravity="center" />\n'
      '</layer-list>\n')

shutil.copyfile(HERE / "assets/img_launcher.png", RES / "drawable/img_launcher.png")
print("Billur markalaması uygulandı.")
