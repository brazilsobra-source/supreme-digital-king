#!/bin/bash
# ======================================================
#  "সুপ্রিম ডিজিটাল কিং" – ইউনিভার্সাল সেটআপ স্ক্রিপ্ট
#  (উবুন্টু/ডেবিয়ান/কালি লিনাক্সের জন্য)
# ======================================================

set -euo pipefail

echo "🔥 সুপ্রিম ডিজিটাল কিং-এর জন্য মহাবিশ্ব প্রস্তুত করা হচ্ছে..."
echo "📅 শুরু সময়: $(date)"

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$REPO_ROOT"

need_cmd() {
  command -v "$1" >/dev/null 2>&1
}

# 1) System packages
export DEBIAN_FRONTEND=noninteractive
echo "📦 সিস্টেম প্যাকেজ ইনস্টল/আপডেট..."
if need_cmd apt-get; then
  sudo apt update
  sudo apt upgrade -y
  sudo apt install -y \
    build-essential curl wget git unzip tar \
    python3 python3-pip python3-venv \
    nodejs npm \
    redis-server \
    postgresql postgresql-contrib \
    cmake libssl-dev pkg-config
else
  echo "❌ apt-get নেই। এই স্ক্রিপ্ট বর্তমানে Debian/Ubuntu/Kali-ভিত্তিক সিস্টেমের জন্য।"
  exit 1
fi

# 2) Go
if ! need_cmd go; then
  echo "📦 Go ইন্সটল করা হচ্ছে..."
  wget -q https://go.dev/dl/go1.22.5.linux-amd64.tar.gz
  sudo tar -C /usr/local -xzf go1.22.5.linux-amd64.tar.gz
  rm -f go1.22.5.linux-amd64.tar.gz
  if ! grep -q '/usr/local/go/bin' "$HOME/.bashrc" 2>/dev/null; then
    echo 'export PATH=$PATH:/usr/local/go/bin' >> "$HOME/.bashrc"
  fi
  export PATH="$PATH:/usr/local/go/bin"
  echo "✅ Go ইন্সটল হয়েছে"
else
  echo "✅ Go ইতিমধ্যেই আছে"
fi

# 3) Rust
if ! need_cmd rustc; then
  echo "📦 Rust ইন্সটল করা হচ্ছে..."
  curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
  # shellcheck disable=SC1090
  source "$HOME/.cargo/env"
  echo "✅ Rust ইন্সটল হয়েছে"
else
  echo "✅ Rust ইতিমধ্যেই আছে"
fi

# 4) Python venv + deps
if [ -f "requirements.txt" ]; then
  echo "📦 Python ডিপেন্ডেন্সি ইনস্টল করা হচ্ছে..."
  python3 -m venv venv
  # shellcheck disable=SC1091
  source venv/bin/activate
  pip install --upgrade pip
  pip install -r requirements.txt
  deactivate || true
  echo "✅ Python ডিপেন্ডেন্সি ইনস্টল হয়েছে"
else
  echo "❌ requirements.txt পাওয়া যায়নি: $REPO_ROOT/requirements.txt"
  exit 1
fi

# 5) Node/React deps + build
if [ -d "dashboard/frontend" ]; then
  echo "📦 React ফ্রন্টএন্ড ডিপেন্ডেন্সি ইনস্টল করা হচ্ছে..."
  cd dashboard/frontend
  npm install
  echo "📦 React ফ্রন্টএন্ড বিল্ড করা হচ্ছে..."
  npm run build

  # Vite build outputs to dist/
  rm -rf ../static
  mkdir -p ../static
  cp -r dist/* ../static/

  cd "$REPO_ROOT"
  echo "✅ React ফ্রন্টএন্ড বিল্ড হয়েছে এবং static-এ কপি হয়েছে"
else
  echo "❌ dashboard/frontend নেই"
  exit 1
fi

# 6) Services start (best-effort; in containers systemctl may not work)
echo "📦 Redis/PostgreSQL সার্ভিস চালু করা হচ্ছে (best-effort)..."
if command -v systemctl >/dev/null 2>&1; then
  sudo systemctl enable redis-server || true
  sudo systemctl start redis-server || true
  sudo systemctl enable postgresql || true
  sudo systemctl start postgresql || true
fi

# 7) Native engines build (best-effort)
echo "⚙️ নেটিভ ইঞ্জিন বিল্ড করা হচ্ছে (best-effort)..."

if [ -d "cpp_sniffer" ]; then
  cd cpp_sniffer
  if [ -f "sniffer.cpp" ]; then
    g++ -shared -fPIC sniffer.cpp -o libsniffer.so
  fi
  cd "$REPO_ROOT"
fi

if [ -d "cpp_engine" ]; then
  cd cpp_engine
  make
  cd "$REPO_ROOT"
fi

if [ -d "go_engine" ]; then
  cd go_engine
  go mod tidy || true
  go build -o go_trading_server .
  cd "$REPO_ROOT"
fi

if [ -d "rust_vault" ]; then
  cd rust_vault
  cargo build --release
  cd "$REPO_ROOT"
fi

echo ""
echo "🎉 মহাবিশ্ব প্রস্তুত!"
echo "🚀 এখন রান করুন:"
echo "   source venv/bin/activate"
echo "   python3 dashboard/server.py"

echo "📱 ব্রাউজারে খুলুন: http://localhost:8765/ (অথবা dashboard_port যা config.yaml-এ আছে)"

