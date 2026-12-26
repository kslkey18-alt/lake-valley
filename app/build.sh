#!/bin/sh
# Builds the installable package from the page and the small Android shell. No Android Studio needed: aapt, javac, dx, zipalign, apksigner.
set -e; unset JAVA_TOOL_OPTIONS; cd "$(dirname "$0")"; J=/usr/lib/android-sdk/platforms/android-23/android.jar; O=/home/user/apk; mkdir -p $O/gen $O/cls $O/stub $O/assets/www $O/out
cp ../play.html $O/assets/www/index.html; for f in style.css title.woff2 poster.jpg; do cp ../$f $O/assets/www/; done; cp -r ../js ../data ../licenses $O/assets/www/
# the Vulkan renderer: its scene tables, shaders and the library for the phone's processor (native/android.sh builds that one)
cp ../build/shaders.bin $O/assets/www/data/; sed -i 's|<script src="js/main.js">|<script src="js/native.js"></script>\n&|' $O/assets/www/index.html; grep -q 'js/native.js' $O/assets/www/index.html
sh ../native/android.sh >/dev/null 2>&1; mkdir -p $O/lib/arm64-v8a; cp ../build/arm/lib/arm64-v8a/libvalley.so $O/lib/arm64-v8a/
# the signing key and its password stay on this machine (signing/ is not in the repository); without them a new pair is made, and phones then want the old app removed first
mkdir -p signing; [ -f signing/pass ] || (umask 077; head -c 18 /dev/urandom | base64 > signing/pass)
[ -f signing/valley.jks ] || { keytool -genkeypair -keystore signing/valley.jks -storepass "$(cat signing/pass)" -keypass "$(cat signing/pass)" -alias valley -keyalg RSA -keysize 2048 -validity 10950 -dname "CN=Lake Valley" >/dev/null 2>&1; }
aapt package -f -m -M AndroidManifest.xml -S res -I $J -J $O/gen -F $O/out/base.apk -A $O/assets -0 webp -0 jpg -0 png -0 woff2 >/dev/null
javac -nowarn -source 8 -target 8 -bootclasspath $J -d $O/stub $(find stubs -name '*.java') 2>/dev/null
javac -Xlint:-options -source 8 -target 8 -bootclasspath $J -classpath $O/stub -d $O/cls $(find src $O/gen -name '*.java')
dalvik-exchange --dex --min-sdk-version=24 --output=$O/out/classes.dex $O/cls
python3 patch.py $O/out/base.apk $O/out/un.apk; cd $O/out; zip -q -j un.apk classes.dex; [ -d ../lib ] && (cd .. && zip -q -r -0 out/un.apk lib) || true
python3 $OLDPWD/align.py un.apk al.apk
cd - >/dev/null; apksigner sign --ks signing/valley.jks --ks-pass file:signing/pass --ks-key-alias valley --min-sdk-version 24 --out $O/out/valley.apk $O/out/al.apk
apksigner verify --min-sdk-version 24 --verbose $O/out/valley.apk | head -6; aapt dump badging $O/out/valley.apk | grep -v "^application-label-\|densities\|locales" | head -20; ls -la $O/out/valley.apk
