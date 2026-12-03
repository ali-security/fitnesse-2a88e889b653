# Sourced from .travis.yml before_install. When SEAL_JDK_URL is set, install
# that JDK tarball and make it the active JDK for the build.
if [ -n "${SEAL_JDK_URL:-}" ]; then
  image_java_home="${JAVA_HOME:-}"
  seal_jdk_dir="$HOME/seal-jdk"
  rm -rf "$seal_jdk_dir"
  mkdir -p "$seal_jdk_dir"
  curl -fsSL "$SEAL_JDK_URL" | tar -xz -C "$seal_jdk_dir"
  # Tarball layouts differ (AdoptOpenJDK 9 entries start with "./"), so locate javac.
  seal_javac="$(find "$seal_jdk_dir" -path '*/bin/javac' -type f | head -n 1)"
  export JAVA_HOME="$(dirname "$(dirname "$seal_javac")")"
  export PATH="$JAVA_HOME/bin:$PATH"
  # The JDK 9.0.4 tarball ships a 2018 cacerts that fails PKIX against today's
  # services.gradle.org / Maven Central certificates; use the image's trust store.
  if [ -f "$JAVA_HOME/lib/security/cacerts" ] && [ ! -d "$JAVA_HOME/jre" ]; then
    for c in /etc/ssl/certs/java/cacerts "$image_java_home/lib/security/cacerts" "$image_java_home/jre/lib/security/cacerts"; do
      if [ -f "$c" ]; then
        cp -L "$c" "$JAVA_HOME/lib/security/cacerts"
        echo "Copied trust store from $c"
        break
      fi
    done
  fi
fi
echo "JAVA_HOME=${JAVA_HOME:-}"
java -version
