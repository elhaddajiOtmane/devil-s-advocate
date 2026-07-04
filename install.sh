#!/usr/bin/env bash
# Devil's Advocate Installer for Unix/macOS/Linux
set -e

echo -e "\033[0;36mSetting up Devil's Advocate...\033[0m"

# 1. Check Python installation
if ! command -v python3 &> /dev/null; then
    echo -e "\033[0;31mError: python3 is required but was not found.\033[0m" >&2
    exit 1
fi

# Get python version
py_version=$(python3 --version)
echo -e "\033[0;32mFound $py_version\033[0m"

# 2. Install dependencies
echo -e "\033[0;36mInstalling dependencies from requirements.txt...\033[0m"
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt

# 3. Create config directory
config_dir="$HOME/.config/devils-advocate"
mkdir -p "$config_dir"
chmod 700 "$config_dir"
echo -e "\033[0;32mCreated configuration directory at $config_dir\033[0m"

# 4. Create alias helper
bin_dir="$config_dir/bin"
mkdir -p "$bin_dir"
script_path="$(pwd)/scripts/advocate.py"

cat << EOF > "$bin_dir/advocate"
#!/usr/bin/env bash
python3 "$script_path" "\$@"
EOF

chmod +x "$bin_dir/advocate"
chmod +x "$script_path"

echo ""
echo -e "\033[0;32mSetup complete!\033[0m"
echo -e "\033[0;33mYou can run the tool using: python3 scripts/advocate.py setup\033[0m"
echo -e "\033[0;36mTo run 'advocate' from anywhere, add this directory to your PATH (e.g. in .bashrc or .zshrc):\033[0m"
echo -e "  export PATH=\"\$PATH:$bin_dir\""
