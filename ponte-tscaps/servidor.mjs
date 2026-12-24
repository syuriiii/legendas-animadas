// Ponte: mantém o servidor MCP do tscaps (e o editor headless) vivo e expõe
// suas ferramentas por HTTP local, para o comando `tsc` chamar.
//   node servidor.mjs            (porta 7788)
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";
import http from "node:http";

const STUDIO = "/home/user/editor/tscaps/apps/studio";
const transport = new StdioClientTransport({
  command: "pnpm",
  args: ["--silent", "tsx", "--tsconfig", "tsconfig.mcp.json", "mcp/main.ts",
         "--headless", "--browser", "/opt/pw-browsers/chromium", "--root", "/home/user"],
  cwd: STUDIO,
  stderr: "inherit",
});
const client = new Client({ name: "ponte-tscaps", version: "1.0.0" });
await client.connect(transport);
console.error("[ponte] conectado ao tscaps");

http.createServer(async (req, res) => {
  let body = "";
  req.on("data", (c) => (body += c));
  req.on("end", async () => {
    try {
      const { tool, args } = JSON.parse(body || "{}");
      const out = tool === "__list"
        ? await client.listTools()
        : await client.callTool({ name: tool, arguments: args || {} }, undefined, { timeout: 30 * 60 * 1000 });
      res.end(JSON.stringify(out));
    } catch (e) {
      res.statusCode = 500;
      res.end(JSON.stringify({ error: String(e?.message || e) }));
    }
  });
}).listen(7788, "127.0.0.1", () => console.error("[ponte] ouvindo em 127.0.0.1:7788"));
