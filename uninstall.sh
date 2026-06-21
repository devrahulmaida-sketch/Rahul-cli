#!/bin/bash
# uninstall.sh — Remove Rahul-CLI

echo "🗑️  Uninstalling Rahul-CLI..."

# Remove launcher
sudo rm -f /usr/local/bin/rahul
rm -f ~/.local/bin/rahul

# Remove aliases
sed -i '/alias rahul=/d' ~/.bashrc
sed -i '/alias Rahul=/d' ~/.bashrc

# Remove config (optional)
read -p "Also remove ~/.rahul-cli config directory? (y/N): " confirm
if [[ $confirm == [yY] ]]; then
    rm -rf ~/.rahul-cli
    echo "✓ Config directory removed"
fi

echo "✅ Rahul-CLI has been uninstalled."
echo "Run 'source ~/.bashrc' to reload your shell."