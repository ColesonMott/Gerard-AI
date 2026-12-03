

cd "$(dirname "$0")"

source .venv/bin/activate || exit 1

if ! ollama list > /dev/null 2>&1; then
  OLLAMA_NO_CLOUD=1 ollama serve > /tmp/gerard-ollama.log 2>&1 &
  sleep 3
fi

python src/Gerard.py
