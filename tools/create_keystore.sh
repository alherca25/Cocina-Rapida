#!/bin/bash
# Crea (una sola vez) la clave con la que se firman los APK «release» de una app.
#
# Uso (desde WSL):  bash "/mnt/c/Disco D/GitHub/Cocina-Rapida/tools/create_keystore.sh" client
#
# IMPORTANTE: Android sólo instala una actualización si está firmada con la MISMA clave
# que la app instalada. Si pierdes la clave o su contraseña, los usuarios tendrán que
# desinstalar la app para instalar versiones nuevas. Guarda la copia de seguridad.
#
# Deja:
#   <repo>/claves/<app>.jks   la clave (válida 30 años)
#   <repo>/claves/<app>.env   alias y contraseña para wsl_build.sh
# claves/ está excluida en .gitignore. La copia de seguridad la haces tú, fuera del PC.
set -e
export LC_ALL=C.UTF-8  # Java necesita UTF-8 para abrir rutas con ñ o tildes
APP="${1:?Uso: create_keystore.sh client|manager}"
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DIR="$REPO/claves"
KS="$DIR/$APP.jks"
ENV="$DIR/$APP.env"
ALIAS="cocinarapida-$APP"

if [ -f "$KS" ]; then
  echo "Ya existe $KS. No se sobrescribe (cambiar la clave rompería las actualizaciones)." >&2
  exit 1
fi
command -v keytool >/dev/null || { echo "Falta keytool: sudo apt install -y openjdk-17-jdk" >&2; exit 1; }

grep -q "^/claves/" "$REPO/.gitignore" || { echo "/claves/ no está excluida en .gitignore: no se crea la clave." >&2; exit 1; }
mkdir -p "$DIR"
chmod 700 "$DIR"
while true; do
  read -r -s -p "Contraseña para la clave (mínimo 6 caracteres): " PW; echo
  read -r -s -p "Repítela: " PW2; echo
  [ "$PW" = "$PW2" ] && [ ${#PW} -ge 6 ] && [[ "$PW" != *"'"* ]] && break
  echo "No coinciden, es demasiado corta o lleva comillas simples ('). Otra vez."
done

keytool -genkeypair -keystore "$KS" -storetype PKCS12 -alias "$ALIAS" \
  -keyalg RSA -keysize 4096 -validity 10950 \
  -storepass "$PW" -keypass "$PW" -dname "CN=Cocina Rapida, O=alherca25, C=ES"

umask 077
cat > "$ENV" <<EOF
P4A_RELEASE_KEYSTORE='$KS'
P4A_RELEASE_KEYALIAS='$ALIAS'
P4A_RELEASE_KEYSTORE_PASSWD='$PW'
P4A_RELEASE_KEYALIAS_PASSWD='$PW'
EOF
chmod 600 "$KS" "$ENV"
unset PW PW2

echo "Clave creada: $KS"
echo "Copia $APP.jks y $APP.env a un sitio seguro fuera de este PC (USB, gestor de contraseñas...). No los subas a GitHub."
