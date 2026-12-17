# Kişisel Claude becerileri (incelenmiş sürümlere sabit)
D="${HOME:-/root}/.claude/skills"; T=$(mktemp -d); mkdir -p "$D"
get(){ git init -q "$T/$1" && git -C "$T/$1" fetch -q --depth 1 "https://github.com/$2" "$3" && git -C "$T/$1" checkout -q FETCH_HEAD; }
get v vercel-labs/skills 71e158fd4abf3aa2f1c9d51d06e83d74a1cfa862 && cp -r "$T/v/skills/find-skills" "$D/" || echo "find-skills kurulamadı"
if get a anthropics/skills 6e83444ffacecd38b93d1be8381967de84a427f6; then
  for s in frontend-design webapp-testing; do cp -r "$T/a/skills/$s" "$D/" || true; done
fi
if get f firebase/agent-skills c95b90106b8264b009bc7011eb5a407bd99c8d77; then
  F="firebase-basics firebase-auth-basics firebase-firestore firebase-security-rules-auditor"
  F="$F firestore-rules-creation firebase-crashlytics"
  for s in $F; do cp -r "$T/f/skills/$s" "$D/" || true; done
fi
if get g google-gemini/gemini-skills 4f9ba8fd7796074d3818b8f4bd16891687e89c09; then
  for s in gemini-api-dev gemini-live-api-dev; do cp -r "$T/g/skills/$s" "$D/" || true; done
fi
if get n android/skills 34c494c3338b336e14c8b7af7f64da7c119a7884; then
  for s in security/android-permissions-security security/android-intent-security performance/anr-audit-and-fix camera/camerax testing/testing-setup; do cp -r "$T/n/$s" "$D/" || true; done
fi
if get m mattpocock/skills e4d08bbd9e963d9c2ffabefe892a6b2e7f3d1ed1; then
  E="ask-matt grill-with-docs triage improve-codebase-architecture setup-matt-pocock-skills to-spec"
  E="$E to-tickets wayfinder implement implement-spec pr retro"
  for s in $E; do cp -r "$T/m/skills/engineering/$s" "$D/" || true; done
  for s in grill-me handoff teach to-questionnaire wait-what; do cp -r "$T/m/skills/productivity/$s" "$D/" || true; done
fi
# Video ve tasarım becerileri
if get h heygen-com/hyperframes dadf751cd31ec48ef477a0d7a86768c4710f3200; then
  for s in hyperframes hyperframes-cli hyperframes-registry media-use slideshow style-sampling; do cp -r "$T/h/skills/$s" "$D/" || true; done
else echo "hyperframes kurulamadı"; fi
get i pbakaus/impeccable 476a2f7f355f3787f9239d553344305d546c070d && cp -r "$T/i/.claude/skills/impeccable" "$D/" || echo "impeccable kurulamadı"
get t Leonxlnx/taste-skill 952435f63acece7d2fcb4b4d3c1786c1c43603e0 && rm -rf "$D/design-taste-frontend" && cp -r "$T/t/skills/taste-skill" "$D/design-taste-frontend" || echo "taste kurulamadı"
rm -rf "$T"
# Animasyon skill'leri (artemnovitckii/claude-animation-skills, sabit sürüm)
(
set -e
D="${ANIM_DIR:-$HOME/claude-animation-skills}"
REV=e225238a715e5533c0c8f1579eb159a2b849760a
if [ ! -d "$D/.git" ]; then
  git init -q "$D"
  git -C "$D" fetch -q --depth 1 https://github.com/artemnovitckii/claude-animation-skills.git "$REV"
  git -C "$D" checkout -q FETCH_HEAD
fi
mkdir -p "$HOME/.claude/skills"
for d in "$D"/skills/*/; do ln -sfn "${d%/}" "$HOME/.claude/skills/$(basename "$d")"; done
cd "$D/kit"
npm install --silent --no-audit --no-fund
mkdir -p vendor
if [ ! -s vendor/gsap.min.js ]; then
  npm pack gsap@3.12.5 --silent >/dev/null
  tar xzf gsap-3.12.5.tgz package/dist/gsap.min.js
  mv package/dist/gsap.min.js vendor/ && rm -rf package gsap-3.12.5.tgz
fi
P=/opt/pw-browsers
mkdir -p "$P/chromium-1148" "$P/chromium_headless_shell-1148/chrome-linux"
ln -sfn "$P/chromium-1243/chrome-linux64" "$P/chromium-1148/chrome-linux"
ln -sf "$P/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell" "$P/chromium_headless_shell-1148/chrome-linux/headless_shell"
touch "$P"/chromium-1148/INSTALLATION_COMPLETE "$P"/chromium_headless_shell-1148/INSTALLATION_COMPLETE
npx --yes hyperframes@0.8.34 --version >/dev/null 2>&1 || true
) || echo "uyari: animasyon skill kurulumu tamamlanamadi"
# Blender skill'leri (EL4CTEO/blender-skills, sabit sürüm)
(
set -e
B="${BLENDER_SKILLS_DIR:-$HOME/blender-skills}"
if [ ! -d "$B/.git" ]; then
  git init -q "$B"
  git -C "$B" fetch -q --depth 1 https://github.com/EL4CTEO/blender-skills.git 164b01d081a3a45920402b527c0dddb4b02a3b14
  git -C "$B" checkout -q FETCH_HEAD
fi
bash "$B/install/install.sh" --agent claude >/dev/null
) || echo "uyari: blender skill kurulumu tamamlanamadi"
# Explainer-video skill'i (doorlessai/explainer-video, sabit sürüm)
(
set -e
E="${EXPLAINER_DIR:-$HOME/explainer-video}"
if [ ! -d "$E/.git" ]; then
  git init -q "$E"
  git -C "$E" fetch -q --depth 1 https://github.com/doorlessai/explainer-video.git ceeea8fd35496b102381beea4924c22fc4d66b53
  git -C "$E" checkout -q FETCH_HEAD
fi
(cd "$E" && npm install --silent --no-audit --no-fund)
mkdir -p "$HOME/.claude/skills"
ln -sfn "$E/skills/explainer-video" "$HOME/.claude/skills/explainer-video"
) || echo "uyari: explainer-video kurulumu tamamlanamadi"
# Yerel sınırsız ses: Chatterbox Multilingual (ResembleAI, MIT), arac/ses_yerel.py kullanır
(
set -e
V="$HOME/tts/cb"
[ -x "$V/bin/python" ] || python3 -m venv "$V"
"$V/bin/pip" install -q --disable-pip-version-check chatterbox-tts==0.1.7 "setuptools<81"
) || echo "uyari: yerel ses (chatterbox) kurulamadi"
# Becerileri Claude kendiliğinden de kullanabilsin
sed -i '/^disable-model-invocation: true$/d' "$D"/*/SKILL.md 2>/dev/null
true
