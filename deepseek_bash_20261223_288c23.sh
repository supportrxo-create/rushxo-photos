# 1. Make generator executable
chmod +x scripts/generate.sh

# 2. Generate all 33 borough files + sitemap.xml
./scripts/generate.sh

# 3. Preview locally
python3 -m http.server 8000
# → http://localhost:8000/