# sellx-product-enrich — setup for the SellX team

This skill lets Claude turn a bare product on sellx.lk into a complete listing
(official photos with the Sell-X logo, SEO fields, spec table, brand/category).

## One-time setup (5 minutes)

1. **Claude Code** installed and signed in (desktop app or `claude` in a terminal).
2. **Python 3 with Pillow** for the image scripts:
   `pip3 install pillow`
3. **Connect the SellX CMS.**
   - **claude.ai (easiest):** Settings → Connectors → Add custom connector →
     URL `https://sellx.lk/api/mcp` → Connect, then sign in with your SellX admin
     email and password. Nothing else to install; images are branded by the server.
   - **Claude Code:** ask an admin for your MCP API key (Admin → MCP → API
   Keys; the key is tied to your own admin login), then run:
   ```
   claude mcp add --transport http --scope user sellx-cms https://sellx.lk/api/mcp --header "Authorization: Bearer YOUR_KEY"
   ```
   On Windows, Claude Desktop needs the header without spaces:
   `"--header", "Authorization:${AUTH_HEADER}"` with `AUTH_HEADER=Bearer YOUR_KEY` in `env`.
4. **Install the skill**: open the `.skill` file in Claude and click *Save skill*,
   or copy this folder to `~/.claude/skills/sellx-product-enrich/`.

## Using it

Just describe the product, e.g.

> "Set up the ASUS Vivobook S 14 S5406 product page — photos with our logo and the SEO."

Claude finds the product, confirms the model with you, fetches official photos,
brands them, and shows you everything before saving. If a manufacturer site blocks
downloads, save the gallery images from your browser into a folder and tell Claude
the path.

Never paste your MCP key into a chat. If it leaks, an admin can disable it in
Admin → MCP → API Keys.
